# tests: functions_signatures

This directory contains integration tests for verifying the parsing of function signatures, including return types, argument types, and recursive type qualifiers (const, pointers).

## Files
*   `input.h`: C header containing various function declarations.
*   `config.yaml`: Configuration rule allowing the functions.
*   `test.py`: Python test script verifying type properties.
*   `expected_ir.json5`: Snapshot of the expected Internal Representation (IR) database.
*   `BUILD.bazel`: Bazel rules for running the test.

## Key Logic
Ensures that `ir.Type` recursion correctly captures multi-level type information like `const char*` or `int*`.
