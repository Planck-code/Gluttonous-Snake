"""
Audio manager — loads and plays sound effects with graceful fallback.
"""
import os
import pygame


# Sound file mapping: key -> filename
SOUND_FILES = {
    "eat":       "eat.wav",
    "eat_rare":  "eat_rare.wav",
    "death":     "death.wav",
    "click":     "click.wav",
    "new_record": "new_record.wav",
}


class AudioManager:
    def __init__(self, settings):
        self.sound_enabled = settings.get("sound_enabled", True)
        self.volume = settings.get("volume", 0.7)
        self._sounds = {}

        # Locate the assets/sounds directory
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        sounds_dir = os.path.join(base, "assets", "sounds")

        for key, filename in SOUND_FILES.items():
            path = os.path.join(sounds_dir, filename)
            try:
                self._sounds[key] = pygame.mixer.Sound(path)
                self._sounds[key].set_volume(self.volume)
            except (pygame.error, FileNotFoundError):
                self._sounds[key] = None  # missing sound — silent fallback

    def play(self, key):
        """Play a sound by key. Silently ignores missing files."""
        if not self.sound_enabled:
            return
        snd = self._sounds.get(key)
        if snd is not None:
            snd.play()

    def apply_settings(self, settings):
        """Update volume and mute state from settings dict."""
        self.sound_enabled = settings.get("sound_enabled", True)
        self.volume = settings.get("volume", 0.7)
        for snd in self._sounds.values():
            if snd is not None:
                snd.set_volume(self.volume)

    def toggle(self):
        """Toggle sound on/off. Returns new state."""
        self.sound_enabled = not self.sound_enabled
        return self.sound_enabled
