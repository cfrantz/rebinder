# Example: OpenTitan UART

This example demonstrates generating Rust bindings for a typical embedded peripheral interface.

## Features Shown
- **Renaming**: Stripping `uart_` and `kUart` prefixes from functions, structs, and enums.
- **Typemapping**: Mapping `uint32_t` to `u32` and `uint8_t` to `u8`.
- **Open Enums**: Mapping the `uart_intr_enable` enum to a Rust NewType pattern.
- **Bitfields**: Handling C bitfields (emitted as comments for manual implementation or future tool support).
- **Global Derives**: Adding common Rust derives (`Debug`, `Clone`, etc.) to all generated structs.

## Running the Example
```bash
python3 main.py --config examples/opentitan_uart/rebind_config.yaml --lang rust examples/opentitan_uart/uart.h
```
