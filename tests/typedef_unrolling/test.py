import unittest
from tests.rebind_test_base import RebindTestBase
from rebind.generator.rust import RustGenerator

class TypedefUnrollingTest(RebindTestBase):
    def test_typedef_unrolling(self):
        parser = self.run_test("typedef_unrolling")
        self.assertIRSnapshot(parser, "typedef_unrolling")
        
        gen = RustGenerator(parser.db, parser.config)
        output = gen.generate()
        
        # Verify that process_state uses State instead of state_t
        self.assertIn("pub fn process_state(s: *State) -> void;", output)
        
        # Verify that internal_state was renamed to State
        self.assertIn("pub struct State {", output)

if __name__ == "__main__":
    unittest.main()
