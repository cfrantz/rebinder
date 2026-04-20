# tests: enums_basic

This directory contains integration tests for verifying the parsing of C enums, including member values (implicit and explicit) and underlying types.

## Files
*   `input.h`: C header containing various enum definitions.
*   `config.yaml`: Configuration rule allowing the enums.
*   `test.py`: Python test script verifying member values.
*   `expected_ir.json5`: Snapshot of the expected Internal Representation (IR) database.
*   `BUILD.bazel`: Bazel rules for running the test.

## Key Logic
Ensures that the Clang parser correctly evaluates enum member values, including negative numbers, hex literals, and automatic incrementing.
