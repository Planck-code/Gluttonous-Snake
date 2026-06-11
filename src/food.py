"""
Food system — normal food (always present) and rare food (spawned occasionally).
"""
import random
from src.config import (
    GRID_WIDTH, GRID_HEIGHT,
    FOOD_NORMAL_SCORE, FOOD_RARE_SCORE,
    FOOD_RARE_TRIGGER_EVERY, FOOD_RARE_SPAWN_CHANCE,
    FOOD_RARE_LIFETIME_MS,
)


class FoodManager:
    def __init__(self):
        self.normal_food = self._random_position()
        self.rare_food = None          # (x, y) or None
        self.rare_timer = 0           # milliseconds remaining

    # --- Spawning ---

    def _random_position(self):
        """Return a random (x, y) within the grid."""
        x = random.randint(0, GRID_WIDTH - 1)
        y = random.randint(0, GRID_HEIGHT - 1)
        return (x, y)

    def try_spawn_rare(self):
        """Attempt to spawn rare food (40% chance when triggered)."""
        if random.random() < FOOD_RARE_SPAWN_CHANCE:
            self.rare_food = self._random_position()
            self.rare_timer = FOOD_RARE_LIFETIME_MS

    # --- Collision ---

    def check_collision(self, head_pos):
        """
        Check if snake head overlaps any food.
        Returns 'normal', 'rare', or None.
        """
        if head_pos == self.normal_food:
            self.normal_food = self._random_position()
            return "normal"

        if self.rare_food is not None and head_pos == self.rare_food:
            self.rare_food = None
            self.rare_timer = 0
            return "rare"

        return None

    # --- Timers ---

    def update_rare_timer(self, elapsed_ms):
        """Tick down rare food lifetime. Remove if expired."""
        if self.rare_food is not None:
            self.rare_timer -= elapsed_ms
            if self.rare_timer <= 0:
                self.rare_food = None
                self.rare_timer = 0

    # --- Scoring ---

    def normal_food_score(self):
        return FOOD_NORMAL_SCORE

    def rare_food_score(self):
        return FOOD_RARE_SCORE

    # --- Accessors ---

    def get_normal_food(self):
        return self.normal_food

    def get_rare_food(self):
        return self.rare_food

    def get_rare_timer_fraction(self):
        """Return 0.0–1.0 of remaining rare lifetime (for flashing animation)."""
        if self.rare_food is None or FOOD_RARE_LIFETIME_MS == 0:
            return 0.0
        return max(0.0, self.rare_timer / FOOD_RARE_LIFETIME_MS)
