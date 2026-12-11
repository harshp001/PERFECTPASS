import pytest

from modules import password_generator as pg
from utils.validation import ValidationError


def test_default_length_and_classes():
    for _ in range(200):
        pw = pg.generate_password(pg.GeneratorSettings(length=16))
        assert len(pw) == 16
        assert any(c in pg.LOWER for c in pw)
        assert any(c in pg.UPPER for c in pw)
        assert any(c in pg.DIGITS for c in pw)
        assert any(c in pg.SYMBOLS for c in pw)


def test_only_selected_classes_used():
    s = pg.GeneratorSettings(length=40, use_upper=False, use_symbols=False)
    for _ in range(50):
        pw = pg.generate_password(s)
        assert set(pw) <= set(pg.LOWER + pg.DIGITS)
        assert any(c in pg.DIGITS for c in pw) and any(c in pg.LOWER for c in pw)


def test_digits_only():
    s = pg.GeneratorSettings(length=12, use_upper=False, use_lower=False, use_symbols=False)
    assert pg.generate_password(s).isdigit()


def test_exclude_ambiguous():
    s = pg.GeneratorSettings(length=64, exclude_ambiguous=True)
    for _ in range(100):
        assert not (set(pg.generate_password(s)) & pg.AMBIGUOUS)


def test_no_character_type_selected_is_rejected():
    s = pg.GeneratorSettings(length=16, use_upper=False, use_lower=False, use_digits=False, use_symbols=False)
    with pytest.raises(ValidationError):
        pg.generate_password(s)


@pytest.mark.parametrize("length", [0, 1, 7, 129, 1000, -5])
def test_invalid_length_rejected(length):
    with pytest.raises(ValidationError):
        pg.generate_password(pg.GeneratorSettings(length=length))


def test_non_integer_length_rejected():
    with pytest.raises(ValidationError):
        pg.generate_password(pg.GeneratorSettings(length="16"))  # type: ignore[arg-type]
    with pytest.raises(ValidationError):
        pg.generate_password(pg.GeneratorSettings(length=True))  # type: ignore[arg-type]


def test_batch_count_limits():
    assert len(pg.generate_many(pg.GeneratorSettings(), 5)) == 5
    for bad in (0, -1, 21, 1000):
        with pytest.raises(ValidationError):
            pg.generate_many(pg.GeneratorSettings(), bad)


def test_passwords_are_unique_in_batch():
    batch = pg.generate_many(pg.GeneratorSettings(length=20), 20)
    assert len(set(batch)) == 20


def test_never_empty():
    assert pg.generate_password(pg.GeneratorSettings(length=8))


def test_uses_secrets_not_random():
    import inspect
    source = inspect.getsource(pg)
    assert "import random" not in source
    assert "random.random" not in source
    assert "secrets" in source


def test_distribution_is_not_obviously_biased():
    s = pg.GeneratorSettings(length=128, use_upper=False, use_symbols=False, use_digits=False)
    counts = {}
    for _ in range(40):
        for ch in pg.generate_password(s):
            counts[ch] = counts.get(ch, 0) + 1
    assert len(counts) == 26
    assert max(counts.values()) < 4 * min(counts.values())


def test_theoretical_bits():
    s = pg.GeneratorSettings(length=10, use_upper=False, use_symbols=False, use_digits=False)
    assert round(pg.theoretical_bits(s), 1) == round(10 * 4.700, 1)
