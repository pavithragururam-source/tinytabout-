SIM      ?= icarus
TOPLEVEL  = tt_um_riscv_top

# Ensure the system cocotb site-packages are on the embedded Python path.
# Required when cocotb libs are installed under /usr/local/python and the
# default python3 points elsewhere.
export PYTHONPATH := /usr/local/python/3.12.1/lib/python3.12/site-packages:$(PYTHONPATH)
MODULE    = test
WAVES    ?= 1

# Source files (relative to repo root)
VERILOG_SOURCES  = $(PWD)/../src/rv32_alu.v
VERILOG_SOURCES += $(PWD)/../src/rv32_regfile.v
VERILOG_SOURCES += $(PWD)/../src/rv32_imem.v
VERILOG_SOURCES += $(PWD)/../src/rv32_dmem.v
VERILOG_SOURCES += $(PWD)/../src/rv32_decode.v
VERILOG_SOURCES += $(PWD)/../src/rv32_core.v
VERILOG_SOURCES += $(PWD)/../src/tt_um_riscv_top.v

ifeq ($(SIM), icarus)
  COMPILE_ARGS += -DFUNCTIONAL -DSIM -g2012
  ifeq ($(WAVES), 1)
    COMPILE_ARGS += -s tb_wave_dump
    EXTRA_VERILOG_SOURCES += wave_dump.v
  endif
endif

ifeq ($(SIM), verilator)
  EXTRA_ARGS += --trace --trace-structs
endif

# Use installed cocotb makefiles if available, otherwise try pip location
COCOTB_MAKEFILE := $(shell cocotb-config --makefiles 2>/dev/null)/Makefile.sim
ifeq ($(wildcard $(COCOTB_MAKEFILE)),)
  $(error cocotb not found. Install with: pip install cocotb)
endif

include $(COCOTB_MAKEFILE)
