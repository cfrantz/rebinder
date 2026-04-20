# rebind: core library

This directory contains the core logic for the `rebind` tool, including configuration management, the Internal Representation (IR) database, and the Clang-based parser.

## Files
*   `__init__.py`: Package initialization.
*   `config.py`: Dataclasses and loaders for YAML/JSON5 configuration files.
*   `ir.py`: Definitions of the Internal Representation (IR) and type systems.
*   `parser.py`: Clang integration for parsing C/C++ headers into the IR.
*   `BUILD.bazel`: Bazel rules for the core library.

## Key Logic
The library coordinates the transformation of C/C++ source code into a language-neutral IR, which can then be transformed into target language bindings by generators.
