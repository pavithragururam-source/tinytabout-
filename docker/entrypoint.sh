#!/usr/bin/env bash
set -euo pipefail

WORKSPACE="${WORKSPACE:-/workspace}"
CMD="${1:-help}"

cd "$WORKSPACE"

case "$CMD" in

  # ── Run cocotb simulation tests ──────────────────────────────────────────
  test)
    echo "==> Running simulation tests …"
    make -C test SIM=icarus WAVES=0
    ;;

  # ── OpenLane 2 hardening ─────────────────────────────────────────────────
  harden)
    echo "==> Starting OpenLane 2 hardening …"

    # Tiny Tapeout projects require tt-support-tools to generate the
    # user_project_wrapper config before running OpenLane.
    if command -v tt &>/dev/null; then
      echo "  Creating user config via tt-support-tools …"
      tt --create-user-config
    fi

    # Run OpenLane on the top-level wrapper config.
    CONFIG="openlane/tt_um_riscv_top/config.json"
    if [[ ! -f "$CONFIG" ]]; then
      echo "ERROR: $CONFIG not found."
      echo "       Run 'tt --create-user-config' or supply your own OpenLane config."
      exit 1
    fi

    openlane "$CONFIG"

    echo ""
    echo "==> Hardening complete. Outputs in runs/:"
    ls -1 runs/ 2>/dev/null || true
    ;;

  # ── Interactive shell ─────────────────────────────────────────────────────
  shell)
    exec /bin/bash
    ;;

  # ── Help ─────────────────────────────────────────────────────────────────
  help|*)
    cat <<'HELP'
TinyRV32 Tiny Tapeout container

Commands:
  test    Run cocotb/icarus simulation tests (src/ + test/)
  harden  Run OpenLane 2 hardening flow (requires openlane/ config)
  shell   Start an interactive bash shell

Mounted volumes expected at /workspace:
  src/           — Verilog RTL
  test/          — cocotb testbench
  openlane/      — OpenLane config (for 'harden')
  results/       — outputs written here

Examples:
  docker run --rm -v "$PWD":/workspace tt-riscv test
  docker run --rm -v "$PWD":/workspace tt-riscv harden
  docker run --rm -it -v "$PWD":/workspace tt-riscv shell
HELP
    ;;
esac
