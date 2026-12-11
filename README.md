# PERFECTPASS

**Advanced Password Intelligence Toolkit** - version 1.0.0

A terminal-based password security toolkit for **Android Termux (non-rooted)** and Linux. It analyses
password strength, estimates guessing resistance, spots weak patterns, generates secure passwords and
passphrases, and (optionally) checks a password against known breaches without ever sending the password.

> Core analysis and generation work **fully offline**. The network is only used for installing
> dependencies and for the optional breach check.

---

## Contents

1. [Purpose](#purpose)
2. [Features](#features)
3. [Technology stack](#technology-stack)
4. [Screenshots](#screenshots)
5. [Architecture and folder structure](#architecture-and-folder-structure)
6. [Installation on Termux](#installation-on-android-termux)
7. [Installation on Linux](#installation-on-linux)
8. [Starting the app](#starting-the-app)
9. [Using each menu option](#using-each-menu-option)
10. [Example output](#example-output)
11. [Strength levels](#strength-levels)
12. [Brute-force estimation](#brute-force-estimation)
13. [Entropy](#entropy)
14. [Breach checking and k-anonymity](#breach-checking-and-k-anonymity)
15. [Privacy policy](#privacy-policy)
16. [Security limitations](#security-limitations)
17. [Troubleshooting](#troubleshooting)
18. [Testing](#testing)
19. [Contributing](#contributing)
20. [License](#license)

## Purpose

Help ordinary users pick better passwords and help security learners understand *why* a password is
strong or weak - using plain language, honest estimates and no hidden data collection.

## Features

All 13 menu options are implemented:

| # | Option | What it does |
|---|--------|--------------|
| 1 | Password Strength Analyzer | Score 0-4, estimated guesses, crack-time scenarios, character makeup, weaknesses, positives, suggestions |
| 2 | Advanced Password Security Audit | Everything in 1 plus brute-force estimate, entropy comparison and an optional breach check |
| 3 | Brute-Force Resistance Estimator | Time estimates at 1k / 1M / 1B / 100B guesses per second plus your own custom rate; explains attack types |
| 4 | Password Weakness Detector | Short length, repeats, number/alphabet sequences, keyboard walks, common passwords/words, look-alike substitutions, dates, repeated blocks |
| 5 | Password Improvement Suggestions | Beginner-friendly advice driven by what was actually detected |
| 6 | Secure Password Generator | Length 8-128, character-type toggles, exclude look-alikes, up to 20 at once, copy, analyse |
| 7 | Secure Passphrase Generator | 3-12 random words, separator, capitalisation, optional number, entropy shown |
| 8 | Password Breach Checker | Optional HIBP Pwned Passwords check (k-anonymity), with consent, timeout, retries, offline handling |
| 9 | Compare Two Passwords | Relative strength, guesses, length, weaknesses, recommendations |
| 10 | Password Entropy Analyzer | Theoretical entropy versus pattern-aware estimate |
| 11 | Security Knowledge Center | 10 short explainers in simple language |
| 12 | Application Settings | Breach-check toggles, generator defaults, colour / ASCII borders; reset to defaults |
| 13 | About PERFECTPASS | Version, privacy and limitations |

## Technology stack

- Python 3.9+
- [Rich](https://github.com/Textualize/rich) - terminal interface
- [zxcvbn](https://pypi.org/project/zxcvbn/) - pattern-aware strength estimation (primary engine)
- `secrets` - cryptographically secure random generation
- `hashlib` - SHA-1 for the privacy-preserving breach query
- `getpass` - hidden password input
- `urllib` - optional breach check (no `requests` dependency)
- `pytest` - tests

**Graceful degradation:** if `zxcvbn` or `rich` is missing, PERFECTPASS still starts. It then uses a
simplified built-in estimator (clearly labelled in the output, deliberately conservative, and *less
accurate*) and a plain-text interface. `scripts/start.sh` refuses to start without the packages unless you
set `PERFECTPASS_ALLOW_FALLBACK=1`.

## Screenshots

> **Placeholders** - no screenshots are included in this release.

- `docs/screenshots/main-menu.png` *(placeholder)*
- `docs/screenshots/analyzer.png` *(placeholder)*
- `docs/screenshots/generator.png` *(placeholder)*

## Architecture and folder structure

```
PERFECTPASS/
├── main.py                  # entry point, menu loop and feature handlers
├── config.py                # constants, defaults, load/save of non-sensitive settings
├── requirements.txt
├── README.md  LICENSE  CHANGELOG.md  BUILD_REPORT.md  .gitignore
├── modules/                 # pure logic (no printing)
│   ├── analyzer.py          # strength analysis (zxcvbn + built-in fallback)
│   ├── crack_estimator.py   # guesses -> time under attacker scenarios
│   ├── weakness_detector.py # rule-based weakness findings
│   ├── recommendations.py   # suggestions from findings
│   ├── password_generator.py
│   ├── passphrase_generator.py
│   ├── breach_checker.py    # HIBP k-anonymity client
│   ├── password_comparator.py
│   ├── entropy_analyzer.py
│   ├── patterns.py          # shared pattern helpers
│   └── knowledge.py         # Knowledge Center text
├── ui/                      # presentation (Rich or plain-text fallback)
│   ├── banner.py  menu.py  prompts.py  report.py  tables.py  styles.py  _fallback.py
├── utils/
│   ├── security.py          # hidden password input, safe error text
│   ├── clipboard.py         # best-effort clipboard (termux-api, xclip, wl-copy, ...)
│   ├── validation.py  formatting.py
├── data/
│   ├── common_passwords.txt # blocklist of well-known weak passwords (for detection only)
│   └── wordlist/            # passphrase wordlist + WORDLIST_LICENSE.md
├── scripts/                 # install-termux.sh, install-linux.sh, start.sh, uninstall.sh
├── tests/                   # pytest suite
└── docs/                    # INSTALLATION, FEATURES, SECURITY, PRIVACY, TROUBLESHOOTING, ARCHITECTURE
```

Logic lives in `modules/` and never prints; `ui/` renders results; `main.py` connects them. See
[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Installation on Android Termux

Use Termux from **F-Droid** (the Play Store build is outdated). No root, proot, Docker or laptop needed.

```bash
# 1. Put the PERFECTPASS folder in Termux's home, e.g. after copying PERFECTPASS.zip there:
pkg install -y unzip
unzip PERFECTPASS.zip
cd PERFECTPASS

# 2. Install (installs Python, creates .venv, installs rich / zxcvbn / pytest, verifies imports)
bash scripts/install-termux.sh

# 3. Run
bash scripts/start.sh
```

If the ZIP is in your phone's Downloads folder, first run `termux-setup-storage`, then
`cp ~/storage/downloads/PERFECTPASS.zip ~`.

Optional clipboard support: `pkg install termux-api` **and** install the *Termux:API* app.

## Installation on Linux

```bash
unzip PERFECTPASS.zip && cd PERFECTPASS
bash scripts/install-linux.sh
bash scripts/start.sh
```

Needs `python3` (3.9+) and the `venv` module (Debian/Ubuntu: `sudo apt install python3 python3-venv`).

## Starting the app

```bash
bash scripts/start.sh
```

`start.sh` finds the project folder, activates `.venv`, checks the dependencies and launches `main.py`.
Other flags: `python main.py --version`, `python main.py --help`.

## Using each menu option

Type the number and press Enter. Password prompts are **hidden** (nothing appears as you type).

1. **Strength Analyzer** - enter a password; read the score, guesses, times, weaknesses and suggestions.
2. **Security Audit** - full report; at the end you may opt in to the online breach check.
3. **Brute-Force Estimator** - optionally type your own speed (e.g. `5e9`); read the attack-type explanations.
4. **Weakness Detector** - quick list of detected problems.
5. **Improvement Suggestions** - actionable advice for the password you enter.
6. **Password Generator** - answer the prompts (length, character types, ambiguous characters, count).
   Afterwards: `c` copy one, `a` analyse one, `x` clear clipboard, Enter to finish.
7. **Passphrase Generator** - choose word count, separator, capitalisation, number option and count.
8. **Breach Checker** - read the privacy explanation, confirm, enter the password.
9. **Compare** - enter password A then B.
10. **Entropy Analyzer** - shows theoretical entropy next to the pattern-aware estimate.
11. **Knowledge Center** - pick a topic number.
12. **Settings** - type a number to toggle/change it; `0` to go back.
13. **About**.

`Ctrl+C` inside a feature returns you to the menu; at the menu it exits cleanly.

## Example output

*Illustrative only - dummy password `Summer2024!`; the exact numbers depend on which engine is active
(zxcvbn will differ from the built-in fallback).*

```
+---------------------------------- Strength ----------------------------------+
| ######----  2/4  Fair                                                        |
+------------------------------------------------------------------------------+
Estimated guesses: 1.7 x 10^7
Attacker scenario                            Time
Online, rate-limited (100 per hour)          19 year(s)
Online, no limit (10 per second)             20 day(s)
Offline, slow hash (10,000 per second)       28 minute(s)
Offline, fast hash (10 billion per second)   less than a second
Detected weaknesses
  WARNING  Contains a very common word or name.
  WARNING  Looks like it contains a year or date, which are easy to guess.
Suggestions
  1. Avoid common words and names, even with small changes.
  2. Avoid birthdays, years and other dates - they are easy to guess.
```

## Strength levels

PERFECTPASS shows zxcvbn's native scale:

| Score | Label | Meaning (zxcvbn guess thresholds) |
|------:|-------|-----------------------------------|
| 0 | Very Weak | fewer than ~10^3 guesses - guessable almost instantly |
| 1 | Weak | fewer than ~10^6 |
| 2 | Fair | fewer than ~10^8 |
| 3 | Strong | fewer than ~10^10 |
| 4 | Very Strong | 10^10 guesses or more |

Having uppercase letters, digits and symbols does **not** raise the score by itself; predictable structure
(like `Password1!`) is penalised. These scores are model-based approximations, not scientific guarantees.

## Brute-force estimation

Time = *estimated guesses ÷ guesses per second*. "Estimated guesses" comes from zxcvbn (pattern-aware: it
assumes attackers try common passwords, words, names, dates and substitutions first). The tool also shows a
pure brute-force search over the character pool (average case = half the space).

- **Online guessing** - against a live login; slow due to rate limits.
- **Offline hash cracking** - against a stolen hash database; speed depends on the hash (MD5/SHA-1 fast, bcrypt/Argon2 slow).
- **Dictionary attack** - likely passwords first.
- **Brute force** - every combination; only practical for short passwords.

The speeds (1k, 1M, 1B, 100B per second) are **illustrations, not real-world measurements**. No password is
"impossible" to crack. Very large values are handled in log-space so nothing overflows.

## Entropy

`entropy bits = length × log2(pool size)`, where the pool comes from the character types present
(26 lowercase, 26 uppercase, 10 digits, 33 symbols, 100 for non-ASCII - the last is an assumption).
This is the entropy of a *uniformly random* password with that shape. Human-chosen passwords are not random,
so the pattern-aware estimate is usually far lower and is the more realistic figure. Entropy is never
presented as a guarantee.

## Breach checking and k-anonymity

1. SHA-1 of the password is computed **locally**.
2. Only the **first 5 hex characters** are sent to `api.pwnedpasswords.com/range/<prefix>`.
3. The service returns all suffixes with that prefix (padding is requested).
4. Your device compares the remaining 35 characters locally.

The password and the full hash never leave the device and are never logged. The service can still see your
IP address and the 5-character prefix. A "not found" result does **not** mean a password is safe. The first
online check requires explicit consent; confirmation can be required every time; the check can be disabled
in Settings. Network timeout 8 s, up to 2 retries, friendly offline/timeout/service messages.

## Privacy policy

- Passwords are read with `getpass` (hidden) and analysed in memory.
- Passwords are never written to disk, logged, or put in exception messages (errors show only the exception *type*).
- Generated passwords/passphrases are displayed but never saved; no history files exist.
- The only file written is `settings.json` with preferences (no passwords, hashes or keys):
  `~/.config/perfectpass/settings.json` (override with `PERFECTPASS_CONFIG_DIR`).
- No telemetry. The only network feature is the optional breach check.
- `data/common_passwords.txt` is a public-style blocklist of notoriously weak passwords used for detection;
  it contains no user data.

Details: [docs/PRIVACY.md](docs/PRIVACY.md).

## Security limitations

- Python cannot reliably erase every copy of a password from memory (strings are immutable; Android and the
  runtime may copy them). PERFECTPASS only minimises exposure.
- Clipboard contents can be read by other apps and clipboard managers. Copying is optional and a warning is shown.
- Passwords you generate are printed to your screen (shoulder-surfing, screen recording, terminal scrollback).
- Strength and crack-time figures are estimates under stated assumptions.
- The bundled passphrase wordlist is small (684 words, ~9.4 bits per word); use 6+ words or swap in a larger list.
- The built-in fallback estimator (used only if zxcvbn is missing) has small dictionaries and is much less accurate.
- PERFECTPASS cannot protect against malware, keyloggers, phishing or a compromised device.

More: [docs/SECURITY.md](docs/SECURITY.md).

## Troubleshooting

| Problem | Fix |
|---------|-----|
| `Setup is incomplete: no virtual environment` | Run `bash scripts/install-termux.sh` (or `install-linux.sh`) |
| `Missing Python packages: rich, zxcvbn` | Re-run the install script; check your internet connection |
| Termux mirror / `pkg` errors | `termux-change-repo`, then `pkg update` |
| "No clipboard tool found" | `pkg install termux-api` and install the Termux:API app |
| Hidden typing seems to do nothing | That is expected - input is hidden; press Enter when done |
| Narrow screen looks cramped | Settings → turn on *Plain ASCII borders*, rotate the phone, or reduce font size |

More: [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md).

## Testing

```bash
source .venv/bin/activate
python -m pytest            # full suite
python -m pytest -q tests/test_password_generator.py
```

Tests use only obviously dummy passwords, never touch your real settings directory, and never use the
network (breach-checker tests use an injected fetcher; one test deliberately targets an unreachable local
port to check offline handling). One test (`test_zxcvbn_engine_used_when_installed`) is skipped when zxcvbn is
not installed, so run the suite after installing the requirements to exercise it.

## Contributing

Issues and pull requests are welcome. Please: keep logic in `modules/` free of printing, add pytest tests for
changes, never add real passwords or logging of secrets, and keep tables narrow for phone screens.

## License

MIT - see [LICENSE](LICENSE). The passphrase wordlist is MIT as well; see
[data/wordlist/WORDLIST_LICENSE.md](data/wordlist/WORDLIST_LICENSE.md).
