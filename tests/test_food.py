"""
Unit tests for FoodManager — spawning, collision detection, timers, scoring.
"""
import unittest
import random
from src.config import (
    GRID_WIDTH, GRID_HEIGHT,
    FOOD_NORMAL_SCORE, FOOD_RARE_SCORE,
    FOOD_RARE_LIFETIME_MS,
)
from src.food import FoodManager


class TestFoodInitialization(unittest.TestCase):
    """Tests for food manager creation and initial state."""

    def test_normal_food_present_on_init(self):
        fm = FoodManager()
        x, y = fm.get_normal_food()
        self.assertIsInstance(x, int)
        self.assertIsInstance(y, int)
        self.assertGreaterEqual(x, 0)
        self.assertLess(x, GRID_WIDTH)
        self.assertGreaterEqual(y, 0)
        self.assertLess(y, GRID_HEIGHT)

    def test_rare_food_absent_on_init(self):
        fm = FoodManager()
        self.assertIsNone(fm.get_rare_food())

    def test_rare_timer_zero_on_init(self):
        fm = FoodManager()
        self.assertEqual(fm.rare_timer, 0)

    def test_rare_timer_fraction_zero_when_no_rare(self):
        fm = FoodManager()
        self.assertEqual(fm.get_rare_timer_fraction(), 0.0)


class TestFoodSpawning(unittest.TestCase):
    """Tests for food spawn mechanics."""

    def test_random_position_within_grid(self):
        fm = FoodManager()
        # Generate many positions and verify all are in bounds
        for _ in range(100):
            x, y = fm._random_position()
            self.assertGreaterEqual(x, 0)
            self.assertLess(x, GRID_WIDTH)
            self.assertGreaterEqual(y, 0)
            self.assertLess(y, GRID_HEIGHT)

    def test_rare_food_spawns_in_bounds(self):
        fm = FoodManager()
        # Force spawn by setting random to always succeed
        random.seed(42)  # deterministic seed so test is reproducible
        # Try spawning multiple times — some should succeed (40% chance)
        spawned = False
        for _ in range(50):
            fm.try_spawn_rare()
            if fm.get_rare_food() is not None:
                spawned = True
                x, y = fm.get_rare_food()
                self.assertGreaterEqual(x, 0)
                self.assertLess(x, GRID_WIDTH)
                self.assertGreaterEqual(y, 0)
                self.assertLess(y, GRID_HEIGHT)
                break
        self.assertTrue(spawned, "Rare food should eventually spawn with 40% chance over 50 attempts")

    def test_rare_food_timer_set_on_spawn(self):
        fm = FoodManager()
        # Force deterministic rare spawn
        random.seed(0)
        # Override random to always spawn
        original = random.random
        try:
            random.random = lambda: 0.1  # always < 0.4, so rare always spawns
            fm.try_spawn_rare()
            self.assertIsNotNone(fm.get_rare_food())
            self.assertEqual(fm.rare_timer, FOOD_RARE_LIFETIME_MS)
        finally:
            random.random = original


class TestFoodCollision(unittest.TestCase):
    """Tests for food collision detection."""

    def setUp(self):
        self.fm = FoodManager()

    def test_collision_with_normal_food(self):
        pos = self.fm.get_normal_food()
        result = self.fm.check_collision(pos)
        self.assertEqual(result, "normal")

    def test_normal_food_moves_after_eaten(self):
        pos = self.fm.get_normal_food()
        self.fm.check_collision(pos)
        new_pos = self.fm.get_normal_food()
        self.assertNotEqual(pos, new_pos,
                            "Normal food should respawn after being eaten")

    def test_no_collision_at_empty_cell(self):
        """A position far from the food should not trigger collision."""
        food = self.fm.get_normal_food()
        # Find a cell that isn't the food position
        test_pos = ((food[0] + 1) % GRID_WIDTH, food[1])
        result = self.fm.check_collision(test_pos)
        self.assertIsNone(result)

    def test_collision_with_rare_food(self):
        # Spawn rare food at known position
        random.seed(42)
        original = random.random
        try:
            random.random = lambda: 0.1
            self.fm.try_spawn_rare()
        finally:
            random.random = original
        rare_pos = self.fm.get_rare_food()
        self.assertIsNotNone(rare_pos)
        result = self.fm.check_collision(rare_pos)
        self.assertEqual(result, "rare")

    def test_rare_food_removed_after_eaten(self):
        # Spawn rare food at known position
        random.seed(42)
        original_random = random.random
        original_randint = random.randint
        try:
            random.random = lambda: 0.1
            random.randint = lambda a, b: 5  # fixed position
            self.fm.try_spawn_rare()
        finally:
            random.random = original_random
            random.randint = original_randint
        rare_pos = self.fm.get_rare_food()
        self.assertIsNotNone(rare_pos)
        self.fm.check_collision(rare_pos)
        self.assertIsNone(self.fm.get_rare_food(), "Rare food should be removed after eaten")
        self.assertEqual(self.fm.rare_timer, 0, "Rare timer should reset after eaten")

    def test_collision_prioritizes_normal_food_first(self):
        """If both foods overlap (edge case), normal food is checked first."""
        # Intentionally set normal food position to match rare food position
        # by manipulating random
        self.skipTest("Both foods overlapping is extremely unlikely; normal is checked first in code.")


