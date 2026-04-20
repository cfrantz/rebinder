# Gemini Context: rebind

The `rebind` tool is a helper tool for creating language bindings to C or C++ code.
It is similar in spirit to Rust `bindgen`, however, it is structured as a python program
that the end user can easily customize to generate bindings with their preferred style.

## Documentation Standards
- **Subdirectory Summaries**: Every leaf subdirectory MUST contain an `ABOUT.md` file. This file should provide a concise summary of the purpose, files, and key code logic contained within that directory. When creating new subdirectories, ensure an `ABOUT.md` is included as part of the initial implementation.

## Communication & Clarification
- If any instruction or architectural direction is ambiguous, you **must** ask the user for clarification before proceeding with the implementation. Never make assumptions that lead to implementing logic with uncertainty (e.g., leaving questions in code comments).
- **Commit Approval:** Do not perform git commits unless specifically approved by the user or if the user temporarily countermands this instruction.
- **Commit Format:** When committing, you **must** use the `--signoff` (or `-s`) flag. Additionally, you **must** include a trailer identifying the AI assistant by using the `--trailer "AI-assistant: Gemini"` flag (e.g., `git commit -s --trailer "AI-assistant: Gemini" ...`). Do not override the commit author's email address.
