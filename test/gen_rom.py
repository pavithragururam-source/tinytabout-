#!/usr/bin/env python3
"""Two-pass assembler for the extended RV32I test program.

Generates Verilog mem[] initialisation lines for rv32_imem.v and a register
expected-value table used by the cocotb testbench.

Run:  python3 test/gen_rom.py
"""

# ── Encoders ────────────────────────────────────────────────────────────────

def _i12(v): return v & 0xFFF

def addi(rd, rs1, imm):
    return (_i12(imm) << 20) | (rs1 << 15) | (rd << 7) | 0x13

def add(rd, rs1, rs2):
    return (rs2 << 20) | (rs1 << 15) | (rd << 7) | 0x33

def sub(rd, rs1, rs2):
    return (0x20 << 25) | (rs2 << 20) | (rs1 << 15) | (rd << 7) | 0x33

def and_(rd, rs1, rs2):
    return (rs2 << 20) | (rs1 << 15) | (7 << 12) | (rd << 7) | 0x33

def or_(rd, rs1, rs2):
    return (rs2 << 20) | (rs1 << 15) | (6 << 12) | (rd << 7) | 0x33

def xor_(rd, rs1, rs2):
    return (rs2 << 20) | (rs1 << 15) | (4 << 12) | (rd << 7) | 0x33

def sll(rd, rs1, rs2):
    return (rs2 << 20) | (rs1 << 15) | (1 << 12) | (rd << 7) | 0x33

def srl(rd, rs1, rs2):
    return (rs2 << 20) | (rs1 << 15) | (5 << 12) | (rd << 7) | 0x33

def sra(rd, rs1, rs2):
    return (0x20 << 25) | (rs2 << 20) | (rs1 << 15) | (5 << 12) | (rd << 7) | 0x33

def slt(rd, rs1, rs2):
    return (rs2 << 20) | (rs1 << 15) | (2 << 12) | (rd << 7) | 0x33

def sltu(rd, rs1, rs2):
    return (rs2 << 20) | (rs1 << 15) | (3 << 12) | (rd << 7) | 0x33

def andi(rd, rs1, imm):
    return (_i12(imm) << 20) | (rs1 << 15) | (7 << 12) | (rd << 7) | 0x13

def ori(rd, rs1, imm):
    return (_i12(imm) << 20) | (rs1 << 15) | (6 << 12) | (rd << 7) | 0x13

def xori(rd, rs1, imm):
    return (_i12(imm) << 20) | (rs1 << 15) | (4 << 12) | (rd << 7) | 0x13

def slti(rd, rs1, imm):
    return (_i12(imm) << 20) | (rs1 << 15) | (2 << 12) | (rd << 7) | 0x13

def sltiu(rd, rs1, imm):
    return (_i12(imm) << 20) | (rs1 << 15) | (3 << 12) | (rd << 7) | 0x13

def slli(rd, rs1, shamt):
    return (shamt << 20) | (rs1 << 15) | (1 << 12) | (rd << 7) | 0x13

def srli(rd, rs1, shamt):
    return (shamt << 20) | (rs1 << 15) | (5 << 12) | (rd << 7) | 0x13

def srai(rd, rs1, shamt):
    return (0x20 << 25) | (shamt << 20) | (rs1 << 15) | (5 << 12) | (rd << 7) | 0x13

def lui(rd, imm20):
    return ((imm20 & 0xFFFFF) << 12) | (rd << 7) | 0x37

def auipc(rd, imm20):
    return ((imm20 & 0xFFFFF) << 12) | (rd << 7) | 0x17

def _br(f3, rs1, rs2, off):
    o = off & 0x1FFF
    return ((o >> 12 & 1) << 31) | ((o >> 5 & 0x3F) << 25) | (rs2 << 20) | \
           (rs1 << 15) | (f3 << 12) | ((o >> 1 & 0xF) << 8) | \
           ((o >> 11 & 1) << 7) | 0x63

def beq(rs1, rs2, off):  return _br(0, rs1, rs2, off)
def bne(rs1, rs2, off):  return _br(1, rs1, rs2, off)
def blt(rs1, rs2, off):  return _br(4, rs1, rs2, off)
def bge(rs1, rs2, off):  return _br(5, rs1, rs2, off)
def bltu(rs1, rs2, off): return _br(6, rs1, rs2, off)
def bgeu(rs1, rs2, off): return _br(7, rs1, rs2, off)

