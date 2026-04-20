import unittest
from tests.rebind_test_base import RebindTestBase

class MacrosBasicTest(RebindTestBase):
    def test_macros(self):
        parser = self.run_test("macros_basic")
        
        db = parser.db
        
        # Integers
        self.assertIn("INT_VAL", db.constants)
        self.assertEqual(db.constants["INT_VAL"].value, 42)
        
        self.assertIn("HEX_VAL", db.constants)
        self.assertEqual(db.constants["HEX_VAL"].value, 0xdeadbeef)
        
        self.assertIn("MATH_VAL", db.constants)
        self.assertEqual(db.constants["MATH_VAL"].value, (1 << 4) | 0x1)
        
        self.assertIn("DEPENDENT_VAL", db.constants)
        self.assertEqual(db.constants["DEPENDENT_VAL"].value, 52)
        
        # Strings
        self.assertIn("STR_VAL", db.constants)
        self.assertEqual(db.constants["STR_VAL"].value, "hello, world")
        
        # Floats
        self.assertIn("FLOAT_VAL", db.constants)
        self.assertAlmostEqual(db.constants["FLOAT_VAL"].value, 3.14159, places=5)
        
        self.assertIn("MATH_FLOAT_VAL", db.constants)
        self.assertAlmostEqual(db.constants["MATH_FLOAT_VAL"].value, 6.28318, places=5)
        
        # Snapshot for full inspection
        self.assertIRSnapshot(parser, "macros_basic")

if __name__ == "__main__":
    unittest.main()
