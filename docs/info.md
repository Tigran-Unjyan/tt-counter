
## How it works

The project implements a configurable 16-bit synchronous up/down counter.

The counter supports:
- Programmable 16-bit starting value.
- Programmable 8-bit counting step.
- Increment and decrement operations.
- Asynchronous active-low reset.
- Overflow and underflow detection.
- Selection of the output data through the dedicated output pins.

### Input interface

The `ui_in` bus controls the counter:

| Bit | Function |
|---|---|
| ui_in[0] | Counting enable |
| ui_in[1] | Load starting value into counter |
| ui_in[2] | Direction: 1 = up, 0 = down |
| ui_in[3] | Load lower starting-value byte |
| ui_in[4] | Load upper starting-value byte |
| ui_in[5] | Load counting step |
| ui_in[7:6] | Output selection |

The `uio_in` bus supplies the 8-bit data used to configure the starting value and counting step.

### Output interface

The `uo_out` bus provides four selectable values:

| ui_in[7:6] | Output |
|---|---|
| 00 | Counter bits [7:0] |
| 01 | Counter bits [15:8] |
| 10 | Overflow/underflow status |
| 11 | Configured counting step |

The bidirectional pins are configured as inputs. Therefore, `uio_out` and `uio_oe` are permanently zero.

### Counter operation

The counter operates on the rising edge of `clk`.

When `rst_n` is low, the counter and configuration registers are asynchronously reset.

When `ena` is high:
1. Configuration signals can load the starting value and counting step.
2. `ui_in[1]` loads the configured starting value into the counter and clears the status flag.
3. Otherwise, when `ui_in[0]` is high, the counter increments or decrements by the configured step.

Overflow is detected when an increment exceeds the 16-bit range. Underflow is detected when a decrement goes below zero.

## How to test

The design can be tested using the Tiny Tapeout Cocotb simulation environment.

The testbench verifies:

1. Asynchronous reset.
2. Loading the lower and upper starting-value bytes.
3. Loading the counting step.
4. Incrementing and decrementing.
5. Output selection.
6. Overflow detection.
7. Underflow detection.
8. Holding the counter when counting is disabled.
9. Clearing the status flag when a new starting value is loaded.

Both RTL simulation and gate-level simulation can be used to verify the design.

## External hardware

No external hardware is required.
