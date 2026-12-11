import json

import config


def test_defaults_when_no_file(tmp_path):
    assert config.load_settings(tmp_path / "missing.json") == config.DEFAULT_SETTINGS


def test_save_and_load_roundtrip(tmp_path):
    path = tmp_path / "s.json"
    s = dict(config.DEFAULT_SETTINGS, generator_length=32, online_breach_check=False)
    assert config.save_settings(s, path)
    assert config.load_settings(path)["generator_length"] == 32
    assert config.load_settings(path)["online_breach_check"] is False


def test_corrupt_file_falls_back_to_defaults(tmp_path):
    path = tmp_path / "s.json"
    path.write_text("{not json")
    assert config.load_settings(path) == config.DEFAULT_SETTINGS


def test_invalid_values_are_ignored(tmp_path):
    path = tmp_path / "s.json"
    path.write_text(json.dumps({"generator_length": 100000, "color": "yes", "evil": 1,
                                "passphrase_words": 5}))
    loaded = config.load_settings(path)
    assert loaded["generator_length"] == config.DEFAULT_SETTINGS["generator_length"]
    assert loaded["color"] is True
    assert "evil" not in loaded
    assert loaded["passphrase_words"] == 5


def test_non_dict_json_ignored(tmp_path):
    path = tmp_path / "s.json"
    path.write_text("[1,2,3]")
    assert config.load_settings(path) == config.DEFAULT_SETTINGS


def test_unwritable_location_does_not_raise(tmp_path):
    blocker = tmp_path / "file"
    blocker.write_text("x")
    assert config.save_settings(dict(config.DEFAULT_SETTINGS), blocker / "sub" / "s.json") is False


def test_settings_file_contains_only_preferences(tmp_path):
    path = tmp_path / "s.json"
    config.save_settings(dict(config.DEFAULT_SETTINGS), path)
    data = json.loads(path.read_text())
    assert set(data) == set(config.DEFAULT_SETTINGS)
    assert not any("pass" in k and k not in ("generator_length",) and "words" not in k and "generator" not in k
                   for k in data)


def test_config_dir_env_override(tmp_path, monkeypatch):
    monkeypatch.setenv("PERFECTPASS_CONFIG_DIR", str(tmp_path / "x"))
    assert config.settings_path() == tmp_path / "x" / "settings.json"
