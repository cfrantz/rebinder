import unittest
from tests.rebind_test_base import RebindTestBase

class StructMetadataTest(RebindTestBase):
    def test_metadata(self):
        parser = self.run_test("struct_metadata")
        
        # Padded
        s = parser.db.structs["Padded"]
        self.assertGreater(s.size_bytes, 4) # Should be 8 on most platforms
        self.assertEqual(s.alignment, 4)
        
        # Aligned
        s = parser.db.structs["Aligned"]
        self.assertEqual(s.alignment, 8)
        self.assertGreaterEqual(s.size_bytes, 16)

        # Bitfields
        s = parser.db.structs["Bitfields"]
        self.assertEqual(s.members[0].bit_width, 1)
        self.assertEqual(s.members[1].bit_width, 2)
        self.assertEqual(s.members[2].bit_width, 3)
        
        # Snapshot
        self.assertIRSnapshot(parser, "struct_metadata")

if __name__ == "__main__":
    unittest.main()
