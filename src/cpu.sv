// =============================================================================
//  Hack CPU  (nand2tetris, Project 5)
// =============================================================================
//  OUTLINE ONLY: each section says what to build and which questions to answer.
//  The logic is yours to write.
//
//  Reference: nand2tetris Chapter 5 ("Computer Architecture") and the
//  CPU diagram in Figure 5.8 / the CPU.hdl stub.
// =============================================================================
include "memory.sv"
include "alu.sv"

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

    logic c1, c2, c3, c4, c5, c6; // ALU control bits
    logic d1, d2, d3;          // destination bits
    logic j1, j2, j3;          // jump bits
    logic [15:0]outD;          // ALU outputs
    logic zr, ng;              // ALU flags

    //for ease I will decode the instructions immediately
    always @(*) begin
        if (instruction[15] == 1'b0) begin
            // A-instruction
            writeM = 1'b0;
        end else if (instruction[15:13] == 3'b111) begin
            // C-instruction
            c1 = instruction[11];
            c2 = instruction[10];
            c3 = instruction[9];
            c4 = instruction[8];
            c5 = instruction[7];
            c6 = instruction[6];
            d1 = instruction[5];
            d2 = instruction[4];
            d3 = instruction[3];
            j1 = instruction[2];
            j2 = instruction[1];
            j3 = instruction[0];
            writeM = d3; // Write to M if d3 is set 
        end else begin
            writeM = 1'b0; // Default case for safety
        end
    end


    //register A
    always @(*) begin
        if (instruction[15] == 1'b0) begin
            reg_16b a_reg(
                .data_in(instruction[14:0]),
                .clk(clk),
                .rst(rst),
                .load(1'b1), // Always load for A-instruction
                .data_out(addressM)
            );
        end else if (instruction[15:13] == 3'b111) begin
            reg_16b c_reg(
                .data_in(outM),
                .clk(clk),
                .rst(rst),
                .load(d1), // Load A if d1 is set
                .data_out(addressM)
            );
            ==
        end 

    end


    // D register
    always @(*) begin
        if (instruction[15:13] == 3'b111) begin
            reg_16b d_reg(
                .data_in(outM),
                .clk(clk),
                .rst(rst),
                .load(d2), // Load D if d2 is set
                .data_out(outD)
            );
        end

    end

    // ALU

    always @(*) begin
        logic [15:0] y_input;
            if (instruction[12] == 1'b0) begin
                y_input = addressM; // A register
            end else begin
                y_input = inM; // M value from memory
            end
        alu alu_inst(
            .x(outD),
            .y(y_input),
            .zx(c1),
            .nx(c2),
            .zy(c3),
            .ny(c4),
            .f(c5),
            .no(c6),
            .out(outM),
            .zr(zr),
            .ng(ng)
        );
    end

//jump logic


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
