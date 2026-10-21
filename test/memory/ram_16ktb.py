from __future__ import annotations
import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer

@cocotb.test
async def ram_16ktb(dut):
    Clock(dut.clk, 2, "ns").start()  # Create a clock with a period of 2 ns

    dut.addr.value = 0
    dut.data_in.value = 0
    dut.load.value = 0
    

#testbench abstraction thanks gemini
    async def ram_write(addr: int, data: int):
        
        dut.addr.value = addr
        dut.data_in.value = data
        dut.load.value = 1
        await RisingEdge(dut.clk)
        dut.load.value = 0

    async def ram_check(addr: int, expected: int):
        
        dut.addr.value = addr
        await Timer(3, "ns")  # Adjust based on your RAM's read latency/combinational delay
        
        actual = int(dut.data_out.value)
        cocotb.log.info(f"Checking Addr {addr}: Expected={expected}, Got={actual}")
        assert actual == expected, f"Mismatch at Addr {addr}: Expected {expected}, got {actual}"
    
    await ram_write(0, 0)
    await ram_check(0, 0)

    await ram_write(1, 1024)
    await ram_check(1, 1024)

    await ram_write(1600, 500)
    await ram_check(1600, 500)

    await ram_write(231, 999)
    await ram_check(231, 999)

    await ram_check(0, 0)
    await ram_check(1, 1024)
    await ram_check(1600, 500)
    await ram_check(231, 999)


