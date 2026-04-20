import unittest
from tests.rebind_test_base import RebindTestBase

class DependencyResolutionTest(RebindTestBase):
    def test_viral_dependencies(self):
        parser = self.run_test("dependency_resolution")
        
        db = parser.db
        
        # Explicitly allowed function should be there
        self.assertIn("top_level_function", db.functions)
        
        # Structs should be virally included
        self.assertIn("DependencyTop", db.structs)
        self.assertIn("DependencyMid", db.structs)
        self.assertIn("DependencyInner", db.structs)
        
        # Typedefs should be virally included
        self.assertIn("DependencyInner_t", db.typedefs)
        self.assertIn("MyInt", db.typedefs)
        
        # Unreferenced types should NOT be there
        self.assertNotIn("Unreferenced", db.structs)
        
        # Snapshot for full inspection
        self.assertIRSnapshot(parser, "dependency_resolution")

if __name__ == "__main__":
    unittest.main()
