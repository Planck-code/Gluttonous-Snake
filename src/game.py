"""
Game state machine — manages the main loop and transitions between states.
"""
import sys
import pygame
from src.config import (
    FPS,
    STATE_MENU, STATE_PLAYING, STATE_PAUSED, STATE_GAMEOVER,
    STATE_SETTINGS, STATE_DIFFICULTY, STATE_CONTROLS, STATE_HIGHSCORE,
    DEFAULT_DIFFICULTY, DIFFICULTY,
    BG_COLOR,
)
from src.snake import Snake
from src.food import FoodManager
from src.renderer import Renderer
from src.menu import Menu
from src.score import ScoreManager
from src.storage import load_settings, save_settings, load_highscore, save_highscore
from src.audio import AudioManager


class Game:
    def __init__(self, screen):
        self.screen = screen
        self.clock = pygame.time.Clock()
        self.running = True

        # --- Load persisted data ---
        self.settings = load_settings()
        self.highscore_data = load_highscore()

        # --- Core subsystems ---
        self.difficulty = self.settings.get("last_difficulty", DEFAULT_DIFFICULTY)
        self.renderer = Renderer(screen)
        self.menu = Menu(screen)
        self.audio = AudioManager(self.settings)
        self.score_manager = ScoreManager(self.highscore_data)

        # --- Game objects (recreated each round) ---
        self.snake = None
        self.food_manager = None
        self.current_score = 0
        self.is_new_record = False
        self.move_timer = 0
        self.normal_foods_eaten = 0  # counter for rare food trigger

        # --- State ---
        self.state = STATE_MENU
        self.last_state = None  # for returning from sub-menus

    # ================================================================
    #  Main Loop
    # ================================================================

    def run(self):
        while self.running:
            dt = self.clock.tick(FPS)  # milliseconds since last frame

            self._handle_events()
            self._update(dt)
            self._render()

        self._shutdown()

    # ================================================================
    #  Event Handling
    # ================================================================

    def _handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                return

            if event.type == pygame.KEYDOWN:
                self._handle_keydown(event.key)

    def _handle_keydown(self, key):
        # --- Global hotkeys ---
        if key == pygame.K_ESCAPE:
            self._on_escape()
            return

        # --- State-specific ---
        if self.state == STATE_MENU:
            self._handle_menu_input(key)
        elif self.state == STATE_PLAYING:
            self._handle_playing_input(key)
        elif self.state == STATE_PAUSED:
            self._handle_paused_input(key)
        elif self.state == STATE_GAMEOVER:
            self._handle_gameover_input(key)
        elif self.state in (STATE_SETTINGS, STATE_DIFFICULTY,
                            STATE_CONTROLS, STATE_HIGHSCORE):
            self._handle_submenu_input(key)

    def _on_escape(self):
        """Esc key behavior depends on current state."""
        if self.state == STATE_PLAYING:
            self.audio.play("click")
            self.state = STATE_MENU
        elif self.state == STATE_PAUSED:
            self.audio.play("click")
            self.state = STATE_MENU
        elif self.state == STATE_GAMEOVER:
            self.audio.play("click")
            self.state = STATE_MENU
        elif self.state in (STATE_SETTINGS, STATE_DIFFICULTY,
                            STATE_CONTROLS, STATE_HIGHSCORE):
            self.audio.play("click")
            self.state = STATE_MENU
        elif self.state == STATE_MENU:
            self.audio.play("click")
            self.running = False

    # ================================================================
    #  Input Handlers by State
    # ================================================================

    def _handle_menu_input(self, key):
        choice = self.menu.handle_input(key)
        if choice == "start":
            self.audio.play("click")
            self._start_game()
        elif choice == "difficulty":
            self.audio.play("click")
            self.last_state = STATE_MENU
            self.state = STATE_DIFFICULTY
            self.menu.enter_difficulty(self.difficulty)
        elif choice == "highscore":
            self.audio.play("click")
            self.last_state = STATE_MENU
            self.state = STATE_HIGHSCORE
            self.menu.enter_highscore(self.score_manager.get_highscore())
        elif choice == "controls":
            self.audio.play("click")
            self.last_state = STATE_MENU
            self.state = STATE_CONTROLS
        elif choice == "settings":
            self.audio.play("click")
            self.last_state = STATE_MENU
            self.state = STATE_SETTINGS
            self.menu.enter_settings(self.settings)
        elif choice == "quit":
            self.audio.play("click")
            self.running = False

    def _handle_playing_input(self, key):
        if key == pygame.K_UP:
            self.snake.set_direction((0, -1))
        elif key == pygame.K_DOWN:
            self.snake.set_direction((0, 1))
        elif key == pygame.K_LEFT:
            self.snake.set_direction((-1, 0))
        elif key == pygame.K_RIGHT:
            self.snake.set_direction((1, 0))
        elif key == pygame.K_p:
            self.audio.play("click")
            self.state = STATE_PAUSED
        elif key == pygame.K_r:
            self.audio.play("click")
            self._start_game()

    def _handle_paused_input(self, key):
        if key == pygame.K_p:
            self.audio.play("click")
            self.state = STATE_PLAYING
        elif key == pygame.K_r:
            self.audio.play("click")
            self._start_game()

    def _handle_gameover_input(self, key):
        if key == pygame.K_r:
            self.audio.play("click")
            self._start_game()

    def _handle_submenu_input(self, key):
        if self.state == STATE_DIFFICULTY:
            result = self.menu.handle_difficulty_input(key)
            if result:
                self.difficulty = result
                self.settings["last_difficulty"] = result
                save_settings(self.settings)
                self.state = STATE_MENU
            elif key == pygame.K_ESCAPE:
                self.state = STATE_MENU

        elif self.state == STATE_SETTINGS:
            changed = self.menu.handle_settings_input(key, self.settings)
            if changed:
                self.audio.apply_settings(self.settings)
                save_settings(self.settings)
            if key == pygame.K_ESCAPE:
                self.state = STATE_MENU
            elif changed == "back":
                self.state = STATE_MENU

        elif self.state in (STATE_CONTROLS, STATE_HIGHSCORE):
            # Any key returns to menu
            if key not in (pygame.K_ESCAPE,):  # Esc already handled globally
                pass  # stay on page, back via global Esc

    # ================================================================
    #  Game Lifecycle
    # ================================================================

    def _start_game(self):
        """Initialize a fresh game round."""
        self.snake = Snake()
        self.food_manager = FoodManager()
        self.current_score = 0
        self.is_new_record = False
        self.move_timer = 0
        self.normal_foods_eaten = 0
        self.state = STATE_PLAYING
        self.audio.play("click")

    def _end_game(self):
        """Handle game over — check highscore and persist."""
        self.state = STATE_GAMEOVER
        self.is_new_record = self.score_manager.submit_score(
            self.current_score, self.difficulty
        )
        if self.is_new_record:
            save_highscore(self.score_manager.get_highscore())
            self.audio.play("new_record")
        else:
            self.audio.play("death")

    # ================================================================
    #  Update (per-frame logic)
    # ================================================================

    def _update(self, dt):
        if self.state != STATE_PLAYING:
            return

        interval = self._get_interval()
        self.move_timer += dt

        if self.move_timer >= interval:
            self.move_timer -= interval
            self._game_tick()

    def _game_tick(self):
        """Advance the game world by one step."""
        # Move snake
        self.snake.move()

        # Check wall collision
        if self.snake.collides_with_wall():
            self._end_game()
            return

        # Check self collision
        if self.snake.collides_with_self():
            self._end_game()
            return

        # Check food collision
        head = self.snake.get_head()
        food_eaten = self.food_manager.check_collision(head)

        if food_eaten:
            if food_eaten == "normal":
                self.snake.grow()
                base_score = self.food_manager.normal_food_score()
                self.current_score += self.score_manager.calc_score(
                    base_score, self.difficulty
                )
                self.normal_foods_eaten += 1
                self.audio.play("eat")

                # Maybe spawn rare food
                if self.normal_foods_eaten % 5 == 0:
                    self.food_manager.try_spawn_rare()

            elif food_eaten == "rare":
                self.snake.grow()
                base_score = self.food_manager.rare_food_score()
                self.current_score += self.score_manager.calc_score(
                    base_score, self.difficulty
                )
                self.audio.play("eat_rare")

        # Update rare food lifetime
        self.food_manager.update_rare_timer(self._get_interval())

    def _get_interval(self):
        return DIFFICULTY[self.difficulty]["interval"]

    # ================================================================
    #  Render
    # ================================================================

    def _render(self):
        self.screen.fill(BG_COLOR)

        if self.state == STATE_MENU:
            self.menu.draw_main()
        elif self.state == STATE_PLAYING:
            self.renderer.draw_game(
                self.snake, self.food_manager,
                self.current_score, self.difficulty
            )
        elif self.state == STATE_PAUSED:
            self.renderer.draw_game(
                self.snake, self.food_manager,
                self.current_score, self.difficulty
            )
            self.renderer.draw_pause_overlay()
        elif self.state == STATE_GAMEOVER:
            self.renderer.draw_game(
                self.snake, self.food_manager,
                self.current_score, self.difficulty
            )
            self.renderer.draw_gameover_overlay(
                self.current_score, self.score_manager.get_highscore(),
                self.is_new_record
            )
        elif self.state == STATE_DIFFICULTY:
            self.menu.draw_difficulty()
        elif self.state == STATE_SETTINGS:
            self.menu.draw_settings(self.settings)
        elif self.state == STATE_CONTROLS:
            self.menu.draw_controls()
        elif self.state == STATE_HIGHSCORE:
            self.menu.draw_highscore()

        pygame.display.flip()

    # ================================================================
    #  Shutdown
    # ================================================================

    def _shutdown(self):
        pygame.quit()
        sys.exit()
