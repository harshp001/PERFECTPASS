#!/usr/bin/env bash
# PERFECTPASS installer for desktop Linux.
# Usage:  bash scripts/install-linux.sh
set -u

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VENV="$ROOT/.venv"

ok()   { printf '\033[1;32m[ OK ]\033[0m %s\n' "$*"; }
warn() { printf '\033[1;33m[WARN]\033[0m %s\n' "$*"; }
fail() { printf '\033[1;31m[FAIL]\033[0m %s\n' "$*" >&2; exit 1; }

command -v python3 >/dev/null 2>&1 || fail "python3 not found. Install it (e.g. 'sudo apt install python3 python3-venv python3-pip')."
python3 - <<'EOF' || fail "Python 3.9 or newer is required."
import sys
sys.exit(0 if sys.version_info >= (3, 9) else 1)
EOF
ok "Python found."

if [ ! -d "$VENV" ]; then
  python3 -m venv "$VENV" || fail "Could not create a virtual environment (on Debian/Ubuntu: sudo apt install python3-venv)."
fi
# shellcheck disable=SC1091
source "$VENV/bin/activate" || fail "Could not activate the virtual environment."

python -m pip install --upgrade pip >/dev/null 2>&1 || warn "Could not upgrade pip (continuing)."
python -m pip install -r "$ROOT/requirements.txt" || fail "Dependency installation failed (check your internet connection)."

python - <<'EOF' || fail "Import verification failed."
import rich, zxcvbn, pytest
print("rich, zxcvbn and pytest import correctly.")
EOF

chmod +x "$ROOT"/scripts/*.sh 2>/dev/null || true
ok "PERFECTPASS is installed. Start it with:  bash scripts/start.sh"
command -v xclip >/dev/null 2>&1 || command -v wl-copy >/dev/null 2>&1 \
  || warn "For clipboard copy install xclip (X11) or wl-clipboard (Wayland)."
