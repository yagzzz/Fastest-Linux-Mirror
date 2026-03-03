#!/usr/bin/env bash
# =============================================================================
# MirrorBench – PyInstaller build script
# =============================================================================
# Creates a standalone single-file executable for the current platform.
#
# Usage:
#   ./build/build.sh            # full build
#   ./build/build.sh --clean    # clean then build
#   ./build/build.sh --venv     # create venv, install deps, then build
#
# Output: dist/mirrorbench_gui  (Linux/macOS)
#         dist/mirrorbench_gui.exe (Windows)
# =============================================================================

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(dirname "$SCRIPT_DIR")"
SPEC_FILE="$SCRIPT_DIR/mirrorbench.spec"
VENV_DIR="$ROOT_DIR/.venv"

RED='\033[0;31m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'
CYAN='\033[0;36m'; BOLD='\033[1m'; RESET='\033[0m'

echo -e "${BOLD}${CYAN}MirrorBench Build Script${RESET}"
echo -e "Root: $ROOT_DIR"
echo ""

USE_VENV=false
DO_CLEAN=false
VENV_DIR="$ROOT_DIR/.venv"

for arg in "$@"; do
    case "$arg" in
        --clean) DO_CLEAN=true ;;
        --venv)  USE_VENV=true ;;
        --help|-h)
            echo "Usage: ./build/build.sh [--clean] [--venv]"
            echo "  --clean  Remove build/ and dist/ before building"
            echo "  --venv   Create .venv and install dependencies first"
            exit 0
            ;;
    esac
done

# ── Optional: create venv ─────────────────────────────────────────────────────
if $USE_VENV; then
    echo -e "${YELLOW}Creating virtual environment…${RESET}"
    python3 -m venv "$VENV_DIR"
    source "$VENV_DIR/bin/activate"
    pip install --upgrade pip wheel
    pip install pyinstaller PyQt6
    echo -e "${GREEN}Virtual environment ready.${RESET}"
fi

# ── Check pyinstaller ────────────────────────────────────────────────────────
if ! command -v pyinstaller &>/dev/null; then
    echo -e "${RED}pyinstaller not found.${RESET}"
    echo "Install it with:  pip install pyinstaller"
    echo "Or run:           ./build/build.sh --venv"
    exit 1
fi

# ── Clean ─────────────────────────────────────────────────────────────────────
if $DO_CLEAN; then
    echo -e "${YELLOW}Cleaning previous build artefacts…${RESET}"
    rm -rf "$ROOT_DIR/dist" "$ROOT_DIR/build/__pycache__" "$ROOT_DIR/build/mirrorbench_gui"
fi

# ── Build ─────────────────────────────────────────────────────────────────────
echo -e "${YELLOW}Running PyInstaller…${RESET}"
cd "$ROOT_DIR"
pyinstaller \
    --noconfirm \
    --clean \
    "$SPEC_FILE"

# ── Result ────────────────────────────────────────────────────────────────────
DIST_FILE="$ROOT_DIR/dist/mirrorbench_gui"
if [[ -f "$DIST_FILE" ]]; then
    chmod +x "$DIST_FILE"
    SIZE=$(du -sh "$DIST_FILE" | cut -f1)
    echo ""
    echo -e "${GREEN}${BOLD}Build successful!${RESET}"
    echo -e "  Output: ${CYAN}$DIST_FILE${RESET}  (${SIZE})"
    echo -e "  Run:    ${CYAN}$DIST_FILE${RESET}"
elif [[ -d "$ROOT_DIR/dist/mirrorbench_gui" ]]; then
    echo ""
    echo -e "${GREEN}${BOLD}Build successful (folder mode)!${RESET}"
    echo -e "  Output: ${CYAN}$ROOT_DIR/dist/mirrorbench_gui/${RESET}"
    echo -e "  Run:    ${CYAN}$ROOT_DIR/dist/mirrorbench_gui/mirrorbench_gui${RESET}"
else
    echo -e "${RED}Build may have failed – check output above.${RESET}"
    exit 1
fi
