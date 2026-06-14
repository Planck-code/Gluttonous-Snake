"""
Integration tests for Game class — state machine, game lifecycle, input handling.

These tests run with a minimal pygame Surface (not fullscreen) to test the game
logic without requiring a display.
"""
import os
import sys
import json
import tempfile
import unittest
from unittest.mock import patch

# Suppress IME before pygame import (mirrors main.py)
os.environ["SDL_IME_SHOW_UI"] = "0"

import pygame
import src.config as cfg
from src.config import (
    STATE_MENU, STATE_PLAYING, STATE_PAUSED, STATE_GAMEOVER,
    STATE_SETTINGS, STATE_DIFFICULTY, STATE_CONTROLS, STATE_HIGHSCORE,
    GRID_WIDTH, GRID_HEIGHT, CELL_SIZE,
)


class IntegrationTestBase(unittest.TestCase):
    """Base class that sets up a minimal pygame environment for testing."""

    @classmethod
    def setUpClass(cls):
        pygame.init()
        # Use a small window for testing (not fullscreen)
        cls.temp_dir = tempfile.mkdtemp(prefix="snake_integration_")
        cfg.APP_DATA_DIR = cls.temp_dir
        # Set grid offsets for test window
        cfg.GRID_OFFSET_X = 10
        cfg.GRID_OFFSET_Y = 40
        # Patch pygame.display.flip so we don't need a real display
        cls._flip_patcher = patch("pygame.display.flip")
        cls._flip_patcher.start()

    @classmethod
    def tearDownClass(cls):
        cls._flip_patcher.stop()
        pygame.quit()
        import shutil
        shutil.rmtree(cls.temp_dir, ignore_errors=True)

    def setUp(self):
        # Create a small screen surface for testing
        self.screen = pygame.Surface((800, 640))
        # Reset config state
        cfg.APP_DATA_DIR = self.temp_dir
        # Clean any test files
        for fname in [cfg.SETTINGS_FILE, cfg.HIGHSCORE_FILE]:
            path = os.path.join(self.temp_dir, fname)
            if os.path.exists(path):
                os.remove(path)

    def _simulate_keydown(self, game, key):
        """Push a KEYDOWN event into pygame's event queue."""
        event = pygame.event.Event(pygame.KEYDOWN, key=key)
        pygame.event.post(event)

    def _pump_game(self, game, frames=1):
        """Advance the game by N frames (handles events + update + render)."""
        for _ in range(frames):
            game.clock.tick(cfg.FPS)
            game._handle_events()
            game._update(16)  # simulate ~60fps frame time
            game._render()


class TestGameInitialization(IntegrationTestBase):
    """Tests for Game object creation and initial state."""

    def test_game_starts_in_menu_state(self):
        from src.game import Game
        game = Game(self.screen)
        self.assertEqual(game.state, STATE_MENU)
        self.assertTrue(game.running)  # running is set True in __init__

    def test_game_has_default_difficulty(self):
        from src.game import Game
        game = Game(self.screen)
        self.assertEqual(game.difficulty, "normal")

    def test_game_creates_subsystems(self):
        from src.game import Game
        game = Game(self.screen)
        self.assertIsNotNone(game.renderer)
        self.assertIsNotNone(game.menu)
        self.assertIsNotNone(game.audio)
        self.assertIsNotNone(game.score_manager)

    def test_initial_score_is_zero(self):
        from src.game import Game
        game = Game(self.screen)
        self.assertEqual(game.current_score, 0)

    def test_snake_is_none_before_game_start(self):
        from src.game import Game
        game = Game(self.screen)
        self.assertIsNone(game.snake)
        self.assertIsNone(game.food_manager)


