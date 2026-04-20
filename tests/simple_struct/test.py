import unittest
from tests.rebind_test_base import RebindTestBase

class SimpleStructTest(RebindTestBase):
    def test_point_struct(self):
        parser = self.run_test("simple_struct")
        
        # Verify the IR
        self.assertIn("Point", parser.db.structs)
        struct = parser.db.structs["Point"]
        
        # Snapshot for full inspection
        self.assertIRSnapshot(parser, "simple_struct")
        
        self.assertEqual(len(struct.members), 2)
        self.assertEqual(struct.members[0].name, "x")
        self.assertEqual(struct.members[1].name, "y")
        self.assertEqual(struct.members[0].type.name, "int")

if __name__ == "__main__":
    unittest.main()