def jal(rd, off):
    o = off & 0x1FFFFF
    return ((o >> 20 & 1) << 31) | ((o >> 12 & 0xFF) << 12) | \
           ((o >> 11 & 1) << 20) | ((o >> 1 & 0x3FF) << 21) | (rd << 7) | 0x6F

def jalr(rd, rs1, imm):
    return (_i12(imm) << 20) | (rs1 << 15) | (rd << 7) | 0x67

def sw(rs2, imm, rs1):
    i = imm & 0xFFF
    return ((i >> 5) << 25) | (rs2 << 20) | (rs1 << 15) | (2 << 12) | \
           ((i & 0x1F) << 7) | 0x23

def lw(rd, imm, rs1):
    return (_i12(imm) << 20) | (rs1 << 15) | (2 << 12) | (rd << 7) | 0x03

def nop(): return addi(0, 0, 0)

# ── Two-pass assembler ───────────────────────────────────────────────────────

class Asm:
    def __init__(self):
        self._stmts = []   # (word_addr, fn_or_none, label_or_none)
        self._pc = 0
        self._labels = {}

    def label(self, name):
        self._labels[name] = self._pc
        return self

    def emit(self, instr_word, comment=""):
        self._stmts.append((self._pc, instr_word, comment))
        self._pc += 1
        return self

    def addr(self, label):
        """Return byte address of label (resolved after first pass)."""
        return self._labels[label] * 4

    def assemble(self):
        return self._stmts


# ── Program ──────────────────────────────────────────────────────────────────

a = Asm()

# ── Section 1: Setup ─────────────────────────────────────────────
a.label("start")
a.emit(addi(1, 0, 42),    "x1 = 42")
a.emit(addi(2, 0, 13),    "x2 = 13")

# ── Section 2: R-type arithmetic (results in x3-x12) ─────────────
a.emit(add(3, 1, 2),      "x3  = 55")
a.emit(sub(4, 1, 2),      "x4  = 29")
a.emit(and_(5, 1, 2),     "x5  = 8   (0x2A & 0x0D)")
a.emit(or_(6, 1, 2),      "x6  = 47  (0x2A | 0x0D)")
a.emit(xor_(7, 1, 2),     "x7  = 39  (0x2A ^ 0x0D)")
a.emit(sll(8, 1, 2),      "x8  = 344064  (42 << 13)")
a.emit(srl(9, 1, 2),      "x9  = 0   (42 >> 13)")
a.emit(sra(10, 1, 2),     "x10 = 0   (positive, same as srl)")
a.emit(slt(11, 2, 1),     "x11 = 1   (13 < 42 signed)")
a.emit(sltu(12, 2, 1),    "x12 = 1   (13 < 42 unsigned)")

# ── Section 3: I-type ALU ─────────────────────────────────────────
a.emit(andi(13, 1, 0xF),  "x13 = 10  (42 & 0xF)")
a.emit(ori(14, 1, 0x80),  "x14 = 170 (42 | 0x80)")
a.emit(xori(15, 1, 0xFF), "x15 = 213 (42 ^ 0xFF)")
a.emit(slti(16, 2, 20),   "x16 = 1   (13 < 20 signed)")
a.emit(sltiu(17, 2, 20),  "x17 = 1   (13 < 20 unsigned)")
a.emit(slli(18, 1, 2),    "x18 = 168 (42 << 2)")
a.emit(srli(19, 1, 1),    "x19 = 21  (42 >> 1)")
a.emit(srai(20, 1, 1),    "x20 = 21  (42 >>> 1, positive)")

# ── Section 4: LUI / AUIPC ───────────────────────────────────────
a.emit(lui(21, 1),        "x21 = 0x1000 (LUI 1)")
a.label("auipc_instr")
a.emit(auipc(22, 0),      "x22 = PC of this instr (byte addr)")

# ── Section 5: Store results to data memory ───────────────────────
a.emit(sw(3, 0, 0),       "mem[0] = 55")
a.emit(sw(4, 4, 0),       "mem[1] = 29")
a.emit(sw(5, 8, 0),       "mem[2] = 8")
a.emit(sw(21, 12, 0),     "mem[3] = 0x1000")

# ── Section 6: Load-word test ─────────────────────────────────────
a.emit(lw(23, 0, 0),      "x23 = mem[0] = 55")

