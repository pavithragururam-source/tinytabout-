# TinyRV32 Tiny Tapeout hardening + verification container.
#
# Usage:
#   docker build -t tt-riscv .
#
#   # Run simulation tests
#   docker run --rm -v "$PWD":/workspace tt-riscv test
#
#   # Run OpenLane hardening (produces GDS, reports)
#   docker run --rm -v "$PWD":/workspace tt-riscv harden
#
#   # Launch an interactive shell
#   docker run --rm -it -v "$PWD":/workspace tt-riscv shell

FROM efabless/openlane2:2.1.9

LABEL org.opencontainers.image.title="TinyRV32 Tiny Tapeout Builder"
LABEL org.opencontainers.image.description="Verification + OpenLane hardening for the TinyRV32 RISC-V core"

# ── System deps ──────────────────────────────────────────────────────────────
RUN apt-get update -qq && \
    apt-get install -y --no-install-recommends \
        iverilog \
        python3-pip \
        make \
        git \
    && rm -rf /var/lib/apt/lists/*

# ── Python deps ───────────────────────────────────────────────────────────────
RUN pip install --no-cache-dir \
        cocotb==2.0.1 \
        find_libpython

# ── Workspace ─────────────────────────────────────────────────────────────────
WORKDIR /workspace

# Copy project files into the image for standalone use.
# When running with -v "$PWD":/workspace the host tree takes precedence.
COPY . /workspace

# ── Entrypoint ────────────────────────────────────────────────────────────────
COPY docker/entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

ENTRYPOINT ["/entrypoint.sh"]
CMD ["help"]
