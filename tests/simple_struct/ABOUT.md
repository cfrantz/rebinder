# tests: simple_struct

This directory contains basic integration tests for verifying the parsing of simple C structures.

## Files
*   `input.h`: C header containing a basic `Point` struct definition.
*   `config.yaml`: Configuration rule allowing the `Point` struct.
*   `test.py`: Python test script verifying member extraction and type mapping.
*   `expected_ir.json5`: Snapshot of the expected Internal Representation (IR) database.
*   `BUILD.bazel`: Bazel rules for running the test.

## Key Logic
Serves as a smoke test for the Clang parser integration, ensuring that basic fields, names, and types are correctly captured into the IR.
