"""Content for the Security Knowledge Center (plain-language explanations)."""

from __future__ import annotations

from modules import crack_estimator, entropy_analyzer

TOPICS: dict[str, tuple[str, str]] = {
    "1": ("What makes a password strong?",
          "Length and unpredictability matter most. A long, random password or a passphrase of "
          "several random words beats a short password full of symbols. Uppercase letters, digits "
          "and symbols help only if they are not used in predictable ways (like Password1!)."),
    "2": ("Password managers",
          "A password manager creates and remembers a different strong password for every site, so "
          "you only memorise one strong master passphrase. Choose a well-reviewed manager and protect "
          "it with two-factor authentication."),
    "3": ("Two-factor authentication (2FA)",
          "2FA adds a second proof (an app code, security key or passkey) on top of your password. "
          "Even if a password leaks, the attacker still needs the second factor. Prefer authenticator "
          "apps or security keys over SMS when possible."),
    "4": ("Online vs offline attacks", "\n".join(f"{k}: {v}" for k, v in list(crack_estimator.EXPLANATIONS.items())[:2])),
    "5": ("Dictionary vs brute-force attacks", "\n".join(f"{k}: {v}" for k, v in list(crack_estimator.EXPLANATIONS.items())[2:])),
    "6": ("Entropy in plain words", entropy_analyzer.EXPLANATION),
    "7": ("Password reuse and breaches",
          "When a site is breached, attackers try the leaked passwords on other sites ('credential "
          "stuffing'). Reusing a password turns one breach into many. Use a unique password per account."),
    "8": ("How the breach check protects privacy (k-anonymity)",
          "Your password is hashed on your device and only the first 5 characters of the hash are "
          "sent to the service. It returns all hashes that start the same way and your device checks "
          "for a match locally. The password and the full hash are never sent."),
    "9": ("Passphrases",
          "A passphrase is several random words, e.g. four to six words picked by a computer. They are "
          "long (which helps a lot) and easier to type and remember than random symbols. The words must "
          "be chosen randomly - a famous quote or song lyric is NOT a safe passphrase."),
    "10": ("Limits of this tool",
           "Strength scores are estimates from a model. PERFECTPASS cannot guarantee security, cannot "
           "wipe passwords from memory reliably (Python and Android do not allow that), and cannot protect "
           "you from malware, phishing or a compromised device. Clipboard contents can be read by other apps."),
}
