# tests: filtering_priority

This directory contains integration tests for verifying the "first match wins" rule evaluation logic and anchored regex support.

## Files
*   `input.h`: C header containing various functions with different name prefixes.
*   `config.yaml`: Configuration rules with overlapping regex patterns and specific allow/deny actions.
*   `test.py`: Python test script verifying which functions are included in the IR.
*   `expected_ir.json5`: Snapshot of the expected Internal Representation (IR) database.
*   `BUILD.bazel`: Bazel rules for running the test.

## Key Logic
Ensures that the filtering engine respects the order of rules in the configuration file, allowing for general patterns with specific exceptions.
