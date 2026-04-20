import unittest
from tests.rebind_test_base import RebindTestBase
from rebind.generator.rust import RustGenerator

class DynamicRenamingTest(RebindTestBase):
    def test_dynamic_renaming(self):
        parser = self.run_test("dynamic_renaming")
        self.assertIRSnapshot(parser, "dynamic_renaming")
        
        gen = RustGenerator(parser.db, parser.config)
        output = gen.generate()
        
        # Verify renamed enum members: kOtCryptoStatusSuccess -> Success
        self.assertIn("pub const Success: Self = Self(0);", output)
        self.assertIn("pub const Error: Self = Self(1);", output)
        
        # Verify custom impls with placeholders
        self.assertIn("impl TryFrom<u32> for CryptoStatus {", output)
        self.assertIn("impl Point {", output)
        self.assertIn("pub fn new(x: i32, y: i32) -> Self { Self { x, y } }", output)

if __name__ == "__main__":
    unittest.main()
