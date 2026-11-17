//will contain general registers and RAM

//counter
module program_counter(
    input logic clk,
    input logic rst,
    input logic inc,
    input logic load,
    input logic [15:0] pc_in,
    output logic [15:0] pc_out
);

    always @(posedge clk or posedge rst) begin
        if (rst) begin
            pc_out <= 16'b0;
        end else if (load) begin
            pc_out <= pc_in;
        end else if (inc) begin
            pc_out <= pc_out + 16'b1;
        end else begin
            pc_out <= pc_out;
        end
    end
endmodule

//16-bit register 

module reg_16b(
    input logic [15:0] data_in,
    input logic clk,
    input logic rst,
    input logic load,
    output logic [15:0] data_out
);

always @(posedge clk or posedge rst) begin

    if(rst) begin
        data_out <= 16'b0;
    end else if (load) begin
        data_out <= data_in;
    end
end
endmodule

module ram_16k(
    input logic [15:0] data_in,
    input logic [13:0] addr,
    input logic clk,
    input logic load,
    output logic [15:0] data_out
);

    logic [15:0] ram [0:16383]; //16k memory

    always @(posedge clk) begin
        if (load) begin
            ram[addr] <= data_in;
        end 
    end

    always @(*) begin
        data_out <= ram[addr];
    end
endmodule

