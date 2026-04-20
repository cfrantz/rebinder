import unittest
from tests.rebind_test_base import RebindTestBase

class FilteringPriorityTest(RebindTestBase):
    def test_priority(self):
        parser = self.run_test("filtering_priority")
        
        # api_start: matches api_.* -> allowed
        self.assertIn("api_start", parser.db.functions)
        
        # api_stop: matches api_stop FIRST (deny) -> denied
        self.assertNotIn("api_stop", parser.db.functions)
        
        # internal_init: matches internal_.* (deny) -> denied
        self.assertNotIn("internal_init", parser.db.functions)
        
        # extra_helper: matches extra_helper (allow) -> allowed
        self.assertIn("extra_helper", parser.db.functions)
        
        # Snapshot for full inspection
        self.assertIRSnapshot(parser, "filtering_priority")

if __name__ == "__main__":
    unittest.main()
