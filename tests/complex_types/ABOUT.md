# tests: complex_types

This directory contains integration tests for verifying the parsing of deeply nested C types, such as arrays of pointers, pointers to arrays, and combinations of const/volatile qualifiers at different levels.

## Files
*   `input.h`: C header containing various complex type declarations.
*   `config.yaml`: Configuration rule allowing the functions.
*   `test.py`: Python test script verifying recursive type properties.
*   `expected_ir.json5`: Snapshot of the expected Internal Representation (IR) database.
*   `BUILD.bazel`: Bazel rules for running the test.

## Key Logic
Ensures that the `ir.Type` nesting correctly represents the structure of pointers and arrays in C, while accurately tracking qualifiers at every level.