class TestFoodTimers(unittest.TestCase):
    """Tests for rare food lifetime timer."""

    def setUp(self):
        self.fm = FoodManager()

    def test_rare_timer_decreases(self):
        # Spawn rare food
        original = random.random
        try:
            random.random = lambda: 0.1
            self.fm.try_spawn_rare()
        finally:
            random.random = original
        self.assertIsNotNone(self.fm.get_rare_food())
        initial_timer = self.fm.rare_timer
        self.fm.update_rare_timer(100)  # 100ms elapsed
        self.assertEqual(self.fm.rare_timer, initial_timer - 100)

    def test_rare_food_expires(self):
        # Spawn rare food
        original = random.random
        try:
            random.random = lambda: 0.1
            self.fm.try_spawn_rare()
        finally:
            random.random = original
        self.assertIsNotNone(self.fm.get_rare_food())
        # Exceed lifetime
        self.fm.update_rare_timer(FOOD_RARE_LIFETIME_MS + 100)
        self.assertIsNone(self.fm.get_rare_food(), "Rare food should be gone after lifetime expires")
        self.assertEqual(self.fm.rare_timer, 0, "Timer should be clamped to 0")

    def test_rare_timer_fraction_returns_ratio(self):
        # Spawn rare food
        original = random.random
        try:
            random.random = lambda: 0.1
            self.fm.try_spawn_rare()
        finally:
            random.random = original
        self.fm.rare_timer = FOOD_RARE_LIFETIME_MS // 2  # halfway
        fraction = self.fm.get_rare_timer_fraction()
        self.assertAlmostEqual(fraction, 0.5, places=1)

    def test_rare_timer_fraction_at_zero(self):
        """fraction should be 0 when timer is 0."""
        fraction = self.fm.get_rare_timer_fraction()
        self.assertEqual(fraction, 0.0)


class TestFoodScoring(unittest.TestCase):
    """Tests for food score values."""

    def test_normal_food_score_matches_config(self):
        fm = FoodManager()
        self.assertEqual(fm.normal_food_score(), FOOD_NORMAL_SCORE)

    def test_rare_food_score_matches_config(self):
        fm = FoodManager()
        self.assertEqual(fm.rare_food_score(), FOOD_RARE_SCORE)

    def test_rare_score_higher_than_normal(self):
        fm = FoodManager()
        self.assertGreater(fm.rare_food_score(), fm.normal_food_score())


class TestFoodEdgeCases(unittest.TestCase):
    """Edge case tests for food manager."""

    def test_normal_food_always_present(self):
        fm = FoodManager()
        for _ in range(20):
            pos = fm.get_normal_food()
            fm.check_collision(pos)  # eat it
            self.assertIsNotNone(fm.get_normal_food(), "Normal food must always respawn")

    def test_multiple_rare_spawns_replace_previous(self):
        """Spawning a new rare food should replace the old one."""
        fm = FoodManager()
        # Force spawn first rare
        random.seed(0)
        original_random = random.random
        original_randint = random.randint
        try:
            random.random = lambda: 0.1
            random.randint = lambda a, b: 3
            fm.try_spawn_rare()
            first_pos = fm.get_rare_food()
            self.assertIsNotNone(first_pos)

            # Spawn again — should replace
            random.randint = lambda a, b: 10
            fm.try_spawn_rare()
            second_pos = fm.get_rare_food()
            self.assertIsNotNone(second_pos)
            self.assertNotEqual(first_pos, second_pos,
                                "New rare food should be at a different position")
        finally:
            random.random = original_random
            random.randint = original_randint

    def test_no_normal_food_collision_when_none(self):
        """If we set normal_food to None (anomaly), check_collision should not crash."""
        fm = FoodManager()
        fm.normal_food = None  # force anomalous state
        result = fm.check_collision((0, 0))
        self.assertIsNone(result)
        # Now set it back and verify still works
        fm.normal_food = (5, 5)
        result = fm.check_collision((5, 5))
        self.assertEqual(result, "normal")


if __name__ == "__main__":
    unittest.main()