# ── Section 7: JAL test ───────────────────────────────────────────
# jal x24, +8  →  jump to (addr+8), x24 = addr+4
a.label("jal_instr")
a.emit(jal(24, 8),        "x24=PC+4=112; jump to jal_land")
a.label("jal_fail")
a.emit(jal(0, 0),         "NEVER REACHED — placeholder, fixed up below")
a.label("jal_land")
a.emit(nop(),             "jal test passed")

# ── Section 8: JALR test ──────────────────────────────────────────
a.label("jalr_setup")
# byte address of jalr_land computed after first pass; placeholder here
a.emit(addi(25, 0, 0),    "x25 = byte addr of jalr_land (fixed below)")
a.label("jalr_instr")
a.emit(jalr(26, 25, 0),   "x26=PC+4=128; jump to x25 (jalr_land)")
a.label("jalr_fail")
a.emit(jal(0, 0),         "NEVER REACHED — placeholder")
a.label("jalr_land")
a.emit(nop(),             "jalr test passed")

# ── Section 9: Branch tests ───────────────────────────────────────
# BEQ (taken)
a.label("beq_test")
a.emit(addi(1, 0, 5),     "x1 = 5")
a.emit(beq(1, 1, 8),      "BEQ taken  → beq_ok")
a.label("beq_fail")
a.emit(jal(0, 0),         "NEVER REACHED — placeholder")
a.label("beq_ok")
a.emit(nop(),             "beq passed")

# BNE (taken, 5 != 2)
a.emit(addi(2, 0, 2),     "x2 = 2")
a.emit(bne(1, 2, 8),      "BNE taken  → bne_ok")
a.label("bne_fail")
a.emit(jal(0, 0),         "placeholder")
a.label("bne_ok")
a.emit(nop(),             "bne passed")

# BLT signed (taken, -1 < 0)
a.emit(addi(1, 0, -1),    "x1 = -1 (0xFFFFFFFF)")
a.emit(blt(1, 0, 8),      "BLT taken  → blt_ok  (-1 < 0 signed)")
a.label("blt_fail")
a.emit(jal(0, 0),         "placeholder")
a.label("blt_ok")
a.emit(nop(),             "blt passed")

# BGE (taken, 5 >= 5)
a.emit(addi(1, 0, 5),     "x1 = 5")
a.emit(bge(1, 1, 8),      "BGE taken  → bge_ok")
a.label("bge_fail")
a.emit(jal(0, 0),         "placeholder")
a.label("bge_ok")
a.emit(nop(),             "bge passed")

# BLTU (taken, 5u < 0xFFFFFFFFu)
a.emit(addi(1, 0, 5),     "x1 = 5")
a.emit(addi(2, 0, -1),    "x2 = 0xFFFFFFFF")
a.emit(bltu(1, 2, 8),     "BLTU taken → bltu_ok")
a.label("bltu_fail")
a.emit(jal(0, 0),         "placeholder")
a.label("bltu_ok")
a.emit(nop(),             "bltu passed")

# BGEU (taken, 0xFFFFFFFFu >= 5u)
a.emit(bgeu(2, 1, 8),     "BGEU taken → bgeu_ok")
a.label("bgeu_fail")
a.emit(jal(0, 0),         "placeholder")
a.label("bgeu_ok")
a.emit(nop(),             "bgeu passed")

# ── Section 10: Fibonacci (5 iterations) ─────────────────────────
a.emit(addi(1, 0, 1),     "x1 = 1 (fib a)")
a.emit(addi(2, 0, 1),     "x2 = 1 (fib b)")
a.emit(addi(4, 0, 5),     "x4 = 5 (counter)")
a.label("fib_loop")
a.emit(add(3, 1, 2),      "x3 = x1 + x2")
a.emit(addi(1, 2, 0),     "x1 = x2  (mv)")
a.emit(addi(2, 3, 0),     "x2 = x3  (mv)")
a.emit(addi(4, 4, -1),    "x4--")
a.emit(bne(4, 0, 0),      "BNE back to fib_loop (offset fixed below)")

# ── Section 11: PASS marker ───────────────────────────────────────
a.label("pass")
a.emit(addi(31, 0, 0xAA), "x31 = 0xAA (PASS)")
a.label("spin_pass")
a.emit(jal(0, 0),         "spin forever")

# ── FAIL target ───────────────────────────────────────────────────
a.label("fail")
a.emit(addi(31, 0, 0xFF), "x31 = 0xFF (FAIL)")
a.label("spin_fail")
a.emit(jal(0, 0),         "spin forever")

