# rebind: Progress Report

## Current Status (2026-04-19)

We have successfully completed Phase 1 (Logic Refinement) and Phase 2 (Code Generation), and made significant progress on Phase 3. The "Late Binding" architecture is now fully operational with robust support for preferred integer bases and global rule inheritance.

### Completed Milestones

1.  **Project Foundation**:
    *   Established **Bazel** build system with Bzlmod and `rules_python`.
    *   Defined **Config** and **Internal Representation (IR)** schemas using Python dataclasses.
    *   Implemented a CLI entry point supporting YAML/JSON5 configuration loading and IR dumping.

2.  **Parser Implementation (`rebind/parser.py`)**:
    *   Integrated **libclang** for C/C++ AST traversal.
    *   Implemented **Fully Qualified Name (FQN)** construction for C++ namespace support.
    *   Implemented **Macro Evaluation**: robust resolution of `#define` constants using the Clang preprocessor and `__auto_type` for type discovery.
    *   Implemented **Dependency Resolution**: "viral" inclusion algorithm that automatically pulls in all types required by explicitly allowed symbols.
    *   **Automatic Base Detection**: Implemented logic to automatically detect hex/octal bases from source code for both macros and enum members.

3.  **Late Binding Architecture**:
    *   Implemented the **Mapper (`rebind/mapper.py`)**: A dedicated component for late-binding transformations.
    *   Supports hierarchical renaming (Global -> Category -> Item -> Member) using regex substitution.
    *   Supports recursive **Typemapping** with short-circuiting for standard types (e.g., `uint32_t` -> `u32`).
    *   **Global Rule Inheritance**: Enhanced the parser and mapper to correctly inherit and apply global rules when category-specific rules are not present.

4.  **Code Generation**:
    *   **Base Generator**: Implemented a flexible base class with dynamic dispatch and emitter utilities.
    *   **Rust Generator**: Implemented a built-in emitter for Rust, supporting constants, typedefs, structs, and functions.
    *   **Constant Base Preservation**: Full support for preserving and emitting integer constants in their original base (e.g., hex or octal), with the ability to override this via configuration for both constants and enum members.
    *   **Open Enums**: Added support for mapping C enums to Rust NewType patterns.
    *   **Bazel Integration**: Added `rules_rust` support and a `rebind_rust_library` macro.

5.  **Testing & Examples**:
    *   Comprehensive integration test suite (14 tests) passing under Bazel.
    *   Created `examples/` directory with `opentitan_uart` and `libc_math` showcasing full-stack binding generation.


### Next Steps

#### Phase 3: Validation & Tooling
*   **Trait-based Grouping**: Implement the logic to group related functions into Rust `traits` based on configuration.
*   **Validation Tests**: Add automated tests that invoke `rustc` or `cargo` on the generated output to ensure syntactic correctness.
*   **Self-Hosting/Bootstrap**: Use `rebind` to generate bindings for a non-trivial external C library.

#### Ergonomics
*   **Docstring Preservation**: Implement extraction of Doxygen/C-style comments from Clang cursors to be emitted as target language documentation.
*   **C++ Class Support**: Expand struct handling to support basic C++ class constructs (methods, inheritance) if required.
