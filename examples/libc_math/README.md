# Example: Libc Math

This example demonstrates generating bindings for standard mathematical functions and constants.

## Features Shown
- **Typemapping**: Mapping C `double` to Rust `f64`.
- **Constant Renaming**: Removing the `M_` prefix from standard constants like `PI` and `E`.
- **Function Selection**: Explicitly allowing a set of math functions.

## Running the Example
```bash
python3 main.py --config examples/libc_math/rebind_config.yaml --lang rust examples/libc_math/math_subset.h
```
