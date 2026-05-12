`default_nettype none

// Single-cycle RV32I core.
// Supports: LUI, AUIPC, JAL, JALR, BEQ, BNE, BLT, BGE, BLTU, BGEU,
//           LW, SW, all I-type arithmetic, all R-type arithmetic.
// Loads/stores are word-granularity only (LW/SW).

module rv32_core (
    input  wire        clk,
    input  wire        rst_n,
    input  wire        run,       // 0 = freeze PC

    // Debug read port (combinational)
    input  wire [4:0]  dbg_reg,
    output wire [31:0] dbg_rdata,
    output wire [31:0] dbg_pc,
    output wire        halted
);

// -----------------------------------------------------------------------
// PC
// -----------------------------------------------------------------------
reg [31:0] pc;
wire [31:0] pc_plus4 = pc + 32'd4;

// -----------------------------------------------------------------------
// Instruction fetch
// -----------------------------------------------------------------------
wire [31:0] instr;
rv32_imem u_imem (
    .addr  (pc[9:2]),
    .instr (instr)
);

// -----------------------------------------------------------------------
// Decode
// -----------------------------------------------------------------------
wire [4:0]  rs1, rs2, rd;
wire [31:0] imm;
wire [3:0]  alu_op;
wire        alu_src, reg_write, mem_read, mem_write, mem_to_reg;
wire        branch, jal, jalr, lui, auipc;
wire [2:0]  funct3;

rv32_decode u_dec (
    .instr      (instr),
    .rs1        (rs1),
    .rs2        (rs2),
    .rd         (rd),
    .imm        (imm),
    .alu_op     (alu_op),
    .alu_src    (alu_src),
    .reg_write  (reg_write),
    .mem_read   (mem_read),
    .mem_write  (mem_write),
    .mem_to_reg (mem_to_reg),
    .branch     (branch),
    .jal        (jal),
    .jalr       (jalr),
    .lui        (lui),
    .auipc      (auipc),
    .funct3     (funct3)
);

// -----------------------------------------------------------------------
// Register file
// -----------------------------------------------------------------------
wire [31:0] rdata1, rdata2;
wire [31:0] wb_data;

rv32_regfile u_rf (
    .clk      (clk),
    .we       (reg_write & run),
    .rs1      (rs1),
    .rs2      (rs2),
    .rd       (rd),
    .wdata    (wb_data),
    .rdata1   (rdata1),
    .rdata2   (rdata2),
    .dbg_sel  (dbg_reg),
    .dbg_data (dbg_rdata)
);

// -----------------------------------------------------------------------
// ALU
// -----------------------------------------------------------------------
wire [31:0] alu_a    = auipc ? pc : rdata1;
wire [31:0] alu_b_in = alu_src ? imm : rdata2;
wire [31:0] alu_result;
wire        alu_zero, alu_neg, alu_ovf;

rv32_alu u_alu (
    .a        (alu_a),
    .b        (alu_b_in),
    .op       (alu_op),
    .result   (alu_result),
    .zero     (alu_zero),
    .negative (alu_neg),
    .overflow (alu_ovf)
);

// -----------------------------------------------------------------------
// Branch resolution
// -----------------------------------------------------------------------
// The decoder selects ALU_SUB for BEQ/BNE, ALU_SLT for BLT/BGE, and
// ALU_SLTU for BLTU/BGEU.  For SLT/SLTU the ALU returns 1 when a<b, so:
//   BLT / BLTU:  taken when result==1  →  ~alu_zero
//   BGE / BGEU:  taken when result==0  →   alu_zero
reg branch_taken;
always @(*) begin
    case (funct3)
        3'b000:  branch_taken =  alu_zero;  // BEQ  (SUB == 0)
        3'b001:  branch_taken = ~alu_zero;  // BNE  (SUB != 0)
        3'b100:  branch_taken = ~alu_zero;  // BLT  (SLT == 1)
        3'b101:  branch_taken =  alu_zero;  // BGE  (SLT == 0)
        3'b110:  branch_taken = ~alu_zero;  // BLTU (SLTU == 1)
        3'b111:  branch_taken =  alu_zero;  // BGEU (SLTU == 0)
        default: branch_taken = 1'b0;
    endcase
end

// -----------------------------------------------------------------------
// Data memory
// -----------------------------------------------------------------------
wire [31:0] dmem_rdata;
rv32_dmem u_dmem (
    .clk   (clk),
    .we    (mem_write & run),
    .addr  (alu_result[7:2]),
    .wdata (rdata2),
    .rdata (dmem_rdata)
);

// -----------------------------------------------------------------------
// Writeback mux
// -----------------------------------------------------------------------
// JAL/JALR write PC+4; LUI passes imm; others: ALU result or mem
wire [31:0] wb_alu_or_mem = mem_to_reg ? dmem_rdata : alu_result;
assign wb_data = (jal | jalr) ? pc_plus4
               : lui          ? imm
               : wb_alu_or_mem;

// -----------------------------------------------------------------------
// Next PC
// -----------------------------------------------------------------------
wire [31:0] jalr_target = (rdata1 + imm) & ~32'd1;
wire [31:0] pc_next =
    jalr                      ? jalr_target          :
    jal                       ? (pc + imm)           :
    (branch & branch_taken)   ? (pc + imm)           :
                                pc_plus4;

always @(posedge clk or negedge rst_n) begin
    if (!rst_n)
        pc <= 32'd0;
    else if (run)
        pc <= pc_next;
end

// -----------------------------------------------------------------------
// Debug outputs
// -----------------------------------------------------------------------
assign dbg_pc = pc;
assign halted = ~run;

endmodule
