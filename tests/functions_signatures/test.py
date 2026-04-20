import unittest
from tests.rebind_test_base import RebindTestBase

class FunctionSignaturesTest(RebindTestBase):
    def test_signatures(self):
        parser = self.run_test("functions_signatures")
        
        # simple_add
        self.assertIn("simple_add", parser.db.functions)
        f = parser.db.functions["simple_add"]
        self.assertEqual(f.return_type.name, "int")
        self.assertEqual(len(f.arguments), 2)
        self.assertEqual(f.arguments[0].name, "a")
        self.assertEqual(f.arguments[1].type.name, "int")

        # get_ptr
        f = parser.db.functions["get_ptr"]
        self.assertTrue(f.return_type.is_pointer)
        self.assertTrue(f.return_type.inner_type.is_const)
        self.assertEqual(f.return_type.inner_type.name, "int")

        # process_data
        f = parser.db.functions["process_data"]
        self.assertEqual(len(f.arguments), 2)
        self.assertTrue(f.arguments[0].type.is_pointer)
        self.assertTrue(f.arguments[0].type.inner_type.is_const)
        self.assertEqual(f.arguments[0].type.inner_type.name, "char")
        
        # Snapshot
        self.assertIRSnapshot(parser, "functions_signatures")

if __name__ == "__main__":
    unittest.main()
