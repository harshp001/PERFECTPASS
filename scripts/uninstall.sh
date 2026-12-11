#!/usr/bin/env bash
# Remove PERFECTPASS's virtual environment and saved preferences.
# The project folder itself is NOT deleted - remove it manually if you want to.
set -u

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CONF="${PERFECTPASS_CONFIG_DIR:-$HOME/.config/perfectpass}"

echo "This will remove:"
echo "  - $ROOT/.venv   (Python packages installed for PERFECTPASS)"
echo "  - $CONF         (saved preferences; contains no passwords)"
printf 'Continue? [y/N] '
read -r ans || ans=""
case "$ans" in
  [Yy]*) ;;
  *) echo "Cancelled."; exit 0 ;;
esac

rm -rf "$ROOT/.venv" "$CONF"
find "$ROOT" -type d \( -name __pycache__ -o -name .pytest_cache \) -prune -exec rm -rf {} + 2>/dev/null
echo "Done. To remove PERFECTPASS completely, delete the folder: $ROOT"
