# rebind

`rebind` is a customizable C/C++ language binding generator. Similar in spirit to Rust's `bindgen`, it is designed as a Python-based tool that can be easily tailored to generate bindings in various target languages with a preferred style.

The tool uses `libclang` to parse C/C++ headers into a language-neutral Internal Representation (IR), which is then processed by a generator to emit code in the target language (currently supporting Rust).

## Key Features

- **Late-Binding Architecture**: Separates parsing from code generation, allowing for complex renaming and typemapping rules.
- **Regex-based Transformation**: Hierarchical renaming of symbols (Global -> Category -> Item -> Member) using regular expressions.
- **Macro Evaluation**: Robust resolution of `#define` constants using the Clang preprocessor.
- **Dependency Resolution**: Automatically pulls in all types required by explicitly allowed symbols ("viral" inclusion).
- **Bazel Integration**: First-class support for Bazel via Bzlmod and a `rebind_rust_library` macro.
- **Customizable Generators**: Easy to extend or override default generation logic for specific symbols or categories.

## Installation

`rebind` is managed via Bazel. Ensure you have [Bazel](https://bazel.build/) installed (version 8.6.0 is recommended).

## Usage

### Command Line

The basic usage involves providing a configuration file and the input headers:

```bash
bazel run //:rebind -- --config config.yaml input.h [input2.h ...] -- [cflags]
```

- `--config`, `-c`: Path to the YAML or JSON5 configuration file.
- `--output`, `-o`: Path to the output file (defaults to stdout).
- `--dump-ir`: Dumps the parsed IR as JSON5 instead of generating code.
- `--lang`, `-l`: Override the target language specified in the config.
- `--`: Separator. Any arguments after this are passed directly to Clang as compiler flags (e.g., `-I/include/path`, `-DDEBUG`).

### Bazel Macro

To use `rebind` in your Bazel project, load the `rebind_rust_library` macro:

```python
load("@rebind//:rebind.bzl", "rebind_rust_library")

rebind_rust_library(
    name = "my_bindings",
    config = "rebind_config.yaml",
    input_header = "my_header.h",
)
```

This macro generates the Rust source and compiles it into a `rust_library`.

## Configuration

`rebind` uses a YAML (or JSON5) file to control filtering and transformations.

### Example Configuration (`rebind_config.yaml`)

```yaml
lang: rust

typemap:
  "uint32_t": "u32"
  "double": "f64"

global_rules:
  # Strip prefixes
  - name: "my_lib_(.*)"
    rename: "\\1"

functions:
  rules:
    - name: "my_lib_.*"
      action: allow

rust:
  default_derives: ["Debug", "Clone", "Copy"]
  # Group functions into a Rust trait
  trait_groups:
    MathOps: ["sin", "cos", "tan"]
```

### Filtering Rules

Rules are evaluated in order. The first matching rule wins. If no rule matches, the symbol is denied.

- `name`: Anchored regex matching the symbol name.
- `action`: `allow` or `deny` (default: `allow`).
- `rename`: Regex substitution pattern for renaming. Supports naming style prefixes:
    - `PascalCase:pattern` (alias `StudlyCaps:`)
    - `camelCase:pattern`
    - `snake_case:pattern`
    - `SNAKE_CASE:pattern`
- `type_override`: Force a specific type mapping for this item.

### Naming Style Transformations

You can force a specific naming style by prefixing the `rename` value with the style name followed by a colon. The tool will first perform the regex substitution and then transform the result into the requested style.

```yaml
global_rules:
  - name: "HAL_(.*)_Init"
    rename: "PascalCase:\\1_controller" # HAL_usb_Init -> UsbController
```

Check the `examples/` directory for full-stack demonstrations:
- `examples/libc_math`: A subset of the standard math library with a functional Rust demo.
- `examples/opentitan_uart`: Low-level hardware interface bindings.

## License

`rebind` is released under the Apache License 2.0.
