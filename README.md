# 16-bit Hack CPU (SystemVerilog)

A complete SystemVerilog implementation of the 16-bit Hack architecture, designed for high-performance hardware description and functional verification. This project follows the standard "Hack" architecture (from the Nand2Tetris project) while utilizing modern SystemVerilog features for modularity and clarity.

## 🚀 Project Overview
This repository contains a modular hardware design of a 16-bit CPU. It features a RISC-like instruction set, a dedicated ALU, and a split memory architecture (Instruction vs. Data).

## 🏗 Architecture Highlights
- **16-bit ALU**: Supports 18 distinct operations including logic (AND, OR, XOR, NOT), arithmetic (Add, Sub, Bitwise Shift), and comparison.
- **Instruction Memory**: Separate memory spaces for instructions and data to prevent collision.
- **Register A & D**: Hardware registers for intermediate values and data storage.
- **Sequential Logic**: Clean separation between combinational logic and clocked registers for predictable timing.
- **SystemVerilog**: Leverages SystemVerilog for improved readability and structural organization.


## ⚙️ Simulation & Verification

More info soon

## Disclaimer
This project is in a finalized state, while it is missing a ROM, it can be operated by manually inputting instructions. I decided to end it here and move onto a much more ambitious RISC-V CPU Project.
