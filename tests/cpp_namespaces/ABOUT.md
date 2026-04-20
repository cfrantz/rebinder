# tests: cpp_namespaces

This directory contains integration tests for verifying the parsing of simple C++ constructs, specifically hierarchical namespaces and Fully Qualified Name (FQN) generation.

## Files
*   `input.h`: C++ header containing nested namespaces, structs, and functions.
*   `config.yaml`: Configuration rules using FQNs to allow symbols.
*   `test.py`: Python test script verifying FQN matching and treating input as C++ (`-xc++`).
*   `expected_ir.json5`: Snapshot of the expected Internal Representation (IR) database.
*   `BUILD.bazel`: Bazel rules for running the test.

## Key Logic
Ensures that the parser correctly constructs FQNs using `::` as a delimiter and that these names can be used for filtering and type resolution.
