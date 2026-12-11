# Architecture

```
            +-----------+
 keyboard → |  main.py  |  App: menu loop + one handler per menu option
            +-----+-----+
                  |
     +------------+-------------+
     |                          |
  ui/ (prompts, report,      modules/ (pure logic, returns dicts,
  tables, banner, menu)       never prints, never stores secrets)
     |                          |
  styles.py → Rich or          utils/ (validation, formatting,
  ui/_fallback.py              security, clipboard)
```

## Layers

- **`modules/`** - analysis and generation. Functions take a password string and return plain dictionaries / dataclasses that never include the password. `patterns.py` holds shared helpers.
- **`ui/`** - presentation only. `styles.py` imports Rich when available and otherwise substitutes the small plain-text classes in `_fallback.py`, so the same code renders either way.
- **`utils/`** - input validation (beginner-friendly messages), safe number/duration formatting (log-space, no overflow), hidden password input, clipboard helpers.
- **`config.py`** - constants, defaults, atomic save/load of non-sensitive preferences with validation.
- **`main.py`** - `App` class; `dispatch()` maps menu numbers to handlers; a last-resort handler prints only the exception type.

## Key flows

**Analysis:** `getpass` → `analyzer.analyze()` → (zxcvbn | built-in) guesses → `crack_estimator.estimate()` + `weakness_detector.detect()` → `report.show_*`.

**Breach check:** consent → `sha1_hex` → send 5-char prefix → parse response → local suffix compare → `BreachResult` (errors become friendly messages without secrets). The network function is injectable for tests.

**Generation:** validate → pick one char from each selected pool → fill with `secrets.choice` → Fisher-Yates shuffle with `secrets.randbelow`.

## Engines

| Engine | When | Notes |
|--------|------|-------|
| zxcvbn | installed and working | primary; native scores 0-4 |
| built-in | zxcvbn missing / error | minimum-cost segmentation over dictionary, sequence, repeat, keyboard, year and brute-force models; conservative caps (no score 4 under 12 chars, no score above 1 under 8) |

## Extending

Add a module in `modules/`, a renderer in `ui/report.py`, a handler + entry in `ui/menu.py` and `App.dispatch()`, and tests in `tests/`.
