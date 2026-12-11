#!/usr/bin/env bash
# Start PERFECTPASS.   Usage:  bash scripts/start.sh
set -u

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VENV="$ROOT/.venv"

err() { printf '\033[1;31m[PERFECTPASS]\033[0m %s\n' "$*" >&2; }

[ -f "$ROOT/main.py" ] || { err "main.py not found in $ROOT. Is the project folder intact?"; exit 1; }

if [ ! -f "$VENV/bin/activate" ]; then
  err "Setup is incomplete: no virtual environment found."
  if [ -n "${TERMUX_VERSION:-}" ] || [[ "${PREFIX:-}" == *com.termux* ]]; then
    err "Run:  bash scripts/install-termux.sh"
  else
    err "Run:  bash scripts/install-linux.sh"
  fi
  exit 1
fi

# shellcheck disable=SC1091
source "$VENV/bin/activate" || { err "Could not activate the virtual environment."; exit 1; }

if ! python - <<'EOF'
import importlib, sys
missing = []
for name in ("rich", "zxcvbn"):
    try:
        importlib.import_module(name)
    except Exception:
        missing.append(name)
if missing:
    print("Missing Python packages: " + ", ".join(missing), file=sys.stderr)
    sys.exit(1)
EOF
then
  err "Required packages are missing. Re-run the install script (it reinstalls requirements)."
  if [ "${PERFECTPASS_ALLOW_FALLBACK:-0}" != "1" ]; then
    err "(To start anyway with reduced features: PERFECTPASS_ALLOW_FALLBACK=1 bash scripts/start.sh)"
    exit 1
  fi
fi

cd "$ROOT" || exit 1
exec python main.py "$@"
