# Privacy

## What stays on your device

Everything except the optional breach check: strength analysis, crack estimates, weakness detection,
suggestions, entropy, comparison, and password / passphrase generation.

## What is stored

Only `settings.json` (preferences such as generator length and whether online checks are allowed), at
`~/.config/perfectpass/settings.json` or `$PERFECTPASS_CONFIG_DIR/settings.json`. It never contains passwords,
hashes, keys or generated values. Delete it any time (or run `scripts/uninstall.sh`).

PERFECTPASS creates no logs, no password history, no caches of entered or generated passwords, and no telemetry.

## The optional online breach check

- You are shown an explanation and must confirm before the first check (and before every check unless you turn confirmation off in Settings).
- Your device computes SHA-1(password) and sends only the first 5 hex characters to `https://api.pwnedpasswords.com/range/<prefix>`.
- The service therefore learns: your IP address, the time of the request, and that 5-character prefix - which is shared by hundreds of other passwords.
- The password and the full hash are never sent, stored or logged.
- You can switch the feature off entirely in Settings (option 12).
- Not being found does not prove a password is safe.

## Clipboard

If you choose to copy a generated password, it is placed on the system clipboard, which other apps may read.
PERFECTPASS shows a warning and offers to clear the clipboard.
