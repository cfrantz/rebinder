import unittest
from tests.rebind_test_base import RebindTestBase

class CppNamespacesTest(RebindTestBase):
    def test_namespaces(self):
        # We need to tell Clang to treat the .h as C++
        parser = self.run_test_with_flags("cpp_namespaces", ["-xc++"])
        
        # outer::MyStruct
        self.assertIn("outer::MyStruct", parser.db.structs)
        
        # outer::inner::nested_func
        self.assertIn("outer::inner::nested_func", parser.db.functions)
        f = parser.db.functions["outer::inner::nested_func"]
        self.assertEqual(f.arguments[0].type.name, "outer::MyStruct")
        
        # Snapshot
        self.assertIRSnapshot(parser, "cpp_namespaces")

    def run_test_with_flags(self, test_name: str, cflags: list) -> any:
        test_dir = self.get_test_dir(test_name)
        input_h = test_dir / "input.h"
        config_yaml = test_dir / "config.yaml"
        
        from rebind.config import Config
        from rebind.parser import Parser
        
        if config_yaml.exists():
            config = Config.from_yaml(str(config_yaml))
        else:
            config = Config._from_dict({})
            
        parser = Parser(config)
        parser.parse([str(input_h)], cflags)
        return parser

if __name__ == "__main__":
    unittest.main()