# ── Second pass: fix up forward/backward references ───────────────

stmts = a.assemble()
labels = a._labels

def word_addr(label): return labels[label]
def byte_addr(label): return labels[label] * 4

# Fix jal_fail: jump to fail
jf_wa = word_addr("jal_fail")
fail_off = (byte_addr("fail") - jf_wa * 4)
stmts[jf_wa] = (jf_wa, jal(0, fail_off), "jal → fail")

# Fix jalr_setup: load byte address of jalr_land
js_wa = word_addr("jalr_setup")
stmts[js_wa] = (js_wa, addi(25, 0, byte_addr("jalr_land")),
                f"x25 = {byte_addr('jalr_land')} (byte addr jalr_land)")

# Fix jalr_fail: jump to fail
jrf_wa = word_addr("jalr_fail")
stmts[jrf_wa] = (jrf_wa, jal(0, byte_addr("fail") - jrf_wa * 4), "jal → fail")

# Fix beq_fail..bgeu_fail: all jump to fail
for lbl in ("beq_fail", "bne_fail", "blt_fail", "bge_fail", "bltu_fail", "bgeu_fail"):
    wa = word_addr(lbl)
    stmts[wa] = (wa, jal(0, byte_addr("fail") - wa * 4), f"jal → fail ({lbl})")

# Fix fib_loop BNE
fl_wa = word_addr("fib_loop")
bne_wa = fl_wa + 4   # bne is 4 instructions after fib_loop label
bne_off = (fl_wa - bne_wa) * 4
stmts[bne_wa] = (bne_wa, bne(4, 0, bne_off), f"BNE x4,x0,{bne_off}")

# ── Verify expected register state ────────────────────────────────

# auipc_instr byte address
auipc_byte = byte_addr("auipc_instr")
jalr_land_byte = byte_addr("jalr_land")
jal_instr_byte = byte_addr("jal_instr")

EXPECTED = {
    1:  8,           # after fib: a
    2:  13,          # after fib: b
    3:  13,          # last fib temp
    4:  0,           # counter exhausted
    5:  8,           # AND(42,13)
    6:  47,          # OR(42,13)
    7:  39,          # XOR(42,13)
    8:  42 << 13,    # SLL
    9:  0,           # SRL (42 >> 13 = 0)
    10: 0,           # SRA
    11: 1,           # SLT(13 < 42)
    12: 1,           # SLTU
    13: 10,          # ANDI(42 & 0xF)
    14: 170,         # ORI(42 | 0x80)
    15: 213,         # XORI(42 ^ 0xFF)
    16: 1,           # SLTI(13 < 20)
    17: 1,           # SLTIU
    18: 168,         # SLLI(42 << 2)
    19: 21,          # SRLI(42 >> 1)
    20: 21,          # SRAI
    21: 0x1000,      # LUI 1
    22: auipc_byte,  # AUIPC
    23: 55,          # LW from mem[0]
    24: jal_instr_byte + 4,    # JAL wrote PC+4
    25: jalr_land_byte,        # setup for JALR
    26: (word_addr("jalr_instr")) * 4 + 4,  # JALR wrote PC+4
    31: 0xAA,        # PASS marker
}

# ── Output ─────────────────────────────────────────────────────────

if __name__ == "__main__":
    import sys
    print("// AUTO-GENERATED by test/gen_rom.py — do not edit by hand")
    print(f"// Program: {len(stmts)} instructions")
    print()
    for wa, enc, cmt in stmts:
        print(f"    mem[{wa:3d}] = 32'h{enc:08x};  // {wa*4:3d}: {cmt}")
    print()
    print("// ── Expected register values after program completes ──")
    for reg, val in sorted(EXPECTED.items()):
        if isinstance(val, int) and val >= 0:
            print(f"//   x{reg:<2d} = {val}  (0x{val:08x})")
        else:
            print(f"//   x{reg:<2d} = {val}")
    print()
    print(f"// AUIPC byte addr  = {auipc_byte}")
    print(f"// jalr_land byte   = {jalr_land_byte}")
    print(f"// jal PC+4         = {jal_instr_byte + 4}")
    print(f"// jalr PC+4        = {word_addr('jalr_instr') * 4 + 4}")
    print(f"// Total instrs     = {len(stmts)}")
    fib_loop_off = (fl_wa - bne_wa) * 4
    print(f"// fib_loop offset  = {fib_loop_off}  (from bne at word {bne_wa})")
