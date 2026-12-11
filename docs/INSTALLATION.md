# Installation

## Short workflow (Termux)

```bash
pkg install -y unzip
unzip PERFECTPASS.zip
cd PERFECTPASS
bash scripts/install-termux.sh
bash scripts/start.sh
```

Moving the ZIP into Termux: run `termux-setup-storage` once, then
`cp ~/storage/downloads/PERFECTPASS.zip ~`.

Install Termux from **F-Droid** (https://f-droid.org/packages/com.termux/). No root, proot, Docker or laptop is needed.

## What `install-termux.sh` does

1. Verifies it is running inside Termux.
2. Installs Python with `pkg`.
3. Optionally installs `termux-api` (clipboard copy; also needs the Termux:API app).
4. Checks Python >= 3.9.
5. Creates `.venv`.
6. Installs `requirements.txt` (rich, zxcvbn, pytest).
7. Verifies the imports and reports success, or prints troubleshooting steps.

## Linux

```bash
bash scripts/install-linux.sh
bash scripts/start.sh
```

## Update / uninstall

- Update: replace the project files, then rerun the install script.
- Uninstall: `bash scripts/uninstall.sh` (removes `.venv` and saved preferences), then delete the folder.

## Requirements

Python 3.9+, about 100 MB of storage, internet only for installation and the optional breach check.
