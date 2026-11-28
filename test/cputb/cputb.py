from __future__ import annotations
import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer

@cocotb.test
async def cpu_tb(dut):
     Clock(dut.clk, 2, "ns").start() #same clock as memory testbench

     dut.rst.value = 0
     dut.inM.value = 0
     dut.instruction.value = 0

     #abstraction

     async def cpu_function(instruction: int, inM: int, reset: int):
          dut.instruction.value = instruction
          dut.inM.value = inM
          dut.rst.value = reset
          await RisingEdge(dut.clk)
          dut.rst.value = 0

     #checks run AFTER the clock edge, with the same instruction still applied:
     #A, D and pc have already updated, and outM is the ALU result using the NEW A and D.
     #expected_outM = None skips the outM check (outM is don't-care on A-instructions)
     async def cpu_check(expected_outM: int | None, expected_writeM: int, expected_addressM: int, expected_pc: int):
          await Timer(500, "ps") #under one 2 ns clock period: reads must be combinational
          actual_outM = int(dut.outM.value)
          actual_writeM = int(dut.writeM.value)
          actual_addressM = int(dut.addressM.value)
          actual_pc = int(dut.pc.value)

          cocotb.log.info(f"Checking CPU Outputs: Expected outM={expected_outM}, writeM={expected_writeM}, addressM={expected_addressM}, pc={expected_pc}; Got outM={actual_outM}, writeM={actual_writeM}, addressM={actual_addressM}, pc={actual_pc}")

          if expected_outM is not None:
               assert actual_outM == expected_outM, f"Mismatch in outM: Expected {expected_outM}, got {actual_outM}"
          assert actual_writeM == expected_writeM, f"Mismatch in writeM: Expected {expected_writeM}, got {actual_writeM}"
          assert actual_addressM == expected_addressM, f"Mismatch in addressM: Expected {expected_addressM}, got {actual_addressM}"
          assert actual_pc == expected_pc, f"Mismatch in pc: Expected {expected_pc}, got {actual_pc}"

     #test cases yippee
     await cpu_function(0b0000000000000000, 0, 1) #reset
     await cpu_check(0, 0, 0, 0)

     await cpu_function(0b000000000000111, 0, 0)
     await cpu_check(0, 0, 7, 1)

     await cpu_function(0b0000000000000000, 0, 1) #reset
     await cpu_check(0, 0, 0, 0)

     #reset beats a jump on the same cycle
     await cpu_function(0b0000000000010100, 0, 0) #@20
     await cpu_check(None, 0, 20, 1)
     await cpu_function(0b1110101010000111, 0, 1) #0;JMP (reset)
     await cpu_check(0, 0, 0, 0)

     #A-instructions whose value bits look like C-instruction fields
     await cpu_function(0b0000000000000111, 0, 0) #@7
     await cpu_check(None, 0, 7, 1)
     await cpu_function(0b0000000000001000, 0, 0) #@8
     await cpu_check(None, 0, 8, 2)
     await cpu_function(0b0000000000010000, 0, 0) #@16
     await cpu_check(None, 0, 16, 3)
     await cpu_function(0b1110001100000000, 0, 0) #D
     await cpu_check(0, 0, 16, 4)
     await cpu_function(0b0111111111111111, 0, 0) #@32767
     await cpu_check(None, 0, 32767, 5)

     #every ALU computation with D = 17, A = 3, M = 100 (no dest, so outM is the result)
     await cpu_function(0b0000000000000000, 0, 1) #@0 (reset)
     await cpu_check(None, 0, 0, 0)
     await cpu_function(0b0000000000010001, 0, 0) #@17
     await cpu_check(None, 0, 17, 1)
     await cpu_function(0b1110110000010000, 0, 0) #D=A
     await cpu_check(17, 0, 17, 2)
     await cpu_function(0b0000000000000011, 0, 0) #@3
     await cpu_check(None, 0, 3, 3)
     await cpu_function(0b1110101010000000, 100, 0) #0
     await cpu_check(0, 0, 3, 4)
     await cpu_function(0b1110111111000000, 100, 0) #1
     await cpu_check(1, 0, 3, 5)
     await cpu_function(0b1110111010000000, 100, 0) #-1
     await cpu_check(65535, 0, 3, 6)
     await cpu_function(0b1110001100000000, 100, 0) #D
     await cpu_check(17, 0, 3, 7)
     await cpu_function(0b1110110000000000, 100, 0) #A
     await cpu_check(3, 0, 3, 8)
     await cpu_function(0b1110001101000000, 100, 0) #!D
     await cpu_check(65518, 0, 3, 9)
     await cpu_function(0b1110110001000000, 100, 0) #!A
     await cpu_check(65532, 0, 3, 10)
     await cpu_function(0b1110001111000000, 100, 0) #-D
     await cpu_check(65519, 0, 3, 11)
     await cpu_function(0b1110110011000000, 100, 0) #-A
     await cpu_check(65533, 0, 3, 12)
     await cpu_function(0b1110011111000000, 100, 0) #D+1
     await cpu_check(18, 0, 3, 13)
     await cpu_function(0b1110110111000000, 100, 0) #A+1
     await cpu_check(4, 0, 3, 14)
     await cpu_function(0b1110001110000000, 100, 0) #D-1
     await cpu_check(16, 0, 3, 15)
     await cpu_function(0b1110110010000000, 100, 0) #A-1
     await cpu_check(2, 0, 3, 16)
     await cpu_function(0b1110000010000000, 100, 0) #D+A
     await cpu_check(20, 0, 3, 17)
     await cpu_function(0b1110010011000000, 100, 0) #D-A
     await cpu_check(14, 0, 3, 18)
     await cpu_function(0b1110000111000000, 100, 0) #A-D
     await cpu_check(65522, 0, 3, 19)
     await cpu_function(0b1110000000000000, 100, 0) #D&A
     await cpu_check(1, 0, 3, 20)
     await cpu_function(0b1110010101000000, 100, 0) #D|A
     await cpu_check(19, 0, 3, 21)
     await cpu_function(0b1111110000000000, 100, 0) #M
     await cpu_check(100, 0, 3, 22)
     await cpu_function(0b1111110001000000, 100, 0) #!M
     await cpu_check(65435, 0, 3, 23)
     await cpu_function(0b1111110011000000, 100, 0) #-M
     await cpu_check(65436, 0, 3, 24)
     await cpu_function(0b1111110111000000, 100, 0) #M+1
     await cpu_check(101, 0, 3, 25)
     await cpu_function(0b1111110010000000, 100, 0) #M-1
     await cpu_check(99, 0, 3, 26)
     await cpu_function(0b1111000010000000, 100, 0) #D+M
     await cpu_check(117, 0, 3, 27)
     await cpu_function(0b1111010011000000, 100, 0) #D-M
     await cpu_check(65453, 0, 3, 28)
     await cpu_function(0b1111000111000000, 100, 0) #M-D
     await cpu_check(83, 0, 3, 29)
     await cpu_function(0b1111000000000000, 100, 0) #D&M
     await cpu_check(0, 0, 3, 30)
     await cpu_function(0b1111010101000000, 100, 0) #D|M
     await cpu_check(117, 0, 3, 31)

     #overflow: 32767 + 1 = -32768 (65535 + 1 wraps to 32768 unsigned)
     await cpu_function(0b0111111111111111, 0, 0) #@32767
     await cpu_check(None, 0, 32767, 32)
     await cpu_function(0b1110110000010000, 0, 0) #D=A
     await cpu_check(32767, 0, 32767, 33)
     await cpu_function(0b1110011111010000, 0, 0) #D=D+1
     await cpu_check(32769, 0, 32767, 34)
     await cpu_function(0b1110001100000000, 0, 0) #D
     await cpu_check(32768, 0, 32767, 35)

     #all 8 destinations: D = 5, A = 10, D+1 = 6; read back D and A afterward
     await cpu_function(0b0000000000000000, 0, 1) #@0 (reset)
     await cpu_check(None, 0, 0, 0)
     await cpu_function(0b0000000000000101, 0, 0) #@5
     await cpu_check(None, 0, 5, 1)
     await cpu_function(0b1110110000010000, 0, 0) #D=A
     await cpu_check(5, 0, 5, 2)
     await cpu_function(0b0000000000001010, 0, 0) #@10
     await cpu_check(None, 0, 10, 3)
     await cpu_function(0b1110011111000000, 0, 0) #D+1
     await cpu_check(6, 0, 10, 4)
     await cpu_function(0b1110001100000000, 0, 0) #D
     await cpu_check(5, 0, 10, 5)
     await cpu_function(0b1110110000000000, 0, 0) #A
     await cpu_check(10, 0, 10, 6)
     await cpu_function(0b0000000000000000, 0, 1) #@0 (reset)
     await cpu_check(None, 0, 0, 0)
     await cpu_function(0b0000000000000101, 0, 0) #@5
     await cpu_check(None, 0, 5, 1)
     await cpu_function(0b1110110000010000, 0, 0) #D=A
     await cpu_check(5, 0, 5, 2)
     await cpu_function(0b0000000000001010, 0, 0) #@10
     await cpu_check(None, 0, 10, 3)
     await cpu_function(0b1110011111001000, 0, 0) #M=D+1
     await cpu_check(6, 1, 10, 4)
     await cpu_function(0b1110001100000000, 0, 0) #D
     await cpu_check(5, 0, 10, 5)
     await cpu_function(0b1110110000000000, 0, 0) #A
     await cpu_check(10, 0, 10, 6)
     await cpu_function(0b0000000000000000, 0, 1) #@0 (reset)
     await cpu_check(None, 0, 0, 0)
     await cpu_function(0b0000000000000101, 0, 0) #@5
     await cpu_check(None, 0, 5, 1)
     await cpu_function(0b1110110000010000, 0, 0) #D=A
     await cpu_check(5, 0, 5, 2)
     await cpu_function(0b0000000000001010, 0, 0) #@10
     await cpu_check(None, 0, 10, 3)
     await cpu_function(0b1110011111010000, 0, 0) #D=D+1
     await cpu_check(7, 0, 10, 4)
     await cpu_function(0b1110001100000000, 0, 0) #D
     await cpu_check(6, 0, 10, 5)
     await cpu_function(0b1110110000000000, 0, 0) #A
     await cpu_check(10, 0, 10, 6)
     await cpu_function(0b0000000000000000, 0, 1) #@0 (reset)
     await cpu_check(None, 0, 0, 0)
     await cpu_function(0b0000000000000101, 0, 0) #@5
     await cpu_check(None, 0, 5, 1)
     await cpu_function(0b1110110000010000, 0, 0) #D=A
     await cpu_check(5, 0, 5, 2)
     await cpu_function(0b0000000000001010, 0, 0) #@10
     await cpu_check(None, 0, 10, 3)
     await cpu_function(0b1110011111011000, 0, 0) #MD=D+1
     await cpu_check(7, 1, 10, 4)
     await cpu_function(0b1110001100000000, 0, 0) #D
     await cpu_check(6, 0, 10, 5)
     await cpu_function(0b1110110000000000, 0, 0) #A
     await cpu_check(10, 0, 10, 6)
     await cpu_function(0b0000000000000000, 0, 1) #@0 (reset)
     await cpu_check(None, 0, 0, 0)
     await cpu_function(0b0000000000000101, 0, 0) #@5
     await cpu_check(None, 0, 5, 1)
     await cpu_function(0b1110110000010000, 0, 0) #D=A
     await cpu_check(5, 0, 5, 2)
     await cpu_function(0b0000000000001010, 0, 0) #@10
     await cpu_check(None, 0, 10, 3)
     await cpu_function(0b1110011111100000, 0, 0) #A=D+1
     await cpu_check(6, 0, 6, 4)
     await cpu_function(0b1110001100000000, 0, 0) #D
     await cpu_check(5, 0, 6, 5)
     await cpu_function(0b1110110000000000, 0, 0) #A
     await cpu_check(6, 0, 6, 6)
     await cpu_function(0b0000000000000000, 0, 1) #@0 (reset)
     await cpu_check(None, 0, 0, 0)
     await cpu_function(0b0000000000000101, 0, 0) #@5
     await cpu_check(None, 0, 5, 1)
     await cpu_function(0b1110110000010000, 0, 0) #D=A
     await cpu_check(5, 0, 5, 2)
     await cpu_function(0b0000000000001010, 0, 0) #@10
     await cpu_check(None, 0, 10, 3)
     await cpu_function(0b1110011111101000, 0, 0) #AM=D+1
     await cpu_check(6, 1, 6, 4)
     await cpu_function(0b1110001100000000, 0, 0) #D
     await cpu_check(5, 0, 6, 5)
     await cpu_function(0b1110110000000000, 0, 0) #A
     await cpu_check(6, 0, 6, 6)
     await cpu_function(0b0000000000000000, 0, 1) #@0 (reset)
     await cpu_check(None, 0, 0, 0)
     await cpu_function(0b0000000000000101, 0, 0) #@5
     await cpu_check(None, 0, 5, 1)
     await cpu_function(0b1110110000010000, 0, 0) #D=A
     await cpu_check(5, 0, 5, 2)
     await cpu_function(0b0000000000001010, 0, 0) #@10
     await cpu_check(None, 0, 10, 3)
     await cpu_function(0b1110011111110000, 0, 0) #AD=D+1
     await cpu_check(7, 0, 6, 4)
     await cpu_function(0b1110001100000000, 0, 0) #D
     await cpu_check(6, 0, 6, 5)
     await cpu_function(0b1110110000000000, 0, 0) #A
     await cpu_check(6, 0, 6, 6)
     await cpu_function(0b0000000000000000, 0, 1) #@0 (reset)
     await cpu_check(None, 0, 0, 0)
     await cpu_function(0b0000000000000101, 0, 0) #@5
     await cpu_check(None, 0, 5, 1)
     await cpu_function(0b1110110000010000, 0, 0) #D=A
     await cpu_check(5, 0, 5, 2)
     await cpu_function(0b0000000000001010, 0, 0) #@10
     await cpu_check(None, 0, 10, 3)
     await cpu_function(0b1110011111111000, 0, 0) #AMD=D+1
     await cpu_check(7, 1, 6, 4)
     await cpu_function(0b1110001100000000, 0, 0) #D
     await cpu_check(6, 0, 6, 5)
     await cpu_function(0b1110110000000000, 0, 0) #A
     await cpu_check(6, 0, 6, 6)

     #all 8 jumps with D negative, zero, positive (jump target A = 100)
     await cpu_function(0b0000000000000000, 0, 1) #@0 (reset)
     await cpu_check(None, 0, 0, 0)
     await cpu_function(0b0000000000000011, 0, 0) #@3
     await cpu_check(None, 0, 3, 1)
     await cpu_function(0b1110110000010000, 0, 0) #D=A
     await cpu_check(3, 0, 3, 2)
     await cpu_function(0b1110001111010000, 0, 0) #D=-D
     await cpu_check(3, 0, 3, 3)
     await cpu_function(0b0000000001100100, 0, 0) #@100
     await cpu_check(None, 0, 100, 4)
     await cpu_function(0b1110001100000000, 0, 0) #D
     await cpu_check(65533, 0, 100, 5)
     await cpu_function(0b0000000000000000, 0, 1) #@0 (reset)
     await cpu_check(None, 0, 0, 0)
     await cpu_function(0b0000000000000011, 0, 0) #@3
     await cpu_check(None, 0, 3, 1)
     await cpu_function(0b1110110000010000, 0, 0) #D=A
     await cpu_check(3, 0, 3, 2)
     await cpu_function(0b1110001111010000, 0, 0) #D=-D
     await cpu_check(3, 0, 3, 3)
     await cpu_function(0b0000000001100100, 0, 0) #@100
     await cpu_check(None, 0, 100, 4)
     await cpu_function(0b1110001100000001, 0, 0) #D;JGT
     await cpu_check(65533, 0, 100, 5)
     await cpu_function(0b0000000000000000, 0, 1) #@0 (reset)
     await cpu_check(None, 0, 0, 0)
     await cpu_function(0b0000000000000011, 0, 0) #@3
     await cpu_check(None, 0, 3, 1)
     await cpu_function(0b1110110000010000, 0, 0) #D=A
     await cpu_check(3, 0, 3, 2)
     await cpu_function(0b1110001111010000, 0, 0) #D=-D
     await cpu_check(3, 0, 3, 3)
     await cpu_function(0b0000000001100100, 0, 0) #@100
     await cpu_check(None, 0, 100, 4)
     await cpu_function(0b1110001100000010, 0, 0) #D;JEQ
     await cpu_check(65533, 0, 100, 5)
     await cpu_function(0b0000000000000000, 0, 1) #@0 (reset)
     await cpu_check(None, 0, 0, 0)
     await cpu_function(0b0000000000000011, 0, 0) #@3
     await cpu_check(None, 0, 3, 1)
     await cpu_function(0b1110110000010000, 0, 0) #D=A
     await cpu_check(3, 0, 3, 2)
     await cpu_function(0b1110001111010000, 0, 0) #D=-D
     await cpu_check(3, 0, 3, 3)
     await cpu_function(0b0000000001100100, 0, 0) #@100
     await cpu_check(None, 0, 100, 4)
     await cpu_function(0b1110001100000011, 0, 0) #D;JGE
     await cpu_check(65533, 0, 100, 5)
     await cpu_function(0b0000000000000000, 0, 1) #@0 (reset)
     await cpu_check(None, 0, 0, 0)
     await cpu_function(0b0000000000000011, 0, 0) #@3
     await cpu_check(None, 0, 3, 1)
     await cpu_function(0b1110110000010000, 0, 0) #D=A
     await cpu_check(3, 0, 3, 2)
     await cpu_function(0b1110001111010000, 0, 0) #D=-D
     await cpu_check(3, 0, 3, 3)
     await cpu_function(0b0000000001100100, 0, 0) #@100
     await cpu_check(None, 0, 100, 4)
     await cpu_function(0b1110001100000100, 0, 0) #D;JLT
     await cpu_check(65533, 0, 100, 100)
     await cpu_function(0b0000000000000000, 0, 1) #@0 (reset)
     await cpu_check(None, 0, 0, 0)
     await cpu_function(0b0000000000000011, 0, 0) #@3
     await cpu_check(None, 0, 3, 1)
     await cpu_function(0b1110110000010000, 0, 0) #D=A
     await cpu_check(3, 0, 3, 2)
     await cpu_function(0b1110001111010000, 0, 0) #D=-D
     await cpu_check(3, 0, 3, 3)
     await cpu_function(0b0000000001100100, 0, 0) #@100
     await cpu_check(None, 0, 100, 4)
     await cpu_function(0b1110001100000101, 0, 0) #D;JNE
     await cpu_check(65533, 0, 100, 100)
     await cpu_function(0b0000000000000000, 0, 1) #@0 (reset)
     await cpu_check(None, 0, 0, 0)
     await cpu_function(0b0000000000000011, 0, 0) #@3
     await cpu_check(None, 0, 3, 1)
     await cpu_function(0b1110110000010000, 0, 0) #D=A
     await cpu_check(3, 0, 3, 2)
     await cpu_function(0b1110001111010000, 0, 0) #D=-D
     await cpu_check(3, 0, 3, 3)
     await cpu_function(0b0000000001100100, 0, 0) #@100
     await cpu_check(None, 0, 100, 4)
     await cpu_function(0b1110001100000110, 0, 0) #D;JLE
     await cpu_check(65533, 0, 100, 100)
     await cpu_function(0b0000000000000000, 0, 1) #@0 (reset)
     await cpu_check(None, 0, 0, 0)
     await cpu_function(0b0000000000000011, 0, 0) #@3
     await cpu_check(None, 0, 3, 1)
     await cpu_function(0b1110110000010000, 0, 0) #D=A
     await cpu_check(3, 0, 3, 2)
     await cpu_function(0b1110001111010000, 0, 0) #D=-D
     await cpu_check(3, 0, 3, 3)
     await cpu_function(0b0000000001100100, 0, 0) #@100
     await cpu_check(None, 0, 100, 4)
     await cpu_function(0b1110001100000111, 0, 0) #D;JMP
     await cpu_check(65533, 0, 100, 100)
     await cpu_function(0b0000000000000000, 0, 1) #@0 (reset)
     await cpu_check(None, 0, 0, 0)
     await cpu_function(0b0000000000000000, 0, 0) #@0
     await cpu_check(None, 0, 0, 1)
     await cpu_function(0b1110110000010000, 0, 0) #D=A
     await cpu_check(0, 0, 0, 2)
     await cpu_function(0b0000000001100100, 0, 0) #@100
     await cpu_check(None, 0, 100, 3)
     await cpu_function(0b1110001100000000, 0, 0) #D
     await cpu_check(0, 0, 100, 4)
     await cpu_function(0b0000000000000000, 0, 1) #@0 (reset)
     await cpu_check(None, 0, 0, 0)
     await cpu_function(0b0000000000000000, 0, 0) #@0
     await cpu_check(None, 0, 0, 1)
     await cpu_function(0b1110110000010000, 0, 0) #D=A
     await cpu_check(0, 0, 0, 2)
     await cpu_function(0b0000000001100100, 0, 0) #@100
     await cpu_check(None, 0, 100, 3)
     await cpu_function(0b1110001100000001, 0, 0) #D;JGT
     await cpu_check(0, 0, 100, 4)
     await cpu_function(0b0000000000000000, 0, 1) #@0 (reset)
     await cpu_check(None, 0, 0, 0)
     await cpu_function(0b0000000000000000, 0, 0) #@0
     await cpu_check(None, 0, 0, 1)
     await cpu_function(0b1110110000010000, 0, 0) #D=A
     await cpu_check(0, 0, 0, 2)
     await cpu_function(0b0000000001100100, 0, 0) #@100
     await cpu_check(None, 0, 100, 3)
     await cpu_function(0b1110001100000010, 0, 0) #D;JEQ
     await cpu_check(0, 0, 100, 100)
     await cpu_function(0b0000000000000000, 0, 1) #@0 (reset)
     await cpu_check(None, 0, 0, 0)
     await cpu_function(0b0000000000000000, 0, 0) #@0
     await cpu_check(None, 0, 0, 1)
     await cpu_function(0b1110110000010000, 0, 0) #D=A
     await cpu_check(0, 0, 0, 2)
     await cpu_function(0b0000000001100100, 0, 0) #@100
     await cpu_check(None, 0, 100, 3)
     await cpu_function(0b1110001100000011, 0, 0) #D;JGE
     await cpu_check(0, 0, 100, 100)
     await cpu_function(0b0000000000000000, 0, 1) #@0 (reset)
     await cpu_check(None, 0, 0, 0)
     await cpu_function(0b0000000000000000, 0, 0) #@0
     await cpu_check(None, 0, 0, 1)
     await cpu_function(0b1110110000010000, 0, 0) #D=A
     await cpu_check(0, 0, 0, 2)
     await cpu_function(0b0000000001100100, 0, 0) #@100
     await cpu_check(None, 0, 100, 3)
     await cpu_function(0b1110001100000100, 0, 0) #D;JLT
     await cpu_check(0, 0, 100, 4)
     await cpu_function(0b0000000000000000, 0, 1) #@0 (reset)
     await cpu_check(None, 0, 0, 0)
     await cpu_function(0b0000000000000000, 0, 0) #@0
     await cpu_check(None, 0, 0, 1)
     await cpu_function(0b1110110000010000, 0, 0) #D=A
     await cpu_check(0, 0, 0, 2)
     await cpu_function(0b0000000001100100, 0, 0) #@100
     await cpu_check(None, 0, 100, 3)
     await cpu_function(0b1110001100000101, 0, 0) #D;JNE
     await cpu_check(0, 0, 100, 4)
     await cpu_function(0b0000000000000000, 0, 1) #@0 (reset)
     await cpu_check(None, 0, 0, 0)
     await cpu_function(0b0000000000000000, 0, 0) #@0
     await cpu_check(None, 0, 0, 1)
     await cpu_function(0b1110110000010000, 0, 0) #D=A
     await cpu_check(0, 0, 0, 2)
     await cpu_function(0b0000000001100100, 0, 0) #@100
     await cpu_check(None, 0, 100, 3)
     await cpu_function(0b1110001100000110, 0, 0) #D;JLE
     await cpu_check(0, 0, 100, 100)
     await cpu_function(0b0000000000000000, 0, 1) #@0 (reset)
     await cpu_check(None, 0, 0, 0)
     await cpu_function(0b0000000000000000, 0, 0) #@0
     await cpu_check(None, 0, 0, 1)
     await cpu_function(0b1110110000010000, 0, 0) #D=A
     await cpu_check(0, 0, 0, 2)
     await cpu_function(0b0000000001100100, 0, 0) #@100
     await cpu_check(None, 0, 100, 3)
     await cpu_function(0b1110001100000111, 0, 0) #D;JMP
     await cpu_check(0, 0, 100, 100)
     await cpu_function(0b0000000000000000, 0, 1) #@0 (reset)
     await cpu_check(None, 0, 0, 0)
     await cpu_function(0b0000000000000011, 0, 0) #@3
     await cpu_check(None, 0, 3, 1)
     await cpu_function(0b1110110000010000, 0, 0) #D=A
     await cpu_check(3, 0, 3, 2)
     await cpu_function(0b0000000001100100, 0, 0) #@100
     await cpu_check(None, 0, 100, 3)
     await cpu_function(0b1110001100000000, 0, 0) #D
     await cpu_check(3, 0, 100, 4)
     await cpu_function(0b0000000000000000, 0, 1) #@0 (reset)
     await cpu_check(None, 0, 0, 0)
     await cpu_function(0b0000000000000011, 0, 0) #@3
     await cpu_check(None, 0, 3, 1)
     await cpu_function(0b1110110000010000, 0, 0) #D=A
     await cpu_check(3, 0, 3, 2)
     await cpu_function(0b0000000001100100, 0, 0) #@100
     await cpu_check(None, 0, 100, 3)
     await cpu_function(0b1110001100000001, 0, 0) #D;JGT
     await cpu_check(3, 0, 100, 100)
     await cpu_function(0b0000000000000000, 0, 1) #@0 (reset)
     await cpu_check(None, 0, 0, 0)
     await cpu_function(0b0000000000000011, 0, 0) #@3
     await cpu_check(None, 0, 3, 1)
     await cpu_function(0b1110110000010000, 0, 0) #D=A
     await cpu_check(3, 0, 3, 2)
     await cpu_function(0b0000000001100100, 0, 0) #@100
     await cpu_check(None, 0, 100, 3)
     await cpu_function(0b1110001100000010, 0, 0) #D;JEQ
     await cpu_check(3, 0, 100, 4)
     await cpu_function(0b0000000000000000, 0, 1) #@0 (reset)
     await cpu_check(None, 0, 0, 0)
     await cpu_function(0b0000000000000011, 0, 0) #@3
     await cpu_check(None, 0, 3, 1)
     await cpu_function(0b1110110000010000, 0, 0) #D=A
     await cpu_check(3, 0, 3, 2)
     await cpu_function(0b0000000001100100, 0, 0) #@100
     await cpu_check(None, 0, 100, 3)
     await cpu_function(0b1110001100000011, 0, 0) #D;JGE
     await cpu_check(3, 0, 100, 100)
     await cpu_function(0b0000000000000000, 0, 1) #@0 (reset)
     await cpu_check(None, 0, 0, 0)
     await cpu_function(0b0000000000000011, 0, 0) #@3
     await cpu_check(None, 0, 3, 1)
     await cpu_function(0b1110110000010000, 0, 0) #D=A
     await cpu_check(3, 0, 3, 2)
     await cpu_function(0b0000000001100100, 0, 0) #@100
     await cpu_check(None, 0, 100, 3)
     await cpu_function(0b1110001100000100, 0, 0) #D;JLT
     await cpu_check(3, 0, 100, 4)
     await cpu_function(0b0000000000000000, 0, 1) #@0 (reset)
     await cpu_check(None, 0, 0, 0)
     await cpu_function(0b0000000000000011, 0, 0) #@3
     await cpu_check(None, 0, 3, 1)
     await cpu_function(0b1110110000010000, 0, 0) #D=A
     await cpu_check(3, 0, 3, 2)
     await cpu_function(0b0000000001100100, 0, 0) #@100
     await cpu_check(None, 0, 100, 3)
     await cpu_function(0b1110001100000101, 0, 0) #D;JNE
     await cpu_check(3, 0, 100, 100)
     await cpu_function(0b0000000000000000, 0, 1) #@0 (reset)
     await cpu_check(None, 0, 0, 0)
     await cpu_function(0b0000000000000011, 0, 0) #@3
     await cpu_check(None, 0, 3, 1)
     await cpu_function(0b1110110000010000, 0, 0) #D=A
     await cpu_check(3, 0, 3, 2)
     await cpu_function(0b0000000001100100, 0, 0) #@100
     await cpu_check(None, 0, 100, 3)
     await cpu_function(0b1110001100000110, 0, 0) #D;JLE
     await cpu_check(3, 0, 100, 4)
     await cpu_function(0b0000000000000000, 0, 1) #@0 (reset)
     await cpu_check(None, 0, 0, 0)
     await cpu_function(0b0000000000000011, 0, 0) #@3
     await cpu_check(None, 0, 3, 1)
     await cpu_function(0b1110110000010000, 0, 0) #D=A
     await cpu_check(3, 0, 3, 2)
     await cpu_function(0b0000000001100100, 0, 0) #@100
     await cpu_check(None, 0, 100, 3)
     await cpu_function(0b1110001100000111, 0, 0) #D;JMP
     await cpu_check(3, 0, 100, 100)

     #A as destination and jump together: jumps to the OLD A
     await cpu_function(0b0000000000000000, 0, 1) #@0 (reset)
     await cpu_check(None, 0, 0, 0)
     await cpu_function(0b0000000000110010, 0, 0) #@50
     await cpu_check(None, 0, 50, 1)
     await cpu_function(0b1110110111100111, 0, 0) #A=A+1;JMP
     await cpu_check(52, 0, 51, 50)
     await cpu_function(0b1110110000000000, 0, 0) #A
     await cpu_check(51, 0, 51, 51)

     #program: Add (RAM[0] = 2 + 3, written on the M=D step)
     await cpu_function(0b0000000000000000, 0, 1) #@0 (reset)
     await cpu_check(None, 0, 0, 0)
     await cpu_function(0b0000000000000010, 0, 0) #@2
     await cpu_check(None, 0, 2, 1)
     await cpu_function(0b1110110000010000, 0, 0) #D=A
     await cpu_check(2, 0, 2, 2)
     await cpu_function(0b0000000000000011, 0, 0) #@3
     await cpu_check(None, 0, 3, 3)
     await cpu_function(0b1110000010010000, 0, 0) #D=D+A
     await cpu_check(8, 0, 3, 4)
     await cpu_function(0b0000000000000000, 0, 0) #@0
     await cpu_check(None, 0, 0, 5)
     await cpu_function(0b1110001100001000, 0, 0) #M=D
     await cpu_check(5, 1, 0, 6)

     #program: Max(RAM[0]=7, RAM[1]=3) -> RAM[2] = 7
     await cpu_function(0b0000000000000000, 0, 1) #@0 (reset)
     await cpu_check(None, 0, 0, 0)
     await cpu_function(0b0000000000000000, 7, 0) #@0
     await cpu_check(None, 0, 0, 1)
     await cpu_function(0b1111110000010000, 7, 0) #D=M
     await cpu_check(7, 0, 0, 2)
     await cpu_function(0b0000000000000001, 7, 0) #@1
     await cpu_check(None, 0, 1, 3)
     await cpu_function(0b1111010011010000, 3, 0) #D=D-M
     await cpu_check(1, 0, 1, 4)
     await cpu_function(0b0000000000001010, 3, 0) #@10
     await cpu_check(None, 0, 10, 5)
     await cpu_function(0b1110001100000001, 0, 0) #D;JGT
     await cpu_check(4, 0, 10, 10)
     await cpu_function(0b0000000000000000, 0, 0) #@0
     await cpu_check(None, 0, 0, 11)
     await cpu_function(0b1111110000010000, 7, 0) #D=M
     await cpu_check(7, 0, 0, 12)
     await cpu_function(0b0000000000000010, 7, 0) #@2
     await cpu_check(None, 0, 2, 13)
     await cpu_function(0b1110001100001000, 0, 0) #M=D
     await cpu_check(7, 1, 2, 14)

     #program: Max(RAM[0]=3, RAM[1]=7) -> RAM[2] = 7
     await cpu_function(0b0000000000000000, 0, 1) #@0 (reset)
     await cpu_check(None, 0, 0, 0)
     await cpu_function(0b0000000000000000, 3, 0) #@0
     await cpu_check(None, 0, 0, 1)
     await cpu_function(0b1111110000010000, 3, 0) #D=M
     await cpu_check(3, 0, 0, 2)
     await cpu_function(0b0000000000000001, 3, 0) #@1
     await cpu_check(None, 0, 1, 3)
     await cpu_function(0b1111010011010000, 7, 0) #D=D-M
     await cpu_check(65525, 0, 1, 4)
     await cpu_function(0b0000000000001010, 7, 0) #@10
     await cpu_check(None, 0, 10, 5)
     await cpu_function(0b1110001100000001, 0, 0) #D;JGT
     await cpu_check(65532, 0, 10, 6)
     await cpu_function(0b0000000000000001, 0, 0) #@1
     await cpu_check(None, 0, 1, 7)
     await cpu_function(0b1111110000010000, 7, 0) #D=M
     await cpu_check(7, 0, 1, 8)
     await cpu_function(0b0000000000001100, 7, 0) #@12
     await cpu_check(None, 0, 12, 9)
     await cpu_function(0b1110101010000111, 0, 0) #0;JMP
     await cpu_check(0, 0, 12, 12)
     await cpu_function(0b0000000000000010, 0, 0) #@2
     await cpu_check(None, 0, 2, 13)
     await cpu_function(0b1110001100001000, 0, 0) #M=D
     await cpu_check(7, 1, 2, 14)

     #program: sum 1..3 into RAM[1] (RAM[0] is the counter)
     await cpu_function(0b0000000000000000, 0, 1) #@0 (reset)
     await cpu_check(None, 0, 0, 0)
     await cpu_function(0b0000000000000011, 0, 0) #@3
     await cpu_check(None, 0, 3, 1)
     await cpu_function(0b1110110000010000, 0, 0) #D=A
     await cpu_check(3, 0, 3, 2)
     await cpu_function(0b0000000000000000, 0, 0) #@0
     await cpu_check(None, 0, 0, 3)
     await cpu_function(0b1110001100001000, 0, 0) #M=D
     await cpu_check(3, 1, 0, 4)
     await cpu_function(0b0000000000000001, 3, 0) #@1
     await cpu_check(None, 0, 1, 5)
     await cpu_function(0b1110101010001000, 0, 0) #M=0
     await cpu_check(0, 1, 1, 6)
     await cpu_function(0b0000000000000000, 0, 0) #@0
     await cpu_check(None, 0, 0, 7)
     await cpu_function(0b1111110000010000, 3, 0) #D=M
     await cpu_check(3, 0, 0, 8)
     await cpu_function(0b0000000000000001, 3, 0) #@1
     await cpu_check(None, 0, 1, 9)
     await cpu_function(0b1111000010001000, 0, 0) #M=D+M
     await cpu_check(3, 1, 1, 10)
     await cpu_function(0b0000000000000000, 3, 0) #@0
     await cpu_check(None, 0, 0, 11)
     await cpu_function(0b1111110010011000, 3, 0) #MD=M-1
     await cpu_check(2, 1, 0, 12)
     await cpu_function(0b0000000000000110, 2, 0) #@6
     await cpu_check(None, 0, 6, 13)
     await cpu_function(0b1110001100000001, 0, 0) #D;JGT
     await cpu_check(2, 0, 6, 6)
     await cpu_function(0b0000000000000000, 0, 0) #@0
     await cpu_check(None, 0, 0, 7)
     await cpu_function(0b1111110000010000, 2, 0) #D=M
     await cpu_check(2, 0, 0, 8)
     await cpu_function(0b0000000000000001, 2, 0) #@1
     await cpu_check(None, 0, 1, 9)
     await cpu_function(0b1111000010001000, 3, 0) #M=D+M
     await cpu_check(5, 1, 1, 10)
     await cpu_function(0b0000000000000000, 5, 0) #@0
     await cpu_check(None, 0, 0, 11)
     await cpu_function(0b1111110010011000, 2, 0) #MD=M-1
     await cpu_check(1, 1, 0, 12)
     await cpu_function(0b0000000000000110, 1, 0) #@6
     await cpu_check(None, 0, 6, 13)
     await cpu_function(0b1110001100000001, 0, 0) #D;JGT
     await cpu_check(1, 0, 6, 6)
     await cpu_function(0b0000000000000000, 0, 0) #@0
     await cpu_check(None, 0, 0, 7)
     await cpu_function(0b1111110000010000, 1, 0) #D=M
     await cpu_check(1, 0, 0, 8)
     await cpu_function(0b0000000000000001, 1, 0) #@1
     await cpu_check(None, 0, 1, 9)
     await cpu_function(0b1111000010001000, 5, 0) #M=D+M
     await cpu_check(6, 1, 1, 10)
     await cpu_function(0b0000000000000000, 6, 0) #@0
     await cpu_check(None, 0, 0, 11)
     await cpu_function(0b1111110010011000, 1, 0) #MD=M-1
     await cpu_check(0, 1, 0, 12)
     await cpu_function(0b0000000000000110, 0, 0) #@6
     await cpu_check(None, 0, 6, 13)
     await cpu_function(0b1110001100000001, 0, 0) #D;JGT
     await cpu_check(0, 0, 6, 14)
     #RAM[1] should now be 6 (the M=D+M step's outM shows each partial sum)

     #negative numbers in A (needs a 16-bit A register) -- last, so a failure here doesn't hide the rest
     await cpu_function(0b0000000000000000, 0, 1) #@0 (reset)
     await cpu_check(None, 0, 0, 0)
     await cpu_function(0b1110111010100000, 0, 0) #A=-1
     await cpu_check(65535, 0, 32767, 1)
     await cpu_function(0b1110110000010000, 0, 0) #D=A
     await cpu_check(65535, 0, 32767, 2)
     await cpu_function(0b1110001100000000, 0, 0) #D
     await cpu_check(65535, 0, 32767, 3)
     await cpu_function(0b0000000000000101, 0, 0) #@5
     await cpu_check(None, 0, 5, 4)
     await cpu_function(0b1110110011100000, 0, 0) #A=-A
     await cpu_check(5, 0, 32763, 5)
     await cpu_function(0b1110110000010000, 0, 0) #D=A
     await cpu_check(65531, 0, 32763, 6)
     await cpu_function(0b1110001100000000, 0, 0) #D
     await cpu_check(65531, 0, 32763, 7)
