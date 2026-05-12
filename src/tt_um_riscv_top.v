`default_nettype none

// Tiny Tapeout top-level wrapper for the TinyRV32 core.
//
// Pin mapping (see info.yaml for full description):
//   ui_in[4:0]  — dbg_reg_sel : register to observe (0-31)
//   ui_in[6:5]  — dbg_byte    : byte lane of that register (0=LSB)
//   ui_in[7]    — run         : 1=run CPU, 0=hold
//   uo_out[7:0] — selected byte of observed register
//   uio_out[0]  — halted flag
//   uio_out[7:1] — pc[7:1]

module tt_um_riscv_top (
    input  wire [7:0] ui_in,
    output wire [7:0] uo_out,
    input  wire [7:0] uio_in,
    output wire [7:0] uio_out,
    output wire [7:0] uio_oe,
    input  wire       ena,
    input  wire       clk,
    input  wire       rst_n
);

// Unused bidirectional inputs
wire _unused = &{ena, uio_in};

wire [4:0]  dbg_reg  = ui_in[4:0];
wire [1:0]  dbg_byte = ui_in[6:5];
wire        run      = ui_in[7];

wire [31:0] dbg_rdata;
wire [31:0] dbg_pc;
wire        halted;

rv32_core u_core (
    .clk       (clk),
    .rst_n     (rst_n),
    .run       (run),
    .dbg_reg   (dbg_reg),
    .dbg_rdata (dbg_rdata),
    .dbg_pc    (dbg_pc),
    .halted    (halted)
);

// Select byte lane of the observed register
reg [7:0] dbg_byte_out;
always @(*) begin
    case (dbg_byte)
        2'b00: dbg_byte_out = dbg_rdata[7:0];
        2'b01: dbg_byte_out = dbg_rdata[15:8];
        2'b10: dbg_byte_out = dbg_rdata[23:16];
        2'b11: dbg_byte_out = dbg_rdata[31:24];
    endcase
end

assign uo_out  = dbg_byte_out;

// All uio pins are outputs
assign uio_oe  = 8'hFF;
assign uio_out = {dbg_pc[7:1], halted};

endmodule
