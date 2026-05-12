#!/usr/bin/env python3
"""Generate SVG diagrams for the README."""

import os, textwrap
os.makedirs(os.path.dirname(__file__) or ".", exist_ok=True)

# ── SVG builder ─────────────────────────────────────────────────────────────

class SVG:
    def __init__(self, w, h, bg="#ffffff"):
        self.w, self.h = w, h
        self._defs, self._body = [], []
        self._body.append(f'<rect width="{w}" height="{h}" fill="{bg}" rx="10"/>')

    def marker(self, mid, color):
        self._defs.append(
            f'<marker id="{mid}" markerWidth="8" markerHeight="6" '
            f'refX="8" refY="3" orient="auto">'
            f'<polygon points="0 0,8 3,0 6" fill="{color}"/></marker>')

    def rect(self, x, y, w, h, fill, stroke="#c8d4e3", rx=7, sw=1.2):
        self._body.append(
            f'<rect x="{x}" y="{y}" w="{w}" h="{h}" '
            f'width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" '
            f'stroke-width="{sw}" rx="{rx}"/>')

    def shadow_rect(self, x, y, w, h, fill, stroke="#c8d4e3", rx=7):
        # drop-shadow filter rect
        fid = f"s{x}{y}"
        self._defs.append(
            f'<filter id="{fid}" x="-10%" y="-10%" width="120%" height="130%">'
            f'<feDropShadow dx="0" dy="2" stdDeviation="3" '
            f'flood-color="#0f172a" flood-opacity="0.08"/></filter>')
        self._body.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="1.2" rx="{rx}" '
            f'filter="url(#{fid})"/>')

    def text(self, x, y, t, size=12, weight="600", fill="#0f172a",
             anchor="middle", italic=False):
        sty = "italic" if italic else "normal"
        self._body.append(
            f'<text x="{x}" y="{y}" font-family="system-ui,-apple-system,'
            f'Segoe UI,sans-serif" font-size="{size}" font-weight="{weight}" '
            f'font-style="{sty}" fill="{fill}" text-anchor="{anchor}" '
            f'dominant-baseline="central">{t}</text>')

    def line(self, x1, y1, x2, y2, stroke="#94a3b8", sw=1.5, dash=""):
        d = f'stroke-dasharray="{dash}"' if dash else ""
        self._body.append(
            f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
            f'stroke="{stroke}" stroke-width="{sw}" {d}/>')

    def arrow(self, x1, y1, x2, y2, stroke="#94a3b8", sw=1.5,
              mid="arr", dash=""):
        d = f'stroke-dasharray="{dash}"' if dash else ""
        self._body.append(
            f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
            f'stroke="{stroke}" stroke-width="{sw}" '
            f'marker-end="url(#{mid})" {d}/>')

    def path(self, d, fill="none", stroke="#94a3b8", sw=1.5,
             mid="", dash=""):
        mk = f'marker-end="url(#{mid})"' if mid else ""
        da = f'stroke-dasharray="{dash}"' if dash else ""
        self._body.append(
            f'<path d="{d}" fill="{fill}" stroke="{stroke}" '
            f'stroke-width="{sw}" {mk} {da}/>')

    def render(self):
        defs = f"<defs>{''.join(self._defs)}</defs>" if self._defs else ""
        body = "".join(self._body)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" '
                f'width="{self.w}" height="{self.h}" '
                f'viewBox="0 0 {self.w} {self.h}">'
                f'{defs}{body}</svg>')

    def save(self, path):
        with open(path, "w") as f:
            f.write(self.render())
        print(f"  wrote {path}")


# ── Colour palette (matches HTML viewer) ─────────────────────────────────────
C = dict(
    alu="#bfdbfe", alu_b="#1e40af",
    reg="#bbf7d0", reg_b="#166534",
    imem="#fde68a", imem_b="#92400e",
    dmem="#fecaca", dmem_b="#991b1b",
    ctrl="#ddd6fe", ctrl_b="#5b21b6",
    pc="#fed7aa",   pc_b="#9a3412",
    mux="#e2e8f0",  mux_b="#475569",
    bg="#f8fafc",   border="#e2e8f0",
    text="#0f172a", muted="#64748b",
    pass_="##10b981", arrow="#64748b",
)

# ═══════════════════════════════════════════════════════════════════════════
# Diagram 1 — Architecture (single-cycle datapath)
# ═══════════════════════════════════════════════════════════════════════════

