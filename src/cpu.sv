// =============================================================================
//  Hack CPU  (nand2tetris, Project 5)
// =============================================================================
//  OUTLINE ONLY: each section says what to build and which questions to answer.
//  The logic is yours to write.
//
//  Reference: nand2tetris Chapter 5 ("Computer Architecture") and the
//  CPU diagram in Figure 5.8 / the CPU.hdl stub.
// =============================================================================

module cpu(
    input  logic        clk,
    input  logic        rst,          // Hack calls this "reset": PC goes to 0
    input  logic [15:0] inM,          // M value from data memory (RAM[A])
    input  logic [15:0] instruction,  // current instruction from ROM[pc]
    output logic [15:0] outM,         // value to write into M
    output logic        writeM,       // 1 = write outM to RAM[addressM]
    output logic [14:0] addressM,     // address of M in data memory
    output logic [14:0] pc            // address of the next instruction
);

    // -------------------------------------------------------------------------
    // 0. Instruction format (keep this handy while writing the decode)
    // -------------------------------------------------------------------------
    //  A-instruction:  0 vvv vvvv vvvv vvvv        -> load 15-bit value into A
    //
    //  C-instruction:  1 1 1 a  c1 c2 c3 c4 c5 c6  d1 d2 d3  j1 j2 j3
    //  bit:           15 14 13 12 11 ...       6  5  4  3   2  1  0
    //
    //    a      : ALU y input comes from A (a=0) or M (a=1)
    //    c1..c6 : wire straight to ALU zx, nx, zy, ny, f, no
    //    d1     : store ALU result in A
    //    d2     : store ALU result in D
    //    d3     : store ALU result in M (writeM)
    //    j1 j2 j3 : jump if out < 0 / out = 0 / out > 0
    //
    //  Bits 14 and 13 are unused (always 1 for a C-instruction).


    // -------------------------------------------------------------------------
    // 1. Internal signals
    // -------------------------------------------------------------------------
    //  Declare the wires you need between the blocks below. Think about:
    //    - an "is this a C-instruction?" flag
    //    - A register: its input, output, and load enable
    //    - D register: its output and load enable
    //    - the ALU's y input (A or M) and the ALU output
    //    - the ALU flags zr and ng
    //    - the PC's load (jump) signal
    //    - a 16-bit internal PC value (your program_counter is 16 bits wide,
    //      but the pc port is 15 bits)
    


    // -------------------------------------------------------------------------
    // 2. Instruction decode
    // -------------------------------------------------------------------------
    //  - Use instruction[15] to tell A-instructions from C-instructions.
    //  - Name the fields from section 0 (a, comp bits, dest bits, jump bits).
    //  - Important: dest and jump bits only count for a C-instruction. An
    //    A-instruction's value bits must not load D, write M, or cause a jump.


    // -------------------------------------------------------------------------
    // 3. A-register input mux
    // -------------------------------------------------------------------------
    //  A gets either:
    //    - the instruction itself (A-instruction), or
    //    - the ALU output (C-instruction with d1 set).
    //  Which select signal picks between them?


    // -------------------------------------------------------------------------
    // 4. A register
    // -------------------------------------------------------------------------
    //  Load A when:  it's an A-instruction  OR  (C-instruction AND d1).
    //
    //  NOTE: reg_16b in memory.sv has no load enable and loads every cycle.
    //  Hack's Register chip needs one (out(t+1) = load ? in(t) : out(t)).
    //  Add the load input to reg_16b, or write a loadable version.


    // -------------------------------------------------------------------------
    // 5. D register
    // -------------------------------------------------------------------------
    //  Input is always the ALU output.
    //  Load D when:  C-instruction AND d2.


    // -------------------------------------------------------------------------
    // 6. ALU y-input mux  (A or M)
    // -------------------------------------------------------------------------
    //  Select with the 'a' bit (instruction[12]):
    //    a = 0 -> y = A register
    //    a = 1 -> y = inM


    // -------------------------------------------------------------------------
    // 7. ALU
    // -------------------------------------------------------------------------
    //  Instantiate alu (alu.sv):
    //    x  = D register
    //    y  = output of the mux in section 6
    //    zx..no = instruction[11:6]
    //  Keep the zr and ng outputs: the jump logic needs them.


    // -------------------------------------------------------------------------
    // 8. Memory outputs
    // -------------------------------------------------------------------------
    //  outM     = ALU output
    //  writeM   = C-instruction AND d3
    //  addressM = low 15 bits of the A register


    // -------------------------------------------------------------------------
    // 9. Jump logic
    // -------------------------------------------------------------------------
    //  From zr and ng, work out:
    //    negative = ng
    //    zero     = zr
    //    positive = neither negative nor zero
    //
    //  jump = C-instruction AND ( (j1 & negative) | (j2 & zero) | (j3 & positive) )
    //
    //  Check yourself against the 8 jump mnemonics:
    //    null JGT JEQ JGE JLT JNE JLE JMP  (j = 000 ... 111)


    // -------------------------------------------------------------------------
    // 10. Program counter
    // -------------------------------------------------------------------------
    //  Instantiate program_counter (memory.sv):
    //    pc_in = A register   (jump target is always A)
    //    load  = jump
    //    inc   = 1 whenever not jumping
    //    rst   = rst
    //  Drive the 15-bit pc output from the low bits of the counter.
    //
    //  Priority must be:  reset  >  load  >  inc  >  hold
    //  Compare that against the current program_counter code before using it.


endmodule

// =============================================================================
//  After the CPU: Computer (Project 5, top level)
// =============================================================================
//  - ROM32K:  address = pc, out = instruction          (load a .hack program)
//  - Memory:  RAM16K + Screen (8K) + Keyboard (1 word)
//             address = addressM, in = outM, load = writeM, out = inM
//             0x0000-0x3FFF RAM, 0x4000-0x5FFF Screen, 0x6000 Keyboard
//  - CPU:     wire the three together
//
//  Testing ideas (cocotb, like test/alutb and test/memory):
//    1. Unit-test the decode and jump logic with single instructions.
//    2. Run the course's Add.hack, Max.hack, and Rect.hack in a CPU+ROM+RAM
//       testbench and check RAM contents afterward.
//    3. Compare a cycle-by-cycle trace against the course's CPU.cmp file.
// =============================================================================
