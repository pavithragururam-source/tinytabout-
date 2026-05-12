`default_nettype none

// 64-word (256-byte) data RAM, byte-addressed, word-aligned accesses only.
module rv32_dmem (
    input  wire        clk,
    input  wire        we,
    input  wire [5:0]  addr,   // word address bits [7:2]
    input  wire [31:0] wdata,
    output wire [31:0] rdata
);

reg [31:0] mem [0:63];

integer i;
initial begin
    for (i = 0; i < 64; i = i + 1)
        mem[i] = 32'd0;
end

always @(posedge clk) begin
    if (we)
        mem[addr] <= wdata;
end

assign rdata = mem[addr];

endmodule
