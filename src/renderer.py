"""
Renderer — draws all game visuals: background, grid border, snake, food, HUD, overlays.
"""
import math
import pygame
from src import config
from src.config import (
    CELL_SIZE, GRID_WIDTH, GRID_HEIGHT,
    SNAKE_BODY_COLOR, SNAKE_HEAD_COLOR, SNAKE_CORNER_RADIUS,
    FOOD_NORMAL_COLOR, FOOD_RARE_COLOR,
    BG_COLOR, WALL_COLOR, TEXT_COLOR, ACCENT_COLOR, DIM_TEXT_COLOR,
    OVERLAY_ALPHA,
    DIFFICULTY,
)


class Renderer:
    def __init__(self, screen):
        self.screen = screen
        self._font_small = None
        self._font_medium = None
        self._font_large = None
        self._init_fonts()

    def _init_fonts(self):
        """Attempt to load a CJK-friendly font; fall back to system default."""
        font_candidates = [
            "simhei", "microsoftyahei", "msgothic", "notosanscjk",
            "arial", None  # None = pygame default
        ]
        for name in font_candidates:
            try:
                self._font_small = pygame.font.SysFont(name, 20)
                self._font_medium = pygame.font.SysFont(name, 36)
                self._font_large = pygame.font.SysFont(name, 72)
                return
            except Exception:
                continue

    # ================================================================
    #  Coordinate Helpers
    # ================================================================

    def _grid_to_pixel(self, gx, gy):
        """Convert grid coordinates to pixel top-left corner."""
        px = config.GRID_OFFSET_X + gx * CELL_SIZE
        py = config.GRID_OFFSET_Y + gy * CELL_SIZE
        return px, py

    def _grid_rect(self, gx, gy):
        """Return a pygame.Rect for a grid cell."""
        px, py = self._grid_to_pixel(gx, gy)
        return pygame.Rect(px, py, CELL_SIZE, CELL_SIZE)

    # ================================================================
    #  Drawing Primitives
    # ================================================================

    def _draw_rounded_rect(self, rect, color, radius):
        """Draw a filled rounded rectangle."""
        pygame.draw.rect(self.screen, color, rect, border_radius=radius)

    def _draw_circle_in_cell(self, gx, gy, color, padding=2):
        """Draw a filled circle centered in a grid cell."""
        px, py = self._grid_to_pixel(gx, gy)
        center = (px + CELL_SIZE // 2, py + CELL_SIZE // 2)
        radius = CELL_SIZE // 2 - padding
        pygame.draw.circle(self.screen, color, center, radius)

    def _draw_diamond_in_cell(self, gx, gy, color, padding=2):
        """Draw a diamond shape centered in a grid cell."""
        px, py = self._grid_to_pixel(gx, gy)
        cx = px + CELL_SIZE // 2
        cy = py + CELL_SIZE // 2
        r = CELL_SIZE // 2 - padding
        points = [(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)]
        pygame.draw.polygon(self.screen, color, points)

    # ================================================================
    #  Main Game Render
    # ================================================================

    def draw_game(self, snake, food_manager, score, difficulty_key):
        self._draw_border()
        self._draw_food(food_manager)
        self._draw_snake(snake)
        self._draw_hud(score, difficulty_key)

    # --- Border ---

    def _draw_border(self):
        """Draw the wall rectangle framing the game area."""
        left = config.GRID_OFFSET_X - 2
        top = config.GRID_OFFSET_Y - 2
        width = GRID_WIDTH * CELL_SIZE + 4
        height = GRID_HEIGHT * CELL_SIZE + 4
        pygame.draw.rect(self.screen, WALL_COLOR,
                         (left, top, width, height), width=2)

    # --- Snake ---

    def _draw_snake(self, snake):
        body = snake.get_body()
        for i, (gx, gy) in enumerate(body):
            rect = self._grid_rect(gx, gy)
            if i == 0:
                color = SNAKE_HEAD_COLOR
            else:
                color = SNAKE_BODY_COLOR
            self._draw_rounded_rect(rect, color, SNAKE_CORNER_RADIUS)

    # --- Food ---

    def _draw_food(self, food_manager):
        # Normal food — red circle
        nf = food_manager.get_normal_food()
        if nf is not None:
            self._draw_circle_in_cell(nf[0], nf[1], FOOD_NORMAL_COLOR)

        # Rare food — gold diamond with flashing
        rf = food_manager.get_rare_food()
        if rf is not None:
            fraction = food_manager.get_rare_timer_fraction()
            # Flash faster when about to expire
            if fraction < 0.25:
                visible = (math.sin(pygame.time.get_ticks() * 0.02) > 0)
            else:
                visible = (math.sin(pygame.time.get_ticks() * 0.006) > -0.3)
            if visible:
                self._draw_diamond_in_cell(rf[0], rf[1], FOOD_RARE_COLOR)

    # --- HUD ---

    def _draw_hud(self, score, difficulty_key):
        """Draw score and difficulty label top-left of the game area."""
        diff_name = DIFFICULTY[difficulty_key]["name"]
        score_text = f"分数: {score}"
        diff_text = f"难度: {diff_name}"

        x = config.GRID_OFFSET_X + 8
        y = config.GRID_OFFSET_Y - 30

        score_surf = self._font_small.render(score_text, True, TEXT_COLOR)
        diff_surf = self._font_small.render(diff_text, True, DIM_TEXT_COLOR)
        self.screen.blit(score_surf, (x, y))
        self.screen.blit(diff_surf, (x + score_surf.get_width() + 20, y))

    # ================================================================
    #  Overlays
    # ================================================================

    def draw_pause_overlay(self):
        """Semi-transparent overlay with pause message."""
        self._draw_overlay_bg()
        text = self._font_large.render("已暂停", True, TEXT_COLOR)
        sub = self._font_small.render("按 P 继续  |  按 R 重新开始  |  按 Esc 退出", True, DIM_TEXT_COLOR)
        self._center_blit(text, sub)

    def draw_gameover_overlay(self, score, highscore, is_new_record):
        """Game over overlay with score and optional new record banner."""
        self._draw_overlay_bg()

        score_text = self._font_large.render(f"得分: {score}", True, TEXT_COLOR)

        if is_new_record:
            record_text = self._font_medium.render("🎉 新纪录！", True, ACCENT_COLOR)
        else:
            record_text = self._font_medium.render(
                f"最高分: {highscore['score']}", True, DIM_TEXT_COLOR
            )

        hint = self._font_small.render("按 R 重新开始  |  按 Esc 返回菜单", True, DIM_TEXT_COLOR)
        self._center_blit(score_text, record_text, hint)

    # --- Helpers ---

    def _draw_overlay_bg(self):
        """Full-screen semi-transparent dark overlay."""
        overlay = pygame.Surface(self.screen.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, OVERLAY_ALPHA))
        self.screen.blit(overlay, (0, 0))

    def _center_blit(self, *surfaces):
        """Blit one or more surfaces stacked vertically in screen center."""
        screen_w = self.screen.get_width()
        screen_h = self.screen.get_height()
        total_h = sum(s.get_height() for s in surfaces) + (len(surfaces) - 1) * 15
        y = (screen_h - total_h) // 2

        for surf in surfaces:
            x = (screen_w - surf.get_width()) // 2
            self.screen.blit(surf, (x, y))
            y += surf.get_height() + 15
