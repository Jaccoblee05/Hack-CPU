
module alu(
input logic[15:0] x, y,
input logic zx, nx, zy, ny, f, no,
output logic[15:0] out,
output logic zr, ng
);

logic[15:0] px, xn, py, yn, fout;

always @(*) begin
if (zx) begin
     px = 16'b0;
end else begin
     px = x;
end

if (nx) begin
     xn = ~px;
end else begin
     xn = px;
end

if (zy) begin
     py = 16'b0;
end else begin
     py = y;
end

if (ny) begin
     yn = ~py;
end else begin
     yn = py;
end

if (f) begin
     fout = xn + yn;
end else begin
     fout = xn & yn;
end

if (no) begin
    out = ~fout;
end else begin
    out = fout;
end
if (out == 16'b0) begin
    zr = 1'b1;
end else begin
    zr = 1'b0;
end

if (out[15] == 1'b1) begin
    ng = 1'b1;
end else begin
    ng = 1'b0;
end
end



endmodule