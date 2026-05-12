`default_nettype none

// 256-word (1KB) instruction ROM.
// AUTO-GENERATED from test/gen_rom.py — edit that script, not this file.
//
// Program covers all major RV32I instruction groups:
//   R-type:  ADD SUB AND OR XOR SLL SRL SRA SLT SLTU
//   I-type:  ADDI ANDI ORI XORI SLTI SLTIU SLLI SRLI SRAI LW
//   U-type:  LUI AUIPC
//   J-type:  JAL JALR
//   S-type:  SW
//   B-type:  BEQ BNE BLT BGE BLTU BGEU
//   Ends with: x31=0xAA (PASS) or x31=0xFF (FAIL)

module rv32_imem (
    input  wire [7:0]  addr,   // word address (PC[9:2])
    output wire [31:0] instr
);

reg [31:0] mem [0:255];

initial begin : rom_init
    integer k;
    for (k = 0; k < 256; k = k + 1)
        mem[k] = 32'h00000013;  // NOP (ADDI x0,x0,0)

    // ── Section 1: Setup ────────────────────────────────────────────────
    mem[  0] = 32'h02a00093;  //   0: x1 = 42
    mem[  1] = 32'h00d00113;  //   4: x2 = 13

    // ── Section 2: R-type arithmetic ────────────────────────────────────
    mem[  2] = 32'h002081b3;  //   8: x3  = 55
    mem[  3] = 32'h40208233;  //  12: x4  = 29
    mem[  4] = 32'h0020f2b3;  //  16: x5  = 8   (0x2A & 0x0D)
    mem[  5] = 32'h0020e333;  //  20: x6  = 47  (0x2A | 0x0D)
    mem[  6] = 32'h0020c3b3;  //  24: x7  = 39  (0x2A ^ 0x0D)
    mem[  7] = 32'h00209433;  //  28: x8  = 344064  (42 << 13)
    mem[  8] = 32'h0020d4b3;  //  32: x9  = 0   (42 >> 13)
    mem[  9] = 32'h4020d533;  //  36: x10 = 0   (positive, same as srl)
    mem[ 10] = 32'h001125b3;  //  40: x11 = 1   (13 < 42 signed)
    mem[ 11] = 32'h00113633;  //  44: x12 = 1   (13 < 42 unsigned)

    // ── Section 3: I-type ALU ────────────────────────────────────────────
    mem[ 12] = 32'h00f0f693;  //  48: x13 = 10  (42 & 0xF)
    mem[ 13] = 32'h0800e713;  //  52: x14 = 170 (42 | 0x80)
    mem[ 14] = 32'h0ff0c793;  //  56: x15 = 213 (42 ^ 0xFF)
    mem[ 15] = 32'h01412813;  //  60: x16 = 1   (13 < 20 signed)
    mem[ 16] = 32'h01413893;  //  64: x17 = 1   (13 < 20 unsigned)
    mem[ 17] = 32'h00209913;  //  68: x18 = 168 (42 << 2)
    mem[ 18] = 32'h0010d993;  //  72: x19 = 21  (42 >> 1)
    mem[ 19] = 32'h4010da13;  //  76: x20 = 21  (42 >>> 1, positive)

    // ── Section 4: LUI / AUIPC ───────────────────────────────────────────
    mem[ 20] = 32'h00001ab7;  //  80: x21 = 0x1000 (LUI 1)
    mem[ 21] = 32'h00000b17;  //  84: x22 = 84 (AUIPC, PC=byte 84)

    // ── Section 5: Store results ─────────────────────────────────────────
    mem[ 22] = 32'h00302023;  //  88: mem[0] = 55
    mem[ 23] = 32'h00402223;  //  92: mem[1] = 29
    mem[ 24] = 32'h00502423;  //  96: mem[2] = 8
    mem[ 25] = 32'h01502623;  // 100: mem[3] = 0x1000

    // ── Section 6: Load-word test ─────────────────────────────────────────
    mem[ 26] = 32'h00002b83;  // 104: x23 = mem[0] = 55

    // ── Section 7: JAL test ──────────────────────────────────────────────
    mem[ 27] = 32'h00800c6f;  // 108: x24=112; jump +8 to addr 29
    mem[ 28] = 32'h0a00006f;  // 112: jal → fail  (unreachable)
    mem[ 29] = 32'h00000013;  // 116: NOP — JAL test passed

    // ── Section 8: JALR test ─────────────────────────────────────────────
    mem[ 30] = 32'h08400c93;  // 120: x25 = 132 (byte addr of addr 33)
    mem[ 31] = 32'h000c8d67;  // 124: x26=128; jump to x25 (addr 33)
    mem[ 32] = 32'h0900006f;  // 128: jal → fail  (unreachable)
    mem[ 33] = 32'h00000013;  // 132: NOP — JALR test passed

    // ── Section 9: Branch tests ──────────────────────────────────────────
    // BEQ (taken: 5==5)
    mem[ 34] = 32'h00500093;  // 136: x1 = 5
    mem[ 35] = 32'h00108463;  // 140: BEQ x1,x1,+8  → 148
    mem[ 36] = 32'h0800006f;  // 144: jal → fail  (unreachable)
    mem[ 37] = 32'h00000013;  // 148: NOP — BEQ passed

    // BNE (taken: 5!=2)
    mem[ 38] = 32'h00200113;  // 152: x2 = 2
    mem[ 39] = 32'h00209463;  // 156: BNE x1,x2,+8  → 164
    mem[ 40] = 32'h0700006f;  // 160: jal → fail  (unreachable)
    mem[ 41] = 32'h00000013;  // 164: NOP — BNE passed

    // BLT signed (taken: -1 < 0)
    mem[ 42] = 32'hfff00093;  // 168: x1 = -1
    mem[ 43] = 32'h0000c463;  // 172: BLT x1,x0,+8  → 180
    mem[ 44] = 32'h0600006f;  // 176: jal → fail  (unreachable)
    mem[ 45] = 32'h00000013;  // 180: NOP — BLT passed

    // BGE (taken: 5>=5)
    mem[ 46] = 32'h00500093;  // 184: x1 = 5
    mem[ 47] = 32'h0010d463;  // 188: BGE x1,x1,+8  → 196
    mem[ 48] = 32'h0500006f;  // 192: jal → fail  (unreachable)
    mem[ 49] = 32'h00000013;  // 196: NOP — BGE passed

    // BLTU (taken: 5u < 0xFFFFFFFFu)
    mem[ 50] = 32'h00500093;  // 200: x1 = 5
    mem[ 51] = 32'hfff00113;  // 204: x2 = 0xFFFFFFFF
    mem[ 52] = 32'h0020e463;  // 208: BLTU x1,x2,+8  → 216
    mem[ 53] = 32'h03c0006f;  // 212: jal → fail  (unreachable)
    mem[ 54] = 32'h00000013;  // 216: NOP — BLTU passed

    // BGEU (taken: 0xFFFFFFFFu >= 5u)
    mem[ 55] = 32'h00117463;  // 220: BGEU x2,x1,+8  → 228
    mem[ 56] = 32'h0300006f;  // 224: jal → fail  (unreachable)
    mem[ 57] = 32'h00000013;  // 228: NOP — BGEU passed

    // ── Section 10: Fibonacci (5 iterations) ─────────────────────────────
    mem[ 58] = 32'h00100093;  // 232: x1 = 1 (a)
    mem[ 59] = 32'h00100113;  // 236: x2 = 1 (b)
    mem[ 60] = 32'h00500213;  // 240: x4 = 5 (counter)
    // fib_loop:
    mem[ 61] = 32'h002081b3;  // 244: x3 = x1 + x2
    mem[ 62] = 32'h00010093;  // 248: x1 = x2
    mem[ 63] = 32'h00018113;  // 252: x2 = x3
    mem[ 64] = 32'hfff20213;  // 256: x4--
    mem[ 65] = 32'hfe0218e3;  // 260: BNE x4,x0,-16  → 244

    // ── Section 11: PASS / FAIL markers ──────────────────────────────────
    mem[ 66] = 32'h0aa00f93;  // 264: x31 = 0xAA (PASS)
    mem[ 67] = 32'h0000006f;  // 268: spin

    mem[ 68] = 32'h0ff00f93;  // 272: x31 = 0xFF (FAIL)
    mem[ 69] = 32'h0000006f;  // 276: spin
end

assign instr = mem[addr];

endmodule
