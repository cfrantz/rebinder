# rebind: test suite

This directory contains the integration and unit tests for the `rebind` tool.

## Files
*   `rebind_test_base.py`: Base class for tests providing shared utilities for parsing and IR snapshots.
*   `BUILD.bazel`: Bazel rules for common test libraries and shared data.
*   `[DIR] anonymous_types`: Tests for anonymous nested records.
*   `[DIR] simple_struct`: Tests for basic C struct parsing.

## Key Logic
The test suite utilizes a hybrid approach: programmatic assertions for specific behavioral properties and JSON5 snapshot comparisons for exhaustive IR verification.
