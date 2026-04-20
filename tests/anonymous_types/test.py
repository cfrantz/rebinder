import unittest
from tests.rebind_test_base import RebindTestBase

class AnonymousTypesTest(RebindTestBase):
    def test_anonymous_nested(self):
        parser = self.run_test("anonymous_types")
        
        # Verify Container
        self.assertIn("Container", parser.db.structs)
        container = parser.db.structs["Container"]
        
        # Verify auto-named nested struct
        # Based on the current parser logic:
        # Field 0: 'nested' (anonymous struct) -> Container_1_inner
        # Field 1: 'un' (anonymous union) -> Container_3_inner
        self.assertEqual(container.members[0].type.name, "Container_1_inner")
        self.assertEqual(container.members[1].type.name, "Container_3_inner")
        
        # Verify the generated types exist in DB
        self.assertIn("Container_1_inner", parser.db.structs)
        self.assertIn("Container_3_inner", parser.db.structs)
        
        nested_struct = parser.db.structs["Container_1_inner"]
        self.assertEqual(nested_struct.members[0].name, "a")
        
        # Snapshot for full inspection
        self.assertIRSnapshot(parser, "anonymous_types")

if __name__ == "__main__":
    unittest.main()
