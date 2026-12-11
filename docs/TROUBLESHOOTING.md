# Troubleshooting

## Installation (Termux)

| Symptom | Fix |
|---------|-----|
| "This does not look like Termux" | You are on desktop Linux: use `scripts/install-linux.sh` |
| `pkg: command not found` | Not Termux, or a broken install - reinstall Termux from F-Droid |
| Mirror / connection errors | `termux-change-repo`, choose a mirror, then `pkg update` |
| `Unable to locate package` | `pkg update` then rerun the installer |
| pip download failures | Check internet; try again; `pip install --upgrade pip` inside `.venv` |
| "No space left on device" | Free storage (about 100 MB needed) |
| `Permission denied` running a script | Use `bash scripts/start.sh` (no execute bit needed) |
| ZIP not found | Run `termux-setup-storage`, allow access, then `cp ~/storage/downloads/PERFECTPASS.zip ~` |

## Starting

| Symptom | Fix |
|---------|-----|
| "Setup is incomplete: no virtual environment" | Run the install script |
| "Missing Python packages" | Rerun the install script. For reduced features: `PERFECTPASS_ALLOW_FALLBACK=1 bash scripts/start.sh` |
| Banner says zxcvbn is not installed | The simplified estimator is active - install the requirements for accurate results |
| Banner says rich is not installed | Plain-text interface is active - install the requirements |

## Using the app

| Symptom | Fix |
|---------|-----|
| Nothing appears when typing a password | Normal: input is hidden. Press Enter |
| "Hidden input is not available" | Run from a real terminal (not a pipe or some IDE consoles) |
| Breach check says offline/timeout | Check your connection and try again; the rest of the app works offline |
| Clipboard copy fails | `pkg install termux-api` and install the Termux:API app (Termux); `xclip`/`wl-clipboard` (Linux) |
| Wordlist error | Restore `data/wordlist/perfectpass-wordlist.txt` (at least 256 words) |
| Display too wide / garbled | Settings → *Plain ASCII borders*; reduce font size; turn off colour |
| Settings not saved | Check write permission to `~/.config/perfectpass`; or set `PERFECTPASS_CONFIG_DIR` |

## Running tests

`source .venv/bin/activate && python -m pytest`