def arch_svg():
    W, H = 800, 520
    s = SVG(W, H, "#ffffff")
    s.marker("arr",  C["arrow"])
    s.marker("arrb", C["alu_b"])
    s.marker("arrg", C["reg_b"])
    s.marker("arrp", C["ctrl_b"])

    # ── Title ────────────────────────────────────────────────────────────────
    s.text(W//2, 28, "TinyRV32 — Single-Cycle RV32I Datapath",
           size=15, weight="700")
    s.text(W//2, 50, "Fetch → Decode → Execute → Memory → Writeback",
           size=11, weight="400", fill=C["muted"])
    s.line(30, 64, W-30, 64, stroke=C["border"], sw=1)

    # ── Module positions (x, y, w, h) ────────────────────────────────────────
    # Row 1: PC  IMem  Decode
    PC   = (42,  120, 80, 52)
    IMEM = (180, 120, 120, 52)
    DEC  = (360, 120, 130, 52)

    # Row 2: ImmGen (under Decode), RegFile (left)
    IMM  = (368, 258, 114, 44)
    RF   = (42,  258, 120, 72)

    # Row 3: ALU  DMem  WbMux
    ALU  = (180, 380, 110, 52)
    DMEM = (345, 380, 110, 52)
    WBM  = (510, 310, 90,  44)

    def cx(b): return b[0] + b[2]//2
    def cy(b): return b[1] + b[3]//2
    def right(b): return b[0] + b[2]
    def left(b): return b[0]
    def top(b): return b[1]
    def bot(b): return b[1] + b[3]

    # ── Shadows + boxes ──────────────────────────────────────────────────────
    for (bx,by,bw,bh), fill, stroke, label, sub in [
        (PC,   C["pc"],   C["pc_b"],   "PC",          "32-bit reg"),
        (IMEM, C["imem"], C["imem_b"], "IMem",         "1 KB ROM · 70 instrs"),
        (DEC,  C["ctrl"], C["ctrl_b"], "Decode + Ctrl","funct3/7 · opcodes"),
        (RF,   C["reg"],  C["reg_b"],  "RegFile",      "32 × 32-bit, x0=0"),
        (IMM,  C["mux"],  C["mux_b"],  "Imm Gen",      "I/S/B/U/J formats"),
        (ALU,  C["alu"],  C["alu_b"],  "ALU",          "ADD…SLTU · 11 ops"),
        (DMEM, C["dmem"], C["dmem_b"], "DMem",         "256 B RAM · LW/SW"),
        (WBM,  C["mux"],  C["mux_b"],  "WB Mux",       "alu / mem / PC+4"),
    ]:
        s.shadow_rect(bx, by, bw, bh, fill, stroke)
        s.text(cx((bx,by,bw,bh)), cy((bx,by,bw,bh)) - 8, label,
               size=12, weight="700", fill=stroke)
        s.text(cx((bx,by,bw,bh)), cy((bx,by,bw,bh)) + 9, sub,
               size=9, weight="400", fill=C["muted"])

    # ── Arrows (data path) ───────────────────────────────────────────────────
    # PC → IMem
    s.arrow(right(PC), cy(PC), left(IMEM), cy(IMEM))
    # IMem → Decode
    s.arrow(right(IMEM), cy(IMEM), left(DEC), cy(DEC))

    # Decode → ImmGen (down)
    s.arrow(cx(DEC), bot(DEC), cx(IMM), top(IMM), stroke=C["ctrl_b"], mid="arrp")
    # Decode → RegFile (control: rs1,rs2,rd) — diagonal
    s.path(f"M {left(DEC)} {cy(DEC)} L {left(RF)+4} {cy(DEC)} "
           f"L {left(RF)+4} {cy(RF)}",
           stroke=C["ctrl_b"], sw=1.4, mid="arrp")

    # RegFile.rs1 → ALU.a
    s.path(f"M {cx(RF)} {bot(RF)} L {cx(RF)} {cy(ALU)} L {left(ALU)} {cy(ALU)}",
           stroke=C["reg_b"], sw=1.4, mid="arrg")
    # ImmGen → ALU.b
    s.path(f"M {cx(IMM)} {bot(IMM)} L {cx(IMM)} {cy(ALU)+10} "
           f"L {left(ALU)} {cy(ALU)+10}",
           stroke=C["arrow"], sw=1.4, mid="arr")

    # ALU → DMem
    s.arrow(right(ALU), cy(ALU), left(DMEM), cy(ALU), stroke=C["alu_b"], mid="arrb")

    # ALU → WbMux (alu_result)
    s.path(f"M {right(ALU)} {cy(ALU)-12} "
           f"L {left(WBM)-10} {cy(ALU)-12} "
           f"L {left(WBM)-10} {cy(WBM)} "
           f"L {left(WBM)} {cy(WBM)}",
           stroke=C["arrow"], sw=1.4, mid="arr")
    # DMem → WbMux
    s.path(f"M {right(DMEM)} {cy(DMEM)} "
           f"L {left(WBM)-10} {cy(DMEM)} "
           f"L {left(WBM)-10} {cy(WBM)+10} "
           f"L {left(WBM)} {cy(WBM)+10}",
           stroke=C["dmem_b"], sw=1.4, mid="arr")

    # WbMux → RegFile (writeback, long path up)
    fx = right(WBM) + 20
    s.path(f"M {right(WBM)} {cy(WBM)} L {fx} {cy(WBM)} "
           f"L {fx} {cy(RF)} L {right(RF)} {cy(RF)}",
           stroke=C["reg_b"], sw=1.4, mid="arrg")

    # pc_next → PC (feedback from ALU)
    s.path(f"M {cx(ALU)} {top(ALU)} L {cx(ALU)} 90 L {cx(PC)} 90 "
           f"L {cx(PC)} {top(PC)}",
           stroke=C["pc_b"], sw=1.4, mid="arrp", dash="5,3")
    s.text(cx(ALU) + 20, 82, "pc_next", size=9, fill=C["pc_b"], anchor="start")

    # ── Legend ────────────────────────────────────────────────────────────────
    ly = H - 32
    items = [
        (C["alu"],  "ALU"),
        (C["reg"],  "RegFile"),
        (C["imem"], "IMem"),
        (C["dmem"], "DMem"),
        (C["ctrl"], "Ctrl"),
        (C["mux"],  "Mux"),
    ]
    lx = 44
    for col, label in items:
        s.rect(lx, ly-8, 14, 14, fill=col, rx=3, stroke=C["border"])
        s.text(lx+18, ly, label, size=10, weight="400",
               fill=C["muted"], anchor="start")
        lx += 72

    s.line(30, H-50, W-30, H-50, stroke=C["border"], sw=1)
    return s


