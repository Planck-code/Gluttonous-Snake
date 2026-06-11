"""
Gluttonous Snake — entry point.
Initializes Pygame, sets up fullscreen window, and launches the game loop.
"""
import sys
import os

# Disable IME before pygame init — this game doesn't need text input,
# and IME intercepts letter keys (R, P, etc.) on Windows.
os.environ["SDL_IME_SHOW_UI"] = "0"

import pygame
from src.game import Game
import src.config as cfg


def main():
    pygame.init()
    # Stop all text input events so IME doesn't swallow key presses
    pygame.key.stop_text_input()

    # --- Determine screen layout ---
    info = pygame.display.Info()
    grid_pixel_w = cfg.GRID_WIDTH * cfg.CELL_SIZE
    grid_pixel_h = cfg.GRID_HEIGHT * cfg.CELL_SIZE
    cfg.GRID_OFFSET_X = (info.current_w - grid_pixel_w) // 2
    cfg.GRID_OFFSET_Y = (info.current_h - grid_pixel_h) // 2

    screen = pygame.display.set_mode((info.current_w, info.current_h), pygame.FULLSCREEN)
    pygame.display.set_caption("贪吃蛇 — Gluttonous Snake")

    # --- Resolve app data directory ---
    cfg.APP_DATA_DIR = os.path.join(os.getenv("APPDATA"), "GluttonousSnake")
    os.makedirs(cfg.APP_DATA_DIR, exist_ok=True)

    # --- Launch ---
    game = Game(screen)
    game.run()


if __name__ == "__main__":
    main()
