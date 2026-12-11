# Security notes

## Design rules

- Passwords come only from `getpass` (hidden). No command-line arguments carry passwords.
- Results returned by `modules/` contain **no password text** (tests assert this).
- Error handling prints exception *types* only (`utils.security.safe_error`) - never arguments or messages that might hold a password.
- No logging framework is used; there are no log files, history files or temp files containing secrets.
- Generation uses `secrets` (OS CSPRNG): `secrets.choice` and a Fisher-Yates shuffle driven by `secrets.randbelow`. The `random` module is not used (tests assert this).
- The breach checker sends only a 5-character SHA-1 prefix over HTTPS with `Add-Padding: true`.
- Clipboard helpers receive text on stdin, not on the command line.
- Settings contain preferences only and are validated on load (unknown keys and bad values are dropped).

## Limitations you should know about

1. **Memory:** Python strings are immutable and may be copied by the interpreter or OS. PERFECTPASS cannot guarantee that a password is erased from memory, especially on Android.
2. **Clipboard:** other apps and clipboard managers may read it. Use *clear clipboard* (`x` in the generator) after pasting.
3. **Screen:** generated passwords are displayed; terminal scrollback may keep them.
4. **Estimates:** strength scores and crack times are model outputs under assumptions, not guarantees.
5. **SHA-1:** used only because the Pwned Passwords API requires it; it is not used to protect anything.
6. **Threats out of scope:** keyloggers, malware, phishing, shoulder-surfing, a compromised device.
7. **Fallback estimator:** without zxcvbn the built-in estimator is simplified (small dictionaries). It is conservative for short and word-like passwords but can still over-rate unusual wordlists or non-English words.
8. **Wordlist:** 684 words (~9.4 bits/word). Use 6+ words, or replace the list (see `data/wordlist/WORDLIST_LICENSE.md`).

## Reporting a vulnerability

Open a private security advisory or contact the maintainers before publishing details.
