import unittest
import os
import json5
from pathlib import Path
from rebind.config import Config
from rebind.parser import Parser

class RebindTestBase(unittest.TestCase):
    """Base class for rebind library tests."""
    
    def run_test(self, test_name: str) -> Parser:
        """Helper to find test files, parse them, and return the parser."""
        test_dir = self.get_test_dir(test_name)
        input_h = test_dir / "input.h"
        config_yaml = test_dir / "config.yaml"
        
        # Load config
        if config_yaml.exists():
            config = Config.from_yaml(str(config_yaml))
        else:
            config = Config._from_dict({})
            
        parser = Parser(config)
        parser.parse([str(input_h)], [])
        return parser

    def assertIRSnapshot(self, parser: Parser, test_name: str):
        """Compares the parser's IR against a JSON5 snapshot file."""
        test_dir = self.get_test_dir(test_name)
        expected_ir_path = test_dir / "expected_ir.json5"
        
        actual_ir = parser.db.to_dict()
        
        if not expected_ir_path.exists():
            with open(expected_ir_path, 'w') as f:
                json5.dump(actual_ir, f, indent=2)
            self.fail(f"Snapshot created: {expected_ir_path}. Please review and re-run.")
            
        with open(expected_ir_path, 'r') as f:
            expected_ir = json5.load(f)
            
        self.assertEqual(actual_ir, expected_ir)

    def get_test_dir(self, test_name: str) -> Path:
        """Finds the test directory, handling Bazel runfiles."""
        runfiles_dir = os.environ.get("RUNFILES_DIR")
        if runfiles_dir:
            test_path = Path(runfiles_dir) / "_main" / "tests" / test_name
            if not test_path.exists():
                test_path = Path(runfiles_dir) / "rebind" / "tests" / test_name
        else:
            test_path = Path("tests") / test_name
            
        if not test_path.exists():
            raise FileNotFoundError(f"Test directory not found: {test_name}")
            
        return test_path
