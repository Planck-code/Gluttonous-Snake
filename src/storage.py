"""
Local JSON persistence for settings and highscore.
"""
import os
import json
from src import config


def _data_dir():
    """Get APP_DATA_DIR dynamically — it's set at runtime by main.py."""
    return config.APP_DATA_DIR


def _read_json(filename, default):
    """Read a JSON file, returning `default` if missing or corrupt."""
    filepath = os.path.join(_data_dir(), filename)
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return default


def _write_json(filename, data):
    """Write data to a JSON file."""
    filepath = os.path.join(_data_dir(), filename)
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


# --- Settings ---

DEFAULT_SETTINGS = {
    "sound_enabled": True,
    "volume": 0.7,
    "last_difficulty": "normal",
}


def load_settings():
    return _read_json(config.SETTINGS_FILE, DEFAULT_SETTINGS)


def save_settings(settings):
    _write_json(config.SETTINGS_FILE, settings)


# --- Highscore ---

DEFAULT_HIGHSCORE = {
    "score": 0,
    "date": "",
    "difficulty": "normal",
}


def load_highscore():
    return _read_json(config.HIGHSCORE_FILE, DEFAULT_HIGHSCORE)


def save_highscore(data):
    _write_json(config.HIGHSCORE_FILE, data)
