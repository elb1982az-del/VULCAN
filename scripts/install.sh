#!/bin/sh
# VULCAN one-command install. Links the `vulcan` launcher and makes sure the
# original EmbedXPL-Forge engine is available at /opt/EmbedXPL-Forge (or the
# VULCAN_ENGINE_ROOT you set).
#
#   ./scripts/install.sh          install only
#   ./scripts/install.sh --demo   install, then run the local demo
set -eu

SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
REPO_DIR=$(CDPATH= cd -- "$SCRIPT_DIR/.." && pwd)
ENGINE_DIR="${VULCAN_ENGINE_ROOT:-/opt/EmbedXPL-Forge}"
ENGINE_REPO="https://github.com/Zeeeepa/EmbedXPL-Forge.git"
RUN_DEMO=0

for arg in "$@"; do
  case "$arg" in
    --demo) RUN_DEMO=1 ;;
    --help|-h)
      echo "Usage: ./scripts/install.sh [--demo]"
      echo "  Installs the vulcan launcher and checks the EmbedXPL-Forge engine."
      echo "  --demo also runs the local loopback demo (admin:admin on 127.0.0.1)."
      echo "  Engine folder override: VULCAN_ENGINE_ROOT=/path ./scripts/install.sh"
      exit 0
      ;;
    *) echo "Error: unknown option: $arg" >&2; exit 2 ;;
  esac
done

# 1) original engine (installed separately, never redistributed here)
if [ ! -f "$ENGINE_DIR/exf.py" ] || [ ! -x "$ENGINE_DIR/.venv/bin/python" ]; then
  if [ -d "$ENGINE_DIR" ] && [ ! -f "$ENGINE_DIR/exf.py" ]; then
    echo "Error: $ENGINE_DIR exists but does not look like the EmbedXPL-Forge engine." >&2
    echo "Remove it or set VULCAN_ENGINE_ROOT to another folder." >&2
    exit 1
  fi
  command -v git >/dev/null 2>&1 || { echo "Error: git is required to fetch the engine." >&2; exit 1; }
  command -v python3 >/dev/null 2>&1 || { echo "Error: python3 is required." >&2; exit 1; }
  if [ ! -d "$ENGINE_DIR" ]; then
    echo "Cloning the original EmbedXPL-Forge engine into $ENGINE_DIR ..."
    mkdir -p "$(dirname "$ENGINE_DIR")" 2>/dev/null || true
    git clone --depth 1 "$ENGINE_REPO" "$ENGINE_DIR"
  fi
  if [ ! -x "$ENGINE_DIR/.venv/bin/python" ]; then
    echo "Creating the engine virtual environment ..."
    python3 -m venv "$ENGINE_DIR/.venv"
    "$ENGINE_DIR/.venv/bin/python" -m pip install --quiet --upgrade pip || true
    "$ENGINE_DIR/.venv/bin/python" -m pip install --quiet -r "$ENGINE_DIR/requirements.txt"
  fi
fi

# 2) vulcan launcher
LAUNCHER="$REPO_DIR/bin/vulcan"
chmod +x "$LAUNCHER" 2>/dev/null || true
TARGET_DIR="/usr/local/bin"
if [ ! -w "$TARGET_DIR" ] 2>/dev/null; then
  TARGET_DIR="$HOME/.local/bin"
  mkdir -p "$TARGET_DIR"
fi
TARGET="$TARGET_DIR/vulcan"
if [ -e "$TARGET" ] && [ ! -L "$TARGET" ]; then
  echo "Error: $TARGET already exists and is not a symlink." >&2
  exit 1
fi
ln -sfn "$LAUNCHER" "$TARGET"
echo "Installed launcher: $TARGET -> $LAUNCHER"
echo "Engine: $ENGINE_DIR"

# 3) optional demo
if [ "$RUN_DEMO" -eq 1 ]; then
  exec sh "$REPO_DIR/scripts/demo.sh"
fi
echo "Done. Run: vulcan --help"
