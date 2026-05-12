`default_nettype none

module rv32_regfile (
    input  wire        clk,
    input  wire        we,
    input  wire [4:0]  rs1,
    input  wire [4:0]  rs2,
    input  wire [4:0]  rd,
    input  wire [31:0] wdata,
    output wire [31:0] rdata1,
    output wire [31:0] rdata2,
    input  wire [4:0]  dbg_sel,
    output wire [31:0] dbg_data
);

reg [31:0] regs [0:31];

integer i;
initial begin
    for (i = 0; i < 32; i = i + 1)
        regs[i] = 32'd0;
end

always @(posedge clk) begin
    if (we && rd != 5'd0)
        regs[rd] <= wdata;
end

// x0 is hardwired to 0
assign rdata1  = (rs1 == 5'd0) ? 32'd0 : regs[rs1];
assign rdata2  = (rs2 == 5'd0) ? 32'd0 : regs[rs2];
assign dbg_data = (dbg_sel == 5'd0) ? 32'd0 : regs[dbg_sel];

endmodule
