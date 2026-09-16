from __future__ import annotations

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer

@cocotb.test
async def alutb(dut):
    dut.x.value = 1
    dut.y.value = 1
    dut.zx.value = 0
    dut.nx.value = 0
    dut.zy.value = 0
    dut.ny.value = 0
    dut.f.value = 1
    dut.no.value = 0


    await Timer(1, "ns")

    cocotb.log.info("Current out value is %r", dut.out.value)
    cocotb.log.info("Current zr value is %r", dut.zr.value)
    cocotb.log.info("Current ng value is %r", dut.ng.value)
   
    assert dut.out.value == 2

@cocotb.test
async def alutb2(dut):

    dut.x.value = 1
    dut.y.value = 1
    dut.zx.value = 1
    dut.nx.value = 0
    dut.zy.value = 1
    dut.ny.value = 0
    dut.f.value = 1
    dut.no.value = 0
    
    
    await Timer(1, "ns")
    
    cocotb.log.info("Current out value is %r", dut.out.value)
    cocotb.log.info("Current zr value is %r", dut.zr.value)
    cocotb.log.info("Current ng value is %r", dut.ng.value)
       
    assert dut.out.value == 0

@cocotb.test
async def alutb3(dut):

    dut.x.value = 100
    dut.y.value = 3452
    dut.zx.value = 1
    dut.nx.value = 1
    dut.zy.value = 1
    dut.ny.value = 1
    dut.f.value = 1
    dut.no.value = 1
    
    
    await Timer(1, "ns")

    cocotb.log.info("Current px value is %r", dut.px.value)
    cocotb.log.info("Current py value is %r", dut.py.value)
    cocotb.log.info("Current out value is %r", dut.out.value)
    cocotb.log.info("Current zr value is %r", dut.zr.value)
    cocotb.log.info("Current ng value is %r", dut.ng.value)
       
    assert dut.out.value == 1    

@cocotb.test
async def alutb4(dut):

    dut.x.value = 100
    dut.y.value = 3452
    dut.zx.value = 1
    dut.nx.value = 1
    dut.zy.value = 1
    dut.ny.value = 0
    dut.f.value = 1
    dut.no.value = 0
    
    
    await Timer(1, "ns")

    cocotb.log.info("Current px value is %r", dut.px.value)
    cocotb.log.info("Current py value is %r", dut.py.value)
    cocotb.log.info("Current out value is %r", dut.out.value)
    cocotb.log.info("Current zr value is %r", dut.zr.value)
    cocotb.log.info("Current ng value is %r", dut.ng.value)
       
    assert dut.out.value == -1

@cocotb.test
async def alutb5(dut):

    dut.x.value = 100
    dut.y.value = 3452
    dut.zx.value = 1
    dut.nx.value = 1
    dut.zy.value = 0
    dut.ny.value = 0
    dut.f.value = 1
    dut.no.value = 1
    
    
    await Timer(1, "ns")
    
    cocotb.log.info("Current out value is %r", dut.out.value)
    cocotb.log.info("Current zr value is %r", dut.zr.value)
    cocotb.log.info("Current ng value is %r", dut.ng.value)
       
    assert dut.out.value == -3452

@cocotb.test
async def alutb6(dut):

    dut.x.value = 100
    dut.y.value = 3452
    dut.zx.value = 0
    dut.nx.value = 0
    dut.zy.value = 0
    dut.ny.value = 1
    dut.f.value = 1
    dut.no.value = 1
    
    
    await Timer(1, "ns")
    
    cocotb.log.info("Current out value is %r", dut.out.value)
    cocotb.log.info("Current zr value is %r", dut.zr.value)
    cocotb.log.info("Current ng value is %r", dut.ng.value)
       
    assert dut.out.value == 3352

@cocotb.test
async def alutb7(dut):

    dut.x.value = 100
    dut.y.value = 3452
    dut.zx.value = 0
    dut.nx.value = 1
    dut.zy.value = 1
    dut.ny.value = 1
    dut.f.value = 1
    dut.no.value = 1
    
    
    await Timer(1, "ns")
    
    cocotb.log.info("Current out value is %r", dut.out.value)
    cocotb.log.info("Current zr value is %r", dut.zr.value)
    cocotb.log.info("Current ng value is %r", dut.ng.value)
       
    assert dut.out.value == 101

@cocotb.test
async def alutb8(dut):

    dut.x.value = '0000000000110010'
    dut.y.value = '0000000000110111'
    dut.zx.value = 0
    dut.nx.value = 0
    dut.zy.value = 0
    dut.ny.value = 0
    dut.f.value = 0
    dut.no.value = 0
    
    
    await Timer(1, "ns")
    
    cocotb.log.info("Current out value is %r", dut.out.value)
    cocotb.log.info("Current zr value is %r", dut.zr.value)
    cocotb.log.info("Current ng value is %r", dut.ng.value)
       
    assert dut.out.value == '0000000000110010' 

@cocotb.test
async def alutb8(dut):

    dut.x.value = '0000000000110010'
    dut.y.value = '0000000000110111'
    dut.zx.value = 0
    dut.nx.value = 1
    dut.zy.value = 0
    dut.ny.value = 1
    dut.f.value = 0
    dut.no.value = 1
    
    
    await Timer(1, "ns")
    
    cocotb.log.info("Current out value is %r", dut.out.value)
    cocotb.log.info("Current zr value is %r", dut.zr.value)
    cocotb.log.info("Current ng value is %r", dut.ng.value)
       
    assert dut.out.value == '0000000000110111' 