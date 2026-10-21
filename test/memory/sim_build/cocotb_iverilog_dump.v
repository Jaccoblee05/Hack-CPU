module cocotb_iverilog_dump();
initial begin
    $dumpfile("sim_build/ram_16k.fst");
    $dumpvars(0, ram_16k);
end
endmodule