class TestGameStateTransitions(IntegrationTestBase):
    """Tests for game state machine transitions."""

    def test_start_game_transitions_to_playing(self):
        from src.game import Game
        game = Game(self.screen)
        game._start_game()
        self.assertEqual(game.state, STATE_PLAYING)

    def test_start_game_creates_snake(self):
        from src.game import Game
        game = Game(self.screen)
        game._start_game()
        self.assertIsNotNone(game.snake)
        self.assertEqual(game.snake.length(), cfg.SNAKE_INITIAL_LENGTH)

    def test_start_game_creates_food_manager(self):
        from src.game import Game
        game = Game(self.screen)
        game._start_game()
        self.assertIsNotNone(game.food_manager)
        self.assertIsNotNone(game.food_manager.get_normal_food())

    def test_start_game_resets_score(self):
        from src.game import Game
        game = Game(self.screen)
        game.current_score = 999
        game._start_game()
        self.assertEqual(game.current_score, 0)

    def test_start_game_resets_move_timer(self):
        from src.game import Game
        game = Game(self.screen)
        game.move_timer = 500
        game._start_game()
        self.assertEqual(game.move_timer, 0)

    def test_pause_during_playing(self):
        from src.game import Game
        game = Game(self.screen)
        game._start_game()
        self._simulate_keydown(game, pygame.K_p)
        self._pump_game(game)
        self.assertEqual(game.state, STATE_PAUSED)

    def test_unpause_returns_to_playing(self):
        from src.game import Game
        game = Game(self.screen)
        game._start_game()
        # Pause
        self._simulate_keydown(game, pygame.K_p)
        self._pump_game(game)
        self.assertEqual(game.state, STATE_PAUSED)
        # Unpause
        self._simulate_keydown(game, pygame.K_p)
        self._pump_game(game)
        self.assertEqual(game.state, STATE_PLAYING)

    def test_restart_during_playing(self):
        from src.game import Game
        game = Game(self.screen)
        game._start_game()
        # Change the score
        game.current_score = 500
        # Press R to restart
        self._simulate_keydown(game, pygame.K_r)
        self._pump_game(game)
        self.assertEqual(game.state, STATE_PLAYING)
        self.assertEqual(game.current_score, 0)

    def test_restart_during_paused(self):
        from src.game import Game
        game = Game(self.screen)
        game._start_game()
        game.state = STATE_PAUSED
        game.current_score = 300
        self._simulate_keydown(game, pygame.K_r)
        self._pump_game(game)
        self.assertEqual(game.state, STATE_PLAYING)
        self.assertEqual(game.current_score, 0)

    def test_restart_during_gameover(self):
        from src.game import Game
        game = Game(self.screen)
        game._start_game()
        game.state = STATE_GAMEOVER
        self._simulate_keydown(game, pygame.K_r)
        self._pump_game(game)
        self.assertEqual(game.state, STATE_PLAYING)

    def test_escape_from_playing_goes_to_menu(self):
        from src.game import Game
        game = Game(self.screen)
        game._start_game()
        self._simulate_keydown(game, pygame.K_ESCAPE)
        self._pump_game(game)
        self.assertEqual(game.state, STATE_MENU)

    def test_escape_from_paused_goes_to_menu(self):
        from src.game import Game
        game = Game(self.screen)
        game._start_game()
        game.state = STATE_PAUSED
        self._simulate_keydown(game, pygame.K_ESCAPE)
        self._pump_game(game)
        self.assertEqual(game.state, STATE_MENU)

    def test_escape_from_menu_quits(self):
        from src.game import Game
        game = Game(self.screen)
        game.state = STATE_MENU
        self._simulate_keydown(game, pygame.K_ESCAPE)
        self._pump_game(game)
        self.assertFalse(game.running)

    def test_escape_from_gameover_goes_to_menu(self):
        from src.game import Game
        game = Game(self.screen)
        game._start_game()
        game.state = STATE_GAMEOVER
        self._simulate_keydown(game, pygame.K_ESCAPE)
        self._pump_game(game)
        self.assertEqual(game.state, STATE_MENU)


class TestGameMovement(IntegrationTestBase):
    """Integration tests for snake movement during gameplay."""

    def test_snake_moves_right_by_default(self):
        from src.game import Game
        game = Game(self.screen)
        game._start_game()
        head_before = game.snake.get_head()
        # Simulate enough time for one game tick (normal = 130ms)
        game.move_timer = 130
        game._update(0)
        head_after = game.snake.get_head()
        self.assertEqual(head_after, (head_before[0] + 1, head_before[1]))

    def test_direction_change_via_input(self):
        from src.game import Game
        game = Game(self.screen)
        game._start_game()
        # Press UP
        self._simulate_keydown(game, pygame.K_UP)
        self._pump_game(game)
        # After handling events, snake.next_direction should be UP
        self.assertEqual(game.snake.next_direction, (0, -1))

    def test_direction_change_down(self):
        from src.game import Game
        game = Game(self.screen)
        game._start_game()
        self._simulate_keydown(game, pygame.K_DOWN)
        self._pump_game(game)
        self.assertEqual(game.snake.next_direction, (0, 1))

    def test_direction_change_left_rejected(self):
        """Snake starts moving RIGHT; LEFT should be blocked."""
        from src.game import Game
        game = Game(self.screen)
        game._start_game()
        self._simulate_keydown(game, pygame.K_LEFT)
        self._pump_game(game)
        self.assertEqual(game.snake.next_direction, (1, 0),
                         "LEFT should be rejected when moving RIGHT")

    def test_wall_collision_ends_game(self):
        from src.game import Game
        game = Game(self.screen)
        game._start_game()
        # Move snake to the right wall
        head_x = game.snake.get_head()[0]
        moves_needed = GRID_WIDTH - head_x
        for _ in range(moves_needed):
            game.move_timer = 130
            game._update(0)
        # One more move should trigger wall collision
        game.move_timer = 130
        game._update(0)
        self.assertEqual(game.state, STATE_GAMEOVER)


