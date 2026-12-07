import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles, FallingEdge, RisingEdge, Timer


async def cycle(dut, ui=0, data=0, ena=1):
    await FallingEdge(dut.clk)
    dut.ui_in.value = ui
    dut.uio_in.value = data
    dut.ena.value = ena
    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")


async def read_output(dut, selection):
    dut.ui_in.value = selection << 6
    await Timer(1, unit="ns")
    return int(dut.uo_out.value)


@cocotb.test()
async def test_counter(dut):
    dut._log.info("Starting 16-bit counter tests")

    cocotb.start_soon(Clock(dut.clk, 1000, unit="ns").start())

    dut.ena.value = 1
    dut.ui_in.value = 0
    dut.uio_in.value = 0
    dut.rst_n.value = 0

    await ClockCycles(dut.clk, 2)
    await Timer(1, unit="ns")

    assert await read_output(dut, 0) == 0

    await FallingEdge(dut.clk)
    dut.rst_n.value = 1

    # Configure starting value: 0xFFFE
    await cycle(dut, ui=1 << 3, data=0xFE)
    await cycle(dut, ui=1 << 4, data=0xFF)
    # Configure step = 5
    await cycle(dut, ui=1 << 5, data=5)
    # Load starting value into counter
    await cycle(dut, ui=1 << 1)

    assert await read_output(dut, 0) == 0xFE
    assert await read_output(dut, 1) == 0xFF

    # Count up: 0xFFFE + 5 = 0x0003
    await cycle(dut, ui=(1 << 0) | (1 << 2))

    assert await read_output(dut, 0) == 0x03
    assert await read_output(dut, 1) == 0x00
    # Overflow flag
    assert await read_output(dut, 2) == 1
    # Verify configured step
    assert await read_output(dut, 3) == 5

    # Configure starting value = 3
    await cycle(dut, ui=1 << 3, data=3)
    await cycle(dut, ui=1 << 4, data=0)
    # Load counter and clear status
    await cycle(dut, ui=1 << 1)

    assert await read_output(dut, 2) == 0

    # Count down: 3 - 5 = 0xFFFE
    await cycle(dut, ui=1 << 0)

    assert await read_output(dut, 0) == 0xFE
    assert await read_output(dut, 1) == 0xFF
    # Underflow flag
    assert await read_output(dut, 2) == 1

    # Counter must hold when counting is disabled
    await cycle(dut, ui=0)

    assert await read_output(dut, 0) == 0xFE
    assert await read_output(dut, 1) == 0xFF

    # Bidirectional pins are unused outputs
    assert int(dut.uio_out.value) == 0
    assert int(dut.uio_oe.value) == 0

    dut._log.info("All counter tests passed")
