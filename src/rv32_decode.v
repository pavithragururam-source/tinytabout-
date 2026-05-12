`default_nettype none

// Combinational instruction decoder + control signal generator for RV32I.
module rv32_decode (
    input  wire [31:0] instr,

    // Register file ports
    output wire [4:0]  rs1,
    output wire [4:0]  rs2,
    output wire [4:0]  rd,

    // Immediate value (sign-extended, selected by format)
    output reg  [31:0] imm,

    // Control signals
    output reg  [3:0]  alu_op,
    output reg         alu_src,    // 0=rs2, 1=imm
    output reg         reg_write,
    output reg         mem_read,
    output reg         mem_write,
    output reg         mem_to_reg, // 0=alu result, 1=mem rdata
    output reg         branch,
    output reg         jal,
    output reg         jalr,
    output reg         lui,
    output reg         auipc,
    output reg  [2:0]  funct3
);

// Opcode definitions
localparam OP_LUI    = 7'b0110111;
localparam OP_AUIPC  = 7'b0010111;
localparam OP_JAL    = 7'b1101111;
localparam OP_JALR   = 7'b1100111;
localparam OP_BRANCH = 7'b1100011;
localparam OP_LOAD   = 7'b0000011;
localparam OP_STORE  = 7'b0100011;
localparam OP_IMM    = 7'b0010011;
localparam OP_REG    = 7'b0110011;

// ALU op codes — match rv32_alu.v
localparam ALU_ADD   = 4'd0;
localparam ALU_SUB   = 4'd1;
localparam ALU_AND   = 4'd2;
localparam ALU_OR    = 4'd3;
localparam ALU_XOR   = 4'd4;
localparam ALU_SLL   = 4'd5;
localparam ALU_SRL   = 4'd6;
localparam ALU_SRA   = 4'd7;
localparam ALU_SLT   = 4'd8;
localparam ALU_SLTU  = 4'd9;
localparam ALU_PASSB = 4'd10;

wire [6:0] opcode  = instr[6:0];
wire [6:0] funct7  = instr[31:25];
wire [2:0] f3      = instr[14:12];

assign rs1    = instr[19:15];
assign rs2    = instr[24:20];
assign rd     = instr[11:7];
assign funct3 = f3;

// Immediate formats
wire [31:0] imm_i = {{20{instr[31]}}, instr[31:20]};
wire [31:0] imm_s = {{20{instr[31]}}, instr[31:25], instr[11:7]};
wire [31:0] imm_b = {{19{instr[31]}}, instr[31], instr[7], instr[30:25], instr[11:8], 1'b0};
wire [31:0] imm_u = {instr[31:12], 12'b0};
wire [31:0] imm_j = {{11{instr[31]}}, instr[31], instr[19:12], instr[20], instr[30:21], 1'b0};

always @(*) begin
    // Defaults — safe NOP-like behaviour
    imm       = 32'd0;
    alu_op    = ALU_ADD;
    alu_src   = 1'b0;
    reg_write = 1'b0;
    mem_read  = 1'b0;
    mem_write = 1'b0;
    mem_to_reg = 1'b0;
    branch    = 1'b0;
    jal       = 1'b0;
    jalr      = 1'b0;
    lui       = 1'b0;
    auipc     = 1'b0;

    case (opcode)
        OP_LUI: begin
            imm       = imm_u;
            alu_op    = ALU_PASSB;
            alu_src   = 1'b1;
            reg_write = 1'b1;
            lui       = 1'b1;
        end

        OP_AUIPC: begin
            imm       = imm_u;
            alu_op    = ALU_ADD;
            alu_src   = 1'b1;
            reg_write = 1'b1;
            auipc     = 1'b1;
        end

        OP_JAL: begin
            imm       = imm_j;
            reg_write = 1'b1;
            jal       = 1'b1;
        end

        OP_JALR: begin
            imm       = imm_i;
            alu_op    = ALU_ADD;
            alu_src   = 1'b1;
            reg_write = 1'b1;
            jalr      = 1'b1;
        end

        OP_BRANCH: begin
            imm    = imm_b;
            alu_op = (f3 == 3'b000 || f3 == 3'b001) ? ALU_SUB   :
                     (f3 == 3'b100 || f3 == 3'b101) ? ALU_SLT   :
                                                       ALU_SLTU;
            branch = 1'b1;
        end

        OP_LOAD: begin
            imm        = imm_i;
            alu_op     = ALU_ADD;
            alu_src    = 1'b1;
            reg_write  = 1'b1;
            mem_read   = 1'b1;
            mem_to_reg = 1'b1;
        end

        OP_STORE: begin
            imm       = imm_s;
            alu_op    = ALU_ADD;
            alu_src   = 1'b1;
            mem_write = 1'b1;
        end

        OP_IMM: begin
            imm       = imm_i;
            alu_src   = 1'b1;
            reg_write = 1'b1;
            case (f3)
                3'b000: alu_op = ALU_ADD;
                3'b001: alu_op = ALU_SLL;
                3'b010: alu_op = ALU_SLT;
                3'b011: alu_op = ALU_SLTU;
                3'b100: alu_op = ALU_XOR;
                3'b101: alu_op = (funct7[5]) ? ALU_SRA : ALU_SRL;
                3'b110: alu_op = ALU_OR;
                3'b111: alu_op = ALU_AND;
                default: alu_op = ALU_ADD;
            endcase
            // For shifts, only lower 5 bits of imm are used (already handled in ALU)
        end

        OP_REG: begin
            reg_write = 1'b1;
            case (f3)
                3'b000: alu_op = (funct7[5]) ? ALU_SUB : ALU_ADD;
                3'b001: alu_op = ALU_SLL;
                3'b010: alu_op = ALU_SLT;
                3'b011: alu_op = ALU_SLTU;
                3'b100: alu_op = ALU_XOR;
                3'b101: alu_op = (funct7[5]) ? ALU_SRA : ALU_SRL;
                3'b110: alu_op = ALU_OR;
                3'b111: alu_op = ALU_AND;
                default: alu_op = ALU_ADD;
            endcase
        end

        default: begin
            // NOP / unknown — all signals remain at safe defaults
        end
    endcase
end

endmodule