# ═══════════════════════════════════════════════════════════════════════════
# Diagram 2 — Test results
# ═══════════════════════════════════════════════════════════════════════════

TESTS = [
    ("test_reset",            "50 ns",   True,  "PC=0, halted=1 after reset"),
    ("test_pc_advances",      "150 ns",  True,  "PC increments with run=1"),
    ("test_freeze",           "170 ns",  True,  "run=0 freezes PC"),
    ("test_x0_zero",          "1300 ns", True,  "x0 hardwired to 0"),
    ("test_halted_flag",      "80 ns",   True,  "halted mirrors ~run"),
    ("test_pass_marker",      "1300 ns", True,  "in-ROM self-test x31=0xAA"),
    ("test_r_type",           "1580 ns", True,  "ADD SUB AND OR XOR SLL SRL SRA SLT SLTU"),
    ("test_i_type",           "1580 ns", True,  "ADDI ANDI ORI XORI SLTI SLTIU SLLI SRLI SRAI"),
    ("test_lui_auipc",        "1340 ns", True,  "LUI · AUIPC"),
    ("test_load_word",        "1300 ns", True,  "LW round-trip via SW → LW"),
    ("test_jal_jalr",         "1380 ns", True,  "JAL link reg · JALR link reg"),
    ("test_fibonacci",        "1420 ns", True,  "Fibonacci 5 iterations (BNE loop)"),
    ("test_debug_byte_lanes", "1300 ns", True,  "byte-lane mux on uo_out"),
]

