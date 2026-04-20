import unittest
from tests.rebind_test_base import RebindTestBase

class TypedefsBasicTest(RebindTestBase):
    def test_typedefs(self):
        parser = self.run_test("typedefs_basic")
        
        # Verify primitive typedef
        self.assertIn("my_int", parser.db.typedefs)
        my_int = parser.db.typedefs["my_int"]
        self.assertEqual(my_int.underlying_type.name, "int")
        
        # Verify struct typedef
        self.assertIn("BaseAlias", parser.db.typedefs)
        alias = parser.db.typedefs["BaseAlias"]
        self.assertEqual(alias.underlying_type.name, "Base")
        
        # Verify chained typedef
        self.assertIn("ChainedAlias", parser.db.typedefs)
        chained = parser.db.typedefs["ChainedAlias"]
        self.assertEqual(chained.underlying_type.name, "BaseAlias")
        
        # Snapshot for full inspection
        self.assertIRSnapshot(parser, "typedefs_basic")

if __name__ == "__main__":
    unittest.main()
