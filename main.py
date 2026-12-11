#!/usr/bin/env python3
"""PERFECTPASS - Advanced Password Intelligence Toolkit (entry point)."""

from __future__ import annotations

import math
import sys

import config
from modules import analyzer as analyzer_mod
from modules import breach_checker, crack_estimator, entropy_analyzer, knowledge, password_comparator
from modules import passphrase_generator as pp
from modules import password_generator as pg
from modules import recommendations, weakness_detector
from ui import banner, menu, prompts, report, styles
from ui.styles import esc
from utils import clipboard
from utils.security import safe_error
from utils.validation import ValidationError, validate_rate, validate_separator


def _p(*args, **kwargs):
    styles.console.print(*args, **kwargs)


class App:
    def __init__(self, settings: dict | None = None):
        self.settings = settings if settings is not None else config.load_settings()
        styles.configure(self.settings["color"], self.settings["ascii_only"])

    # ------------------------------------------------------------------ helpers
    def save(self) -> None:
        if not config.save_settings(self.settings):
            _p("[yellow]Could not save settings to disk; they apply only for this session.[/yellow]")

    def heading(self, text: str) -> None:
        _p()
        styles.console.rule(f"[bold cyan]{text}[/bold cyan]")

    def read_pw(self, label: str = "Password") -> str | None:
        return prompts.ask_password(label)

    # ------------------------------------------------------------------ features
    def strength_analyzer(self) -> None:
        self.heading("Password Strength Analyzer")
        pw = self.read_pw()
        if pw is None:
            return
        a = analyzer_mod.analyze(pw)
        report.show_analysis(a)
        report.show_suggestions(recommendations.suggest(a["weaknesses"], a["score"], a["feedback_suggestions"]))

    def security_audit(self) -> None:
        self.heading("Advanced Password Security Audit")
        pw = self.read_pw()
        if pw is None:
            return
        a = analyzer_mod.analyze(pw)
        report.show_analysis(a, detailed=True)
        _p()
        report.show_crack_estimate(crack_estimator.estimate(a["guesses"], a["guesses_log10"], pw,
                                                             rates=crack_estimator.SPEED_SCENARIOS))
        _p()
        report.show_entropy(entropy_analyzer.analyze_entropy(pw), a)
        _p()
        report.show_suggestions(recommendations.suggest(a["weaknesses"], a["score"], a["feedback_suggestions"]))
        _p()
        if self.settings["online_breach_check"]:
            if prompts.ask_yes_no("Also run the optional online breach check for this password?", default=False):
                self.run_breach_check(pw)
        else:
            _p("[grey62]Online breach check is disabled in Settings (skipped).[/grey62]")

    def brute_force_estimator(self) -> None:
        self.heading("Brute-Force Resistance Estimator")
        pw = self.read_pw()
        if pw is None:
            return
        a = analyzer_mod.analyze(pw)
        scenarios = list(crack_estimator.SPEED_SCENARIOS)
        raw = prompts.ask_text("Optional extra attacker speed in guesses/second (e.g. 5e9), Enter to skip", "")
        if raw:
            try:
                rate = validate_rate(raw)
                scenarios.append(crack_estimator.Scenario("custom", f"Your scenario ({esc(str(raw))}/s)", rate, "custom"))
            except ValidationError as exc:
                _p(f"[yellow]{exc} Using the standard scenarios only.[/yellow]")
        est = crack_estimator.estimate(a["guesses"], a["guesses_log10"], pw, rates=tuple(scenarios))
        report.show_engine(a)
        report.show_crack_estimate(est)
        _p()
        report.show_attack_explanations()

    def weakness_detector(self) -> None:
        self.heading("Password Weakness Detector")
        pw = self.read_pw()
        if pw is None:
            return
        report.show_weaknesses(weakness_detector.sorted_weaknesses(weakness_detector.detect(pw)))

    def improvement_suggestions(self) -> None:
        self.heading("Password Improvement Suggestions")
        pw = self.read_pw()
        if pw is None:
            return
        a = analyzer_mod.analyze(pw)
        _p(f"Current rating: {a['label']} ({a['score']}/4)")
        report.show_suggestions(recommendations.suggest(a["weaknesses"], a["score"], a["feedback_suggestions"]))

    # ------------------------------------------------------------------ generators
    def _offer_output_actions(self, items: list[str]) -> None:
        """After generation: copy, analyse, clear clipboard."""
        while True:
            _p("[cyan]Actions:[/cyan] \\[c] copy one   \\[a] analyse one   \\[x] clear clipboard   Enter = done")
            choice = prompts.ask_text("Choose", "").lower()
            if choice == "":
                return
            if choice == "x":
                ok, msg = clipboard.clear_clipboard()
                _p(f"[green]{msg}[/green]" if ok else f"[yellow]{esc(msg)}[/yellow]")
                continue
            if choice not in ("c", "a"):
                _p("[red]Please type c, a, x or press Enter.[/red]")
                continue
            idx = 1
            if len(items) > 1:
                idx = prompts.ask_int("Which one", 1, 1, len(items))
            chosen = items[idx - 1]
            if choice == "c":
                _p(f"[yellow]{clipboard.CLIPBOARD_WARNING}[/yellow]")
                ok, msg = clipboard.copy_text(chosen)
                _p(f"[green]{msg}[/green]" if ok else f"[yellow]{esc(msg)}[/yellow]")
            else:
                report.show_analysis(analyzer_mod.analyze(chosen))

    def password_generator(self) -> None:
        self.heading("Secure Password Generator")
        s = self.settings
        _p("[grey62]Uses the operating system's secure random generator. Passwords are shown on screen "
           "only and are never saved.[/grey62]")
        length = prompts.ask_int("Length", s["generator_length"], config.MIN_PASSWORD_LENGTH, config.MAX_PASSWORD_LENGTH)
        gs = pg.GeneratorSettings(
            length=length,
            use_lower=prompts.ask_yes_no("Include lowercase (a-z)?", s["generator_lower"]),
            use_upper=prompts.ask_yes_no("Include uppercase (A-Z)?", s["generator_upper"]),
            use_digits=prompts.ask_yes_no("Include numbers (0-9)?", s["generator_digits"]),
            use_symbols=prompts.ask_yes_no("Include symbols (!@#...)?", s["generator_symbols"]),
            exclude_ambiguous=prompts.ask_yes_no("Exclude look-alike characters (I l 1 O 0 o |)?",
                                                 s["generator_exclude_ambiguous"]),
        )
        count = prompts.ask_int("How many passwords", 1, 1, config.MAX_BATCH)
        try:
            passwords = pg.generate_many(gs, count)
            bits = pg.theoretical_bits(gs)
        except ValidationError as exc:
            _p(f"[red]Cannot generate: {esc(str(exc))}[/red]")
            return
        for i, pw in enumerate(passwords, 1):
            _p(f"[bold green]{i:>2}.[/bold green] {esc(pw)}")
        _p(f"[grey62]Randomly generated: about {bits:.0f} bits of entropy "
           f"({pg.pool_size(gs)} possible characters per position).[/grey62]")
        self._offer_output_actions(passwords)

    def passphrase_generator(self) -> None:
        self.heading("Secure Passphrase Generator")
        s = self.settings
        try:
            wl = pp.load_wordlist()
        except pp.WordlistError as exc:
            _p(f"[red]{esc(str(exc))}[/red]")
            return
        per_word = math.log2(len(wl))
        _p(f"[grey62]Wordlist: {len(wl)} words (~{per_word:.1f} bits per word). Words are chosen with the OS "
           f"secure random generator. Use 6+ words for strong protection.[/grey62]")
        words = prompts.ask_int("Number of words", s["passphrase_words"], config.MIN_WORDS, config.MAX_WORDS)
        while True:
            sep = prompts.ask_text("Separator (up to 3 characters, e.g. - . _ or a space)", "-")
            try:
                validate_separator(sep)
                break
            except ValidationError as exc:
                _p(f"[red]{exc}[/red]")
        ps = pp.PassphraseSettings(
            words=words, separator=sep,
            capitalize=prompts.ask_yes_no("Capitalize each word?", False),
            add_number=prompts.ask_yes_no("Add a random 2-digit number to one word?", False),
        )
        count = prompts.ask_int("How many passphrases", 1, 1, config.MAX_BATCH)
        try:
            items = pp.generate_many(ps, count, wl)
        except (ValidationError, pp.WordlistError) as exc:
            _p(f"[red]Cannot generate: {esc(str(exc))}[/red]")
            return
        for i, phrase in enumerate(items, 1):
            _p(f"[bold green]{i:>2}.[/bold green] {esc(phrase)}")
        bits = pp.entropy_bits(ps, len(wl))
        _p(f"[grey62]Estimated entropy: about {bits:.0f} bits (assuming an attacker knows this wordlist and "
           f"your settings).[/grey62]")
        if bits < 60:
            _p("[yellow]Tip: add more words to raise this above ~60 bits.[/yellow]")
        self._offer_output_actions(items)

    # ------------------------------------------------------------------ breach check
    def run_breach_check(self, pw: str) -> None:
        s = self.settings
        if not s["online_breach_check"]:
            _p("[yellow]Online breach checking is turned off in Settings.[/yellow]")
            return
        if not s["online_check_acknowledged"] or s["confirm_before_online"]:
            _p(styles.make_panel(esc(breach_checker.PRIVACY_EXPLANATION), title="Privacy", style="cyan"))
            if not prompts.ask_yes_no("Do you agree to send the 5-character hash prefix to the service?", default=False):
                _p("[yellow]Online check cancelled. Nothing was sent.[/yellow]")
                return
            if not s["online_check_acknowledged"]:
                s["online_check_acknowledged"] = True
                self.save()
        try:
            with styles.console.status("Checking (only a 5-character hash prefix is sent)..."):
                result = breach_checker.check_password(pw)
        except breach_checker.BreachCheckError as exc:
            _p(f"[yellow]Breach check failed: {esc(str(exc))}[/yellow]")
            _p("[grey62]Your password was not exposed. Offline analysis still works; try the check again "
               "when you are online.[/grey62]")
            return
        except Exception as exc:  # noqa: BLE001 - never leak details that could hold secrets
            _p(f"[yellow]Unexpected error ({esc(safe_error(exc))}). The check could not be completed.[/yellow]")
            return
        report.show_breach_result(result)

    def breach_checker(self) -> None:
        self.heading("Password Breach Checker")
        if not self.settings["online_breach_check"]:
            _p("[yellow]Online breach checking is disabled. Enable it in Settings (option 12) to use this.[/yellow]")
            return
        _p(esc(breach_checker.PRIVACY_EXPLANATION))
        pw = self.read_pw()
        if pw is None:
            return
        self.run_breach_check(pw)

    # ------------------------------------------------------------------ compare / entropy
    def compare_passwords(self) -> None:
        self.heading("Compare Two Passwords")
        a = self.read_pw("Password A")
        if a is None:
            return
        b = self.read_pw("Password B")
        if b is None:
            return
        report.show_comparison(password_comparator.compare(a, b))

    def entropy_analyzer(self) -> None:
        self.heading("Password Entropy Analyzer")
        pw = self.read_pw()
        if pw is None:
            return
        report.show_entropy(entropy_analyzer.analyze_entropy(pw), analyzer_mod.analyze(pw))

    # ------------------------------------------------------------------ info / settings
    def knowledge_center(self) -> None:
        while True:
            self.heading("Security Knowledge Center")
            for key, (title, _) in knowledge.TOPICS.items():
                _p(f"  {key:>2}. {title}")
            _p("   0. Back")
            choice = prompts.ask_text("Choose a topic", "0")
            if choice == "0":
                return
            topic = knowledge.TOPICS.get(choice)
            if not topic:
                _p("[red]Please enter a number from the list.[/red]")
                continue
            _p(styles.make_panel(esc(topic[1]), title=topic[0], style="cyan"))
            prompts.pause()

    def settings_menu(self) -> None:
        s = self.settings
        toggles = [
            ("online_breach_check", "Allow online breach checking"),
            ("confirm_before_online", "Ask for confirmation before every online check"),
            ("generator_lower", "Generator: lowercase"),
            ("generator_upper", "Generator: uppercase"),
            ("generator_digits", "Generator: numbers"),
            ("generator_symbols", "Generator: symbols"),
            ("generator_exclude_ambiguous", "Generator: exclude look-alike characters"),
            ("color", "Coloured output"),
            ("ascii_only", "Plain ASCII borders"),
        ]
        while True:
            self.heading("Application Settings")
            rows = []
            n = 1
            for key, label in toggles:
                rows.append((str(n), label, "ON" if s[key] else "OFF"))
                n += 1
            rows.append((str(n), "Default generator length", str(s["generator_length"])))
            rows.append((str(n + 1), "Default passphrase word count", str(s["passphrase_words"])))
            rows.append((str(n + 2), "Reset to defaults", ""))
            tbl = styles.make_table("Settings", [("#", {"style": "cyan"}), ("Setting", {}), ("Value", {"style": "bold"})])
            for r in rows:
                tbl.add_row(*r)
            _p(tbl)
            _p(f"[grey62]Saved to: {esc(str(config.settings_path()))} (preferences only - never passwords)[/grey62]")
            choice = prompts.ask_text("Number to change, or 0 to go back", "0")
            if choice == "0":
                return
            try:
                num = int(choice)
            except ValueError:
                _p("[red]Please enter a number from the list.[/red]")
                continue
            if 1 <= num <= len(toggles):
                key = toggles[num - 1][0]
                s[key] = not s[key]
            elif num == len(toggles) + 1:
                s["generator_length"] = prompts.ask_int("Default length", s["generator_length"],
                                                        config.MIN_PASSWORD_LENGTH, config.MAX_PASSWORD_LENGTH)
            elif num == len(toggles) + 2:
                s["passphrase_words"] = prompts.ask_int("Default word count", s["passphrase_words"],
                                                        config.MIN_WORDS, config.MAX_WORDS)
            elif num == len(toggles) + 3:
                self.settings = s = dict(config.DEFAULT_SETTINGS)
            else:
                _p("[red]Please enter a number from the list.[/red]")
                continue
            if not (s["generator_lower"] or s["generator_upper"] or s["generator_digits"] or s["generator_symbols"]):
                _p("[yellow]At least one generator character type must stay on; re-enabling lowercase.[/yellow]")
                s["generator_lower"] = True
            self.save()
            styles.configure(s["color"], s["ascii_only"])

    def about(self) -> None:
        self.heading("About PERFECTPASS")
        report.show_about()

    # ------------------------------------------------------------------ main loop
    def dispatch(self) -> dict:
        return {
            "1": self.strength_analyzer, "2": self.security_audit, "3": self.brute_force_estimator,
            "4": self.weakness_detector, "5": self.improvement_suggestions, "6": self.password_generator,
            "7": self.passphrase_generator, "8": self.breach_checker, "9": self.compare_passwords,
            "10": self.entropy_analyzer, "11": self.knowledge_center, "12": self.settings_menu,
            "13": self.about,
        }

    def run(self) -> int:
        banner.show_banner()
        banner.show_engine_notice(analyzer_mod.zxcvbn_available(), styles.HAVE_RICH)
        handlers = self.dispatch()
        while True:
            _p()
            menu.show_menu()
            try:
                choice = menu.normalize_choice(prompts.ask_text("Select an option", ""))
            except (KeyboardInterrupt, EOFError):
                _p("\n[cyan]Goodbye - stay safe![/cyan]")
                return 0
            if choice == "0":
                _p("[cyan]Goodbye - stay safe! Remember to clear your clipboard if you copied anything.[/cyan]")
                return 0
            handler = handlers.get(choice)
            if handler is None:
                _p("[red]That is not a menu option. Please type a number from 0 to 13.[/red]")
                continue
            try:
                handler()
                if choice not in ("11", "12"):
                    prompts.pause()
            except KeyboardInterrupt:
                _p("\n[yellow]Cancelled. Returning to the menu.[/yellow]")
            except EOFError:
                _p("\n[yellow]Input closed. Exiting.[/yellow]")
                return 0
            except Exception as exc:  # noqa: BLE001 - last-resort guard; never print exception args
                _p(f"[red]Something went wrong ({esc(safe_error(exc))}). Returning to the menu.[/red]")


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv and argv[0] in ("-V", "--version"):
        print(f"{config.APP_NAME} {config.APP_VERSION}")
        return 0
    if argv and argv[0] in ("-h", "--help"):
        print(f"{config.APP_FULL_NAME} {config.APP_VERSION}\nUsage: python main.py   (interactive menu)")
        return 0
    return App().run()


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\nGoodbye - stay safe!")
        sys.exit(0)
