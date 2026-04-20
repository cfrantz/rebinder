# tests: typedefs_basic

This directory contains integration tests for verifying the parsing of C typedefs and type aliasing.

## Files
*   `input.h`: C header containing primitive and chained typedefs.
*   `config.yaml`: Configuration rule allowing the typedefs.
*   `test.py`: Python test script verifying type resolution.
*   `expected_ir.json5`: Snapshot of the expected Internal Representation (IR) database.
*   `BUILD.bazel`: Bazel rules for running the test.

## Key Logic
Ensures that the Clang parser correctly identifies typedef aliases and maps them to their underlying types (canonical or named).