def tests_svg():
    ROW = 32
    PAD = 20
    W   = 760
    H   = PAD*2 + 44 + len(TESTS)*ROW + 10
    s   = SVG(W, H)

    # Header bar
    s.shadow_rect(PAD, PAD, W - PAD*2, 36, "#0f172a", "#0f172a", rx=8)
    s.text(W//2, PAD+18, "TinyRV32 — Cocotb Simulation Results  ·  13 / 13 PASS",
           size=13, weight="700", fill="#ffffff")

    # Column headers
    hy = PAD + 56
    s.text(56,       hy, "Test",        size=10, weight="700",
           fill=C["muted"], anchor="start")
    s.text(W-PAD-80, hy, "Sim time",    size=10, weight="700",
           fill=C["muted"])
    s.line(PAD, hy+10, W-PAD, hy+10, stroke=C["border"])

    for i, (name, t, ok, desc) in enumerate(TESTS):
        y = PAD + 70 + i*ROW
        bg = "#f8fafc" if i % 2 == 0 else "#ffffff"
        s.rect(PAD, y, W-PAD*2, ROW-2, fill=bg, stroke="none", rx=4)

        # dot
        dot_col = "#10b981" if ok else "#ef4444"
        s._body.append(
            f'<circle cx="{PAD+14}" cy="{y+ROW//2-1}" r="5" fill="{dot_col}"/>')

        # name
        s.text(PAD+28, y+ROW//2-1, name,
               size=11, weight="600", fill="#0f172a", anchor="start")
        # description
        s.text(PAD+28, y+ROW//2+11, desc,
               size=9,  weight="400", fill=C["muted"], anchor="start")
        # time
        s.text(W-PAD-10, y+ROW//2-1, t,
               size=10, weight="500",
               fill=C["muted"] if ok else "#ef4444", anchor="end")

    s.line(PAD, H-PAD-4, W-PAD, H-PAD-4, stroke=C["border"])
    s.text(PAD, H-8, "Simulator: Icarus Verilog 12.0  ·  cocotb 2.0.1",
           size=9, weight="400", fill=C["muted"], anchor="start")
    return s


# ═══════════════════════════════════════════════════════════════════════════
# Diagram 3 — Pin mapping (TT chip outline)
# ═══════════════════════════════════════════════════════════════════════════

