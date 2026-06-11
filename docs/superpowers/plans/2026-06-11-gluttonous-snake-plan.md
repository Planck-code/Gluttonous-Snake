# 贪吃蛇游戏 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 构建 Windows 桌面贪吃蛇游戏（Python + Pygame），经典围栏模式，扁平化 2D 视觉。

**Architecture:** 模块化结构，game.py 作为状态机管理 5 个游戏状态，各功能模块独立文件，通过 game.py 调度。renderer.py 集中处理所有绘制。storage.py 负责 JSON 持久化。

**Tech Stack:** Python 3.11+, Pygame, pyinstaller (打包)

---

## Phase S1: 骨架搭建

### Task 1: 配置文件与项目骨架

**Files:**
- Create: `src/__init__.py`
- Create: `src/config.py`
- Create: `main.py`

- [ ] **Step 1: 创建 src 包**

```python
# src/__init__.py
# Empty init file
```

- [ ] **Step 2: 编写 config.py 常量**

```python
# src/config.py
# Window
SCREEN_WIDTH = 0  # 0 = current display width (fullscreen)
SCREEN_HEIGHT = 0  # 0 = current display height (fullscreen)

# Grid
CELL_SIZE = 20
GRID_WIDTH = 40
GRID_HEIGHT = 30
GRID_OFFSET_X = 0  # calculated at runtime for centering
GRID_OFFSET_Y = 0

# Difficulty presets: (move_interval_ms, score_multiplier)
DIFFICULTY = {
    "easy":    {"name": "简单", "interval": 200, "multiplier": 1.0},
    "normal":  {"name": "普通", "interval": 130, "multiplier": 1.5},
    "hard":    {"name": "困难", "interval": 80,  "multiplier": 2.0},
}

# Snake
SNAKE_INITIAL_LENGTH = 3
SNAKE_BODY_COLOR = (34, 139, 34)    # Forest Green
SNAKE_HEAD_COLOR = (0, 255, 0)      # Lime Green
SNAKE_CORNER_RADIUS = 4

# Food
FOOD_NORMAL_COLOR = (220, 50, 50)   # Red
FOOD_RARE_COLOR = (255, 215, 0)     # Gold
FOOD_NORMAL_SCORE = 10
FOOD_RARE_SCORE = 50
FOOD_RARE_TRIGGER = 5               # every N normal foods eaten, chance to spawn rare
FOOD_RARE_LIFETIME_MS = 8000        # disappear after 8 seconds

# Colors
BG_COLOR = (15, 15, 25)             # Dark navy background
WALL_COLOR = (60, 60, 80)           # Border color
TEXT_COLOR = (255, 255, 255)        # White
ACCENT_COLOR = (255, 215, 0)        # Gold accent
OVERLAY_COLOR = (0, 0, 0, 180)      # Semi-transparent overlay

# Game states
STATE_MENU = "menu"
STATE_PLAYING = "playing"
STATE_PAUSED = "paused"
STATE_GAMEOVER = "gameover"
STATE_SETTINGS = "settings"
STATE_DIFFICULTY = "difficulty"
STATE_CONTROLS = "controls"
STATE_HIGHSCORE = "highscore"

# Storage
APP_DATA_DIR = None  # resolved at runtime
SETTINGS_FILE = "settings.json"
HIGHSCORE_FILE = "highscore.json"
```

- [ ] **Step 3: 编写 main.py 入口**

```python
# main.py
import sys
import os
import pygame
from src.game import Game


def main():
    pygame.init()
    # Get display info for fullscreen
    info = pygame.display.Info()
    from src.config import CELL_SIZE, GRID_WIDTH, GRID_HEIGHT
    import src.config as cfg

    # Calculate grid area centered on screen
    grid_pixel_w = GRID_WIDTH * CELL_SIZE
    grid_pixel_h = GRID_HEIGHT * CELL_SIZE
    cfg.GRID_OFFSET_X = (info.current_w - grid_pixel_w) // 2
    cfg.GRID_OFFSET_Y = (info.current_h - grid_pixel_h) // 2

    screen = pygame.display.set_mode((info.current_w, info.current_h), pygame.FULLSCREEN)
    pygame.display.set_caption("贪吃蛇 - Gluttonous Snake")

    # Resolve app data path
    cfg.APP_DATA_DIR = os.path.join(os.getenv("APPDATA"), "GluttonousSnake")
    os.makedirs(cfg.APP_DATA_DIR, exist_ok=True)

    game = Game(screen)
    game.run()


if __name__ == "__main__":
    main()
```

