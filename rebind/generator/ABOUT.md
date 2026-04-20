# rebind: generator

This directory contains the code generation logic for `rebind`. The generators consume the Internal Representation (IR) produced by the parser and emit binding code in target languages.

## Files
*   `__init__.py`: Package initialization.

## Key Logic
The generators are designed to be extensible through Python's dynamic capabilities, allowing users to override default emission logic for specific C/C++ symbols.
