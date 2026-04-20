import unittest
from tests.rebind_test_base import RebindTestBase

class EnumsBasicTest(RebindTestBase):
    def test_enums(self):
        parser = self.run_test("enums_basic")
        
        # Verify Color
        self.assertIn("Color", parser.db.enums)
        color = parser.db.enums["Color"]
        self.assertEqual(len(color.members), 4)
        self.assertEqual(color.members[0].name, "Red")
        self.assertEqual(color.members[0].value, 0)
        self.assertEqual(color.members[2].name, "Blue")
        self.assertEqual(color.members[2].value, 10)
        self.assertEqual(color.members[3].value, 11) # Implicit sequence
        
        # Verify Status
        self.assertIn("Status", parser.db.enums)
        status = parser.db.enums["Status"]
        self.assertEqual(status.members[1].name, "Error")
        self.assertEqual(status.members[1].value, -1)
        self.assertEqual(status.members[2].value, 255) # Hex 0xFF
        
        # Snapshot for full inspection
        self.assertIRSnapshot(parser, "enums_basic")

if __name__ == "__main__":
    unittest.main()
