#!/usr/bin/env bash
# PERFECTPASS installer for Android Termux (non-rooted).
# Usage:  bash scripts/install-termux.sh
set -u

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VENV="$ROOT/.venv"

say()  { printf '\033[1;36m[PERFECTPASS]\033[0m %s\n' "$*"; }
ok()   { printf '\033[1;32m[ OK ]\033[0m %s\n' "$*"; }
warn() { printf '\033[1;33m[WARN]\033[0m %s\n' "$*"; }
fail() { printf '\033[1;31m[FAIL]\033[0m %s\n' "$*" >&2; troubleshoot; exit 1; }

troubleshoot() {
  cat >&2 <<'EOF'

Troubleshooting
  * "pkg: command not found"      -> you are not in Termux; use scripts/install-linux.sh instead.
  * Network / mirror errors       -> run:  termux-change-repo   (pick a nearby mirror), then retry.
  * "Unable to locate package"    -> run:  pkg update  and retry.
  * pip cannot download packages  -> check your internet connection, then rerun this script.
  * Not enough storage            -> free some space (about 100 MB is plenty) and rerun.
  * Still stuck?                  -> see docs/TROUBLESHOOTING.md
EOF
}

# 1. Are we in Termux?
if [ -z "${TERMUX_VERSION:-}" ] && [[ "${PREFIX:-}" != *com.termux* ]]; then
  fail "This does not look like Termux. For desktop Linux use: bash scripts/install-linux.sh"
fi
ok "Termux detected."

# 2. System packages
say "Installing system packages (python)..."
if ! command -v pkg >/dev/null 2>&1; then fail "'pkg' not found."; fi
pkg install -y python || fail "Could not install Python with pkg."
ok "System packages installed."

# Optional: clipboard support
if ! command -v termux-clipboard-set >/dev/null 2>&1; then
  warn "Clipboard copy needs the optional 'termux-api' package and the Termux:API app."
  printf 'Install termux-api package now? [y/N] '
  read -r ans || ans=""
  if [[ "$ans" =~ ^[Yy]$ ]]; then
    pkg install -y termux-api && ok "termux-api installed (also install the Termux:API app from F-Droid)." \
      || warn "Could not install termux-api; clipboard copy will be unavailable."
  fi
fi

# 3. Python available?
command -v python >/dev/null 2>&1 || fail "Python was not found after installation."
PYV="$(python -c 'import sys; print("%d.%d" % sys.version_info[:2])')"
python - <<'EOF' || fail "Python 3.9 or newer is required."
import sys
sys.exit(0 if sys.version_info >= (3, 9) else 1)
EOF
ok "Python $PYV found."

# 4. Virtual environment
if [ ! -d "$VENV" ]; then
  say "Creating virtual environment..."
  python -m venv "$VENV" || fail "Could not create the virtual environment."
fi
# shellcheck disable=SC1091
source "$VENV/bin/activate" || fail "Could not activate the virtual environment."
ok "Virtual environment ready."

# 5. Python dependencies
say "Installing Python dependencies (rich, zxcvbn, pytest)..."
python -m pip install --upgrade pip >/dev/null 2>&1 || warn "Could not upgrade pip (continuing)."
python -m pip install -r "$ROOT/requirements.txt" || fail "Dependency installation failed."
ok "Dependencies installed."

# 6. Verify imports
python - <<'EOF' || fail "Import verification failed."
import rich, zxcvbn, pytest
print("rich, zxcvbn and pytest import correctly.")
EOF

chmod +x "$ROOT"/scripts/*.sh 2>/dev/null || true

# 7. Done
echo
ok "PERFECTPASS is installed."
echo "Start it with:   bash scripts/start.sh"
echo "Run the tests:   source .venv/bin/activate && python -m pytest"
