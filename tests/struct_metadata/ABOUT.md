# tests: struct_metadata

This directory contains integration tests for verifying struct layout metadata, including total size, alignment requirements, and bit-field widths.

## Files
*   `input.h`: C header containing structs with specific padding, alignment, and bit-fields.
*   `config.yaml`: Configuration rule allowing the structs.
*   `test.py`: Python test script verifying size, alignment, and bit-widths.
*   `expected_ir.json5`: Snapshot of the expected Internal Representation (IR) database.
*   `BUILD.bazel`: Bazel rules for running the test.

## Key Logic
Ensures that the Clang parser correctly extracts machine-specific layout information, which is critical for generating compatible FFI bindings.