def pinmap_svg():
    W, H = 680, 400
    s = SVG(W, H)

    s.text(W//2, 24, "TinyRV32 — Tiny Tapeout Pin Mapping",
           size=14, weight="700")
    s.line(30, 40, W-30, 40, stroke=C["border"])

    # Chip outline
    CX, CY, CW, CH = 220, 70, 240, 290
    s.shadow_rect(CX, CY, CW, CH, "#1a1a2e", "#0f0f1a", rx=10)
    # die face
    s.rect(CX+20, CY+20, CW-40, CH-40, fill="#374151", stroke="#4b5563", rx=4)
    s.text(CX+CW//2, CY+CY//2+20, "TinyRV32", size=13, weight="800", fill="#f3f4f6")
    s.text(CX+CW//2, CY+CY//2+38, "RV32I · 10 MHz", size=9, weight="400", fill="#9ca3af")

    # ── Left pins: ui_in[7:0] ─────────────────────────────────────────────────
    left_pins = [
        ("ui[7]",   "run  ①=execute, 0=freeze",   "#fb923c"),
        ("ui[6]",   "dbg_byte[1]  ─┐",             "#94a3b8"),
        ("ui[5]",   "dbg_byte[0]  ─┘ byte lane",   "#94a3b8"),
        ("ui[4]",   "dbg_reg[4]   ─┐",             "#60a5fa"),
        ("ui[3]",   "dbg_reg[3]    │",             "#60a5fa"),
        ("ui[2]",   "dbg_reg[2]    │ reg select",  "#60a5fa"),
        ("ui[1]",   "dbg_reg[1]    │",             "#60a5fa"),
        ("ui[0]",   "dbg_reg[0]   ─┘",             "#60a5fa"),
    ]
    py_start = CY + 30
    py_step  = (CH - 60) / (len(left_pins) - 1)
    for i, (pin, desc, col) in enumerate(left_pins):
        py = py_start + i * py_step
        # connector line
        s.line(CX, py, CX-30, py, stroke=col, sw=1.5)
        s._body.append(f'<circle cx="{CX-30}" cy="{py}" r="4" fill="{col}"/>')
        # pin label (right-aligned near chip)
        s.text(CX-36, py, pin, size=9, weight="700", fill=col, anchor="end")
        # description
        s.text(CX-78, py, desc, size=8, weight="400",
               fill=C["muted"], anchor="end")

    # ── Right pins: uo_out + uio ──────────────────────────────────────────────
    right_pins = [
        ("uo[7:0]",  "debug reg byte output",        "#a78bfa"),
        ("uio[0]",   "halted  (=~run)",               "#f87171"),
        ("uio[7:1]", "pc[7:1] lower PC bits",         "#34d399"),
    ]
    rx_start = CX + CW
    rpy_list = [CY+50, CY+140, CY+230]
    for (pin, desc, col), py in zip(right_pins, rpy_list):
        s.line(rx_start, py, rx_start+30, py, stroke=col, sw=1.5)
        s._body.append(f'<circle cx="{rx_start+30}" cy="{py}" r="4" fill="{col}"/>')
        s.text(rx_start+36, py-1, pin, size=9, weight="700",
               fill=col, anchor="start")
        s.text(rx_start+36, py+12, desc, size=8, weight="400",
               fill=C["muted"], anchor="start")

    # ── Top: clk / rst_n ─────────────────────────────────────────────────────
    top_pins = [("clk", "#facc15", CX+CW//3), ("rst_n", "#f87171", CX+2*CW//3)]
    for label, col, px in top_pins:
        s.line(px, CY, px, CY-28, stroke=col, sw=1.5)
        s._body.append(f'<circle cx="{px}" cy="{CY-28}" r="4" fill="{col}"/>')
        s.text(px, CY-38, label, size=9, weight="700", fill=col)

    # ── Legend ────────────────────────────────────────────────────────────────
    s.line(30, H-46, W-30, H-46, stroke=C["border"])
    items = [
        ("#fb923c", "run control"),
        ("#60a5fa", "register select (ui[4:0])"),
        ("#94a3b8", "byte lane (ui[6:5])"),
        ("#a78bfa", "debug output (uo)"),
        ("#34d399", "PC observe (uio)"),
    ]
    lx = 40
    for col, label in items:
        s._body.append(f'<circle cx="{lx+5}" cy="{H-18}" r="5" fill="{col}"/>')
        s.text(lx+14, H-18, label, size=9, weight="400",
               fill=C["muted"], anchor="start")
        lx += len(label)*6 + 24
    return s


# ═══════════════════════════════════════════════════════════════════════════
# Diagram 4 — ISA coverage matrix
# ═══════════════════════════════════════════════════════════════════════════

def isa_svg():
    groups = [
        ("R-type",  ["ADD","SUB","AND","OR","XOR","SLL","SRL","SRA","SLT","SLTU"],
         C["alu"], C["alu_b"]),
        ("I-arith", ["ADDI","ANDI","ORI","XORI","SLTI","SLTIU","SLLI","SRLI","SRAI"],
         C["reg"], C["reg_b"]),
        ("U-type",  ["LUI","AUIPC"],
         C["ctrl"], C["ctrl_b"]),
        ("J-type",  ["JAL","JALR"],
         C["pc"], C["pc_b"]),
        ("Mem",     ["LW","SW"],
         C["dmem"], C["dmem_b"]),
        ("Branch",  ["BEQ","BNE","BLT","BGE","BLTU","BGEU"],
         C["imem"], C["imem_b"]),
    ]
    W, H = 760, 280
    s = SVG(W, H)

    s.text(W//2, 24, "TinyRV32 — RV32I Instruction Coverage",
           size=14, weight="700")
    s.line(30, 40, W-30, 40, sw=1, stroke=C["border"])

    TAG_W, TAG_H = 62, 26
    GROUP_GAP = 16
    TAG_GAP   = 6
    x, y = 30, 60

    for gname, instrs, fill, stroke in groups:
        row_w = len(instrs) * (TAG_W + TAG_GAP) - TAG_GAP + 14
        if x + row_w > W - 20:
            x = 30; y += TAG_H + GROUP_GAP + 22

        # group label
        s.text(x + 4, y - 10, gname, size=9, weight="700",
               fill=stroke, anchor="start")

        for instr in instrs:
            s.shadow_rect(x, y, TAG_W, TAG_H, fill, stroke, rx=6)
            s.text(x + TAG_W//2, y + TAG_H//2, instr,
                   size=10, weight="700", fill=stroke)
            x += TAG_W + TAG_GAP

        x += GROUP_GAP

    s.line(30, H-46, W-30, H-46, stroke=C["border"])
    covered = sum(len(g[1]) for g in groups)
    s.text(W//2, H-20,
           f"✓ {covered} instructions covered   ·   LB LH LBU LHU SB SH FENCE — not implemented",
           size=10, weight="400", fill=C["muted"])
    return s


# ── Generate all ─────────────────────────────────────────────────────────────

if __name__ == "__main__":
    base = os.path.dirname(__file__)
    arch_svg().save(os.path.join(base, "arch.svg"))
    tests_svg().save(os.path.join(base, "tests.svg"))
    pinmap_svg().save(os.path.join(base, "pinmap.svg"))
    isa_svg().save(os.path.join(base, "isa.svg"))
    print("Done.")
