/**
 * @file uart.h
 * Simplified OpenTitan UART peripheral interface.
 */

#ifndef OPENTITAN_UART_H_
#define OPENTITAN_UART_H_

#include <stdint.h>
#include <stdbool.h>

/**
 * UART Baud Rate.
 */
#define UART_BAUD_RATE 115200

/**
 * UART Interrupt Enable Bits.
 */
typedef enum uart_intr_enable {
  kUartIntrEnableTxWatermark = 0,
  kUartIntrEnableRxWatermark = 1,
  kUartIntrEnableTxEmpty = 2,
  kUartIntrEnableRxOverflow = 3,
} uart_intr_enable_t;

/**
 * UART Status Bits.
 */
typedef struct uart_status {
  bool tx_full : 1;
  bool rx_empty : 1;
  bool tx_idle : 1;
  bool rx_idle : 1;
  uint32_t rx_fifo_level : 8;
  uint32_t tx_fifo_level : 8;
  uint32_t reserved : 12;
} uart_status_t;

/**
 * UART Hardware Parameters.
 */
typedef struct uart_params {
  uint32_t base_addr;
  uint32_t clock_freq_hz;
} uart_params_t;

/**
 * Initializes the UART.
 */
void uart_init(const uart_params_t* params, uint32_t baud_rate);

/**
 * Transmits a single byte.
 */
void uart_send_byte(uint8_t byte);

/**
 * Receives a single byte.
 */
uint8_t uart_recv_byte(void);

/**
 * Reads the UART status.
 */
uart_status_t uart_get_status(void);

#endif // OPENTITAN_UART_H_
