# tests: anonymous_types

This directory contains integration tests for verifying how `rebind` handles anonymous nested structs and unions.

## Files
*   `input.h`: C header containing nested anonymous record definitions.
*   `config.yaml`: Configuration rule allowing specific symbols and nested anonymous names.
*   `test.py`: Python test script using the `rebind` library to parse the header and verify the IR.
*   `expected_ir.json5`: Snapshot of the expected Internal Representation (IR) database.
*   `BUILD.bazel`: Bazel rules for running the test.

## Key Logic
Verifies that the parser generates stable, location-based names for anonymous types (e.g., `Container_1_inner`) and correctly maps them to field types within the parent structure.
