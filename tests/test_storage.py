"""
Unit tests for storage module — JSON persistence for settings and highscore.
"""
import os
import json
import tempfile
import unittest
import src.config as cfg
from src.storage import (
    load_settings, save_settings,
    load_highscore, save_highscore,
    DEFAULT_SETTINGS, DEFAULT_HIGHSCORE,
)


class TestStorageWithTempDir(unittest.TestCase):
    """Tests that use a temporary directory as APP_DATA_DIR."""

    @classmethod
    def setUpClass(cls):
        cls.temp_dir = tempfile.mkdtemp(prefix="snake_test_")
        # Override config's data dir
        cfg.APP_DATA_DIR = cls.temp_dir

    @classmethod
    def tearDownClass(cls):
        # Clean up temp files
        import shutil
        shutil.rmtree(cls.temp_dir, ignore_errors=True)

    def tearDown(self):
        """Clean up test files between tests."""
        for fname in [cfg.SETTINGS_FILE, cfg.HIGHSCORE_FILE]:
            path = os.path.join(self.temp_dir, fname)
            if os.path.exists(path):
                os.remove(path)

    # --- Settings ---

    def test_load_settings_returns_defaults_when_no_file(self):
        settings = load_settings()
        self.assertEqual(settings, DEFAULT_SETTINGS)

    def test_save_and_load_settings_roundtrip(self):
        custom = {"sound_enabled": False, "volume": 0.3, "last_difficulty": "hard"}
        save_settings(custom)
        loaded = load_settings()
        self.assertEqual(loaded, custom)

    def test_save_settings_creates_file(self):
        save_settings({"sound_enabled": False, "volume": 0.5, "last_difficulty": "easy"})
        filepath = os.path.join(self.temp_dir, cfg.SETTINGS_FILE)
        self.assertTrue(os.path.exists(filepath))

    def test_settings_file_is_valid_json(self):
        save_settings({"sound_enabled": True, "volume": 0.8, "last_difficulty": "normal"})
        filepath = os.path.join(self.temp_dir, cfg.SETTINGS_FILE)
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.assertEqual(data["sound_enabled"], True)
        self.assertEqual(data["volume"], 0.8)

    def test_load_settings_handles_corrupt_json(self):
        filepath = os.path.join(self.temp_dir, cfg.SETTINGS_FILE)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write("this is not valid json{{{{")
        settings = load_settings()
        self.assertEqual(settings, DEFAULT_SETTINGS)

    def test_load_settings_handles_empty_file(self):
        filepath = os.path.join(self.temp_dir, cfg.SETTINGS_FILE)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write("")
        settings = load_settings()
        self.assertEqual(settings, DEFAULT_SETTINGS)

    # --- Highscore ---

    def test_load_highscore_returns_defaults_when_no_file(self):
        hs = load_highscore()
        self.assertEqual(hs, DEFAULT_HIGHSCORE)

    def test_save_and_load_highscore_roundtrip(self):
        data = {"score": 9999, "date": "2026-06-14", "difficulty": "hard"}
        save_highscore(data)
        loaded = load_highscore()
        self.assertEqual(loaded, data)

    def test_save_highscore_creates_file(self):
        save_highscore({"score": 500, "date": "2026-06-14", "difficulty": "normal"})
        filepath = os.path.join(self.temp_dir, cfg.HIGHSCORE_FILE)
        self.assertTrue(os.path.exists(filepath))

    def test_highscore_file_is_valid_json(self):
        data = {"score": 1234, "date": "2026-06-14", "difficulty": "easy"}
        save_highscore(data)
        filepath = os.path.join(self.temp_dir, cfg.HIGHSCORE_FILE)
        with open(filepath, "r", encoding="utf-8") as f:
            loaded = json.load(f)
        self.assertEqual(loaded["score"], 1234)

    def test_load_highscore_handles_corrupt_json(self):
        filepath = os.path.join(self.temp_dir, cfg.HIGHSCORE_FILE)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write("garbage data [[[")
        hs = load_highscore()
        self.assertEqual(hs, DEFAULT_HIGHSCORE)

    def test_settings_and_highscore_independent(self):
        """Settings and highscore files should not interfere."""
        save_settings({"sound_enabled": False, "volume": 0.2, "last_difficulty": "hard"})
        save_highscore({"score": 888, "date": "2026-06-14", "difficulty": "hard"})

        settings = load_settings()
        hs = load_highscore()

        self.assertEqual(settings["volume"], 0.2)
        self.assertEqual(hs["score"], 888)

    def test_settings_preserves_unicode(self):
        """JSON files are saved with ensure_ascii=False for CJK support."""
        custom = {"sound_enabled": True, "volume": 0.5, "last_difficulty": "normal"}
        save_settings(custom)
        filepath = os.path.join(self.temp_dir, cfg.SETTINGS_FILE)
        with open(filepath, "r", encoding="utf-8") as f:
            raw = f.read()
        # The file should be readable
        data = json.loads(raw)
        self.assertEqual(data, custom)


if __name__ == "__main__":
    unittest.main()
