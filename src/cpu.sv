`include "../../src/memory.sv"
`include "../../src/alu.sv"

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

    logic c1, c2, c3, c4, c5, c6; // ALU control bits
    logic d1, d2, d3;          // destination bits
    logic j1, j2, j3;          // jump bits
    logic [15:0]outD;          // D outputs
    logic zr, ng;              // ALU flags
    logic jump;                 // jump signal
    logic inc;
    logic [15:0] a_reg_in;
    logic a_load;
    logic [15:0] y_input;
    logic [15:0] a_reg_out;

    //A-reg
    reg_16b a_reg(
                .data_in(a_reg_in),
                .clk(clk),
                .rst(rst),
                .load(a_load), // Always load for A-instruction
                .data_out(a_reg_out)
            );
 
    // D-reg
    reg_16b d_reg(
                .data_in(outM),
                .clk(clk),
                .rst(rst),
                .load(d2), // Load D if d2 is set
                .data_out(outD)
            );

    // ALU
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

     program_counter pc_inst(
        .clk(clk),
        .rst(rst),
        .inc(inc),
        .load(jump),
        .pc_in(addressM),
        .pc_out(pc)
    );

    //for ease I will decode the instructions immediately
    always @(*) begin
        if (instruction[15] == 1'b0) begin
            // A-instruction
            writeM = 1'b0;
            c1 = 1'b0;
            c2 = 1'b0;
            c3 = 1'b0;
            c4 = 1'b0;
            c5 = 1'b0;
            c6 = 1'b0;
            d1 = 1'b0;
            d2 = 1'b0;
            d3 = 1'b0;
            j1 = 1'b0;
            j2 = 1'b0;
            j3 = 1'b0;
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
            c1 = 1'b0;
            c2 = 1'b0;
            c3 = 1'b0;
            c4 = 1'b0;
            c5 = 1'b0;
            c6 = 1'b0;
            d1 = 1'b0;
            d2 = 1'b0;
            d3 = 1'b0;
            j1 = 1'b0;
            j2 = 1'b0;
            j3 = 1'b0;
        end
    end


    //register A
    always @(*) begin
        if (instruction[15] == 1'b0) begin
            a_load = 1'b1; // Load A for A-instruction
            a_reg_in = instruction[14:0]; 
        end else if (instruction[15:13] == 3'b111) begin
            a_load = d1; // Load A if d1 is set
            a_reg_in = outM; // Load A with ALU output  
        end 
    end

    // ALU

    always @(*) begin
        
            if (instruction[12] == 1'b0) begin
                y_input = a_reg_out; // A register
            end else begin
                y_input = inM; // M value from memory
            end
        
    end

//jump logic
always @(*) begin
   if (j1 & ng) begin
       jump = 1'b1;
       inc = 1'b0; // Do not increment PC if jump occurs
       addressM = a_reg_out; // Set addressM to A register value
   end else if (j2 & zr) begin
       jump = 1'b1;
    inc = 1'b0; // Do not increment PC if jump occurs
    addressM = a_reg_out; // Set addressM to A register value
   end else if (j3 & ~ng & ~zr) begin
       jump = 1'b1;
       inc = 1'b0; // Do not increment PC if jump occurs
         addressM = a_reg_out; // Set addressM to A register value
   end else begin
       jump = 1'b0;
        inc = 1'b1; // Increment PC if no jump
        addressM = a_reg_out; // Set addressM to A register value
   end
end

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