class TestGameFoodEating(IntegrationTestBase):
    """Integration tests for food collision and scoring."""

    def test_eating_normal_food_increases_score(self):
        from src.game import Game
        game = Game(self.screen)
        game._start_game()

        # Place normal food right in front of the snake's head
        head = game.snake.get_head()
        game.food_manager.normal_food = (head[0] + 1, head[1])

        initial_score = game.current_score

        # Advance one tick: snake moves onto food, eats it, grow() is called
        game.move_timer = 130
        game._update(0)

        # Score increases immediately upon eating
        self.assertGreater(game.current_score, initial_score,
                           "Score should increase after eating normal food")

        # Growth happens on the NEXT move (grow_pending is set)
        self.assertTrue(game.snake.grow_pending,
                        "grow_pending should be True after eating")

        # Advance second tick: snake grows (tail not removed)
        game.move_timer = 130
        game._update(0)

        self.assertEqual(game.snake.length(), 4,
                         "Snake should grow to length 4 after eating")

    def test_eating_rare_food_gives_more_points(self):
        from src.game import Game
        game = Game(self.screen)
        game._start_game()

        head = game.snake.get_head()
        game.food_manager.rare_food = (head[0] + 1, head[1])
        game.food_manager.rare_timer = 8000

        initial_score = game.current_score
        game.move_timer = 130
        game._update(0)

        score_gain = game.current_score - initial_score
        # Rare food base = 50 × multiplier (normal=1.5) = 75
        self.assertEqual(score_gain, int(50 * 1.5))

    def test_normal_foods_eaten_counter_increments(self):
        from src.game import Game
        game = Game(self.screen)
        game._start_game()

        head = game.snake.get_head()
        game.food_manager.normal_food = (head[0] + 1, head[1])

        game.move_timer = 130
        game._update(0)
        self.assertEqual(game.normal_foods_eaten, 1)

    def test_next_normal_food_spawns_after_eating(self):
        from src.game import Game
        game = Game(self.screen)
        game._start_game()

        head = game.snake.get_head()
        old_food = game.food_manager.get_normal_food()
        game.food_manager.normal_food = (head[0] + 1, head[1])

        game.move_timer = 130
        game._update(0)

        new_food = game.food_manager.get_normal_food()
        self.assertNotEqual(new_food, (head[0] + 1, head[1]),
                            "New normal food should spawn after old is eaten")


class TestGameDifficulty(IntegrationTestBase):
    """Integration tests for difficulty settings."""

    def test_difficulty_affects_move_interval(self):
        from src.game import Game
        game = Game(self.screen)
        game._start_game()

        # Default difficulty is "normal" → interval 130ms
        self.assertEqual(game._get_interval(), 130)

    def test_change_difficulty_changes_interval(self):
        from src.game import Game
        game = Game(self.screen)
        game._start_game()
        game.difficulty = "hard"
        self.assertEqual(game._get_interval(), 80)
        game.difficulty = "easy"
        self.assertEqual(game._get_interval(), 200)


class TestGameHighscore(IntegrationTestBase):
    """Integration tests for highscore tracking during gameplay."""

    def test_gameover_submits_score(self):
        from src.game import Game
        game = Game(self.screen)
        game._start_game()
        game.current_score = 5000
        game._end_game()
        self.assertEqual(game.state, STATE_GAMEOVER)

    def test_new_record_detected(self):
        from src.game import Game
        game = Game(self.screen)
        game._start_game()
        game.current_score = 99999
        game._end_game()
        self.assertTrue(game.is_new_record)

    def test_low_score_not_a_record(self):
        from src.game import Game
        game = Game(self.screen)
        # First set a highscore
        game.score_manager.submit_score(50000, "hard")
        # Save it
        from src.storage import save_highscore
        save_highscore(game.score_manager.get_highscore())

        game._start_game()
        game.current_score = 100  # low score
        game._end_game()
        self.assertFalse(game.is_new_record)


