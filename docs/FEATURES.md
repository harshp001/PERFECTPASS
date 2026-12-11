# Features

| Menu | Feature | Module(s) | Notes |
|------|---------|-----------|-------|
| 1 | Strength Analyzer | `modules/analyzer.py` | zxcvbn score 0-4; first 72 characters analysed for very long input |
| 2 | Security Audit | analyzer, crack_estimator, entropy_analyzer, recommendations, breach_checker | Breach check is opt-in |
| 3 | Brute-Force Estimator | `modules/crack_estimator.py` | 4 preset speeds + custom rate (positive, <= 1e18) |
| 4 | Weakness Detector | `modules/weakness_detector.py` | 15 rule codes; messages never quote the password |
| 5 | Suggestions | `modules/recommendations.py` | Driven by detected weaknesses |
| 6 | Password Generator | `modules/password_generator.py` | `secrets` only; length 8-128; guarantees one character from every selected type |
| 7 | Passphrase Generator | `modules/passphrase_generator.py` | 3-12 words; wordlist >= 256 words enforced |
| 8 | Breach Checker | `modules/breach_checker.py` | k-anonymity; timeout 8 s; 2 retries |
| 9 | Compare | `modules/password_comparator.py` | Winner decided on estimated guesses (ties within ~2x) |
| 10 | Entropy | `modules/entropy_analyzer.py` | Theoretical vs pattern-aware |
| 11 | Knowledge Center | `modules/knowledge.py` | 10 topics |
| 12 | Settings | `config.py` | JSON preferences only |
| 13 | About | `ui/report.py` | |

## Weakness codes

`empty`, `very_short`, `short`, `common_password`, `repeated_chars`, `repeated_pattern`, `numeric_sequence`,
`alpha_sequence`, `keyboard_pattern`, `predictable_substitution`, `common_word`, `date_pattern`, `digits_only`,
`single_case_letters`, `repeated_words`.

## Known feature limits

- "Common names" detection is limited to a small built-in list of very common first names/words; zxcvbn
  (when installed) has far larger name and word dictionaries.
- Dictionary-word detection in the *weakness detector* is a small list; the strength score itself comes from zxcvbn.
- Clipboard copy needs a clipboard tool (`termux-clipboard-set`, `wl-copy`, `xclip`, `xsel` or `pbcopy`).