class TestGameRenderer(IntegrationTestBase):
    """Integration tests for rendering — smoke tests that rendering doesn't crash."""

    def test_render_menu_does_not_crash(self):
        from src.game import Game
        game = Game(self.screen)
        game.state = STATE_MENU
        game._render()  # should not raise

    def test_render_playing_does_not_crash(self):
        from src.game import Game
        game = Game(self.screen)
        game._start_game()
        game._render()  # should not raise

    def test_render_paused_does_not_crash(self):
        from src.game import Game
        game = Game(self.screen)
        game._start_game()
        game.state = STATE_PAUSED
        game._render()  # should not raise

    def test_render_gameover_does_not_crash(self):
        from src.game import Game
        game = Game(self.screen)
        game._start_game()
        game.state = STATE_GAMEOVER
        game.current_score = 100
        game._render()  # should not raise

    def test_render_difficulty_screen_does_not_crash(self):
        from src.game import Game
        game = Game(self.screen)
        game.state = STATE_DIFFICULTY
        game.menu.enter_difficulty("normal")
        game._render()  # should not raise

    def test_render_settings_screen_does_not_crash(self):
        from src.game import Game
        game = Game(self.screen)
        game.state = STATE_SETTINGS
        game.menu.enter_settings(game.settings)
        game._render()  # should not raise

    def test_render_controls_screen_does_not_crash(self):
        from src.game import Game
        game = Game(self.screen)
        game.state = STATE_CONTROLS
        game._render()  # should not raise

    def test_render_highscore_screen_does_not_crash(self):
        from src.game import Game
        game = Game(self.screen)
        game.state = STATE_HIGHSCORE
        game.menu.enter_highscore({"score": 100, "date": "2026-06-14", "difficulty": "normal"})
        game._render()  # should not raise


class TestGameSubmenuNavigation(IntegrationTestBase):
    """Integration tests for sub-menu navigation."""

    def test_navigate_to_difficulty_menu(self):
        from src.game import Game
        game = Game(self.screen)
        game.state = STATE_MENU
        # Simulate selecting "选择难度" (second item, index 1)
        game.menu._selected_index = 1
        self._simulate_keydown(game, pygame.K_RETURN)
        self._pump_game(game)
        self.assertEqual(game.state, STATE_DIFFICULTY)

    def test_navigate_to_highscore_menu(self):
        from src.game import Game
        game = Game(self.screen)
        game.state = STATE_MENU
        game.menu._selected_index = 2  # "最高分"
        self._simulate_keydown(game, pygame.K_RETURN)
        self._pump_game(game)
        self.assertEqual(game.state, STATE_HIGHSCORE)

    def test_navigate_to_controls_menu(self):
        from src.game import Game
        game = Game(self.screen)
        game.state = STATE_MENU
        game.menu._selected_index = 3  # "操作说明"
        self._simulate_keydown(game, pygame.K_RETURN)
        self._pump_game(game)
        self.assertEqual(game.state, STATE_CONTROLS)

    def test_navigate_to_settings_menu(self):
        from src.game import Game
        game = Game(self.screen)
        game.state = STATE_MENU
        game.menu._selected_index = 4  # "设置"
        self._simulate_keydown(game, pygame.K_RETURN)
        self._pump_game(game)
        self.assertEqual(game.state, STATE_SETTINGS)

    def test_quit_from_menu(self):
        from src.game import Game
        game = Game(self.screen)
        game.state = STATE_MENU
        game.menu._selected_index = 5  # "退出游戏"
        self._simulate_keydown(game, pygame.K_RETURN)
        self._pump_game(game)
        self.assertFalse(game.running)

    def test_escape_from_submenu_returns_to_menu(self):
        from src.game import Game
        game = Game(self.screen)
        game.state = STATE_CONTROLS
        self._simulate_keydown(game, pygame.K_ESCAPE)
        self._pump_game(game)
        self.assertEqual(game.state, STATE_MENU)


if __name__ == "__main__":
    unittest.main()
