"""
All game constants and configuration in one place.
"""

# --- Window & Grid ---
CELL_SIZE = 20
GRID_WIDTH = 40
GRID_HEIGHT = 30
GRID_OFFSET_X = 0  # calculated at runtime for centering on screen
GRID_OFFSET_Y = 0

# --- Difficulty presets ---
# (move_interval_ms, score_multiplier, label)
DIFFICULTY = {
    "easy":   {"name": "简单", "interval": 200, "multiplier": 1.0},
    "normal": {"name": "普通", "interval": 130, "multiplier": 1.5},
    "hard":   {"name": "困难", "interval": 80,  "multiplier": 2.0},
}
DEFAULT_DIFFICULTY = "normal"

# --- Snake ---
SNAKE_INITIAL_LENGTH = 3
SNAKE_BODY_COLOR = (34, 139, 34)     # Forest Green
SNAKE_HEAD_COLOR = (0, 255, 0)       # Lime Green
SNAKE_CORNER_RADIUS = 4
DIR_UP = (0, -1)
DIR_DOWN = (0, 1)
DIR_LEFT = (-1, 0)
DIR_RIGHT = (1, 0)

# --- Food ---
FOOD_NORMAL_COLOR = (220, 50, 50)     # Red
FOOD_RARE_COLOR = (255, 215, 0)       # Gold
FOOD_NORMAL_SCORE = 10
FOOD_RARE_SCORE = 50
FOOD_RARE_TRIGGER_EVERY = 5           # chance to spawn rare every N normal foods
FOOD_RARE_SPAWN_CHANCE = 0.4          # 40% chance when trigger fires
FOOD_RARE_LIFETIME_MS = 8000          # disappear after 8 seconds

# --- Colors ---
BG_COLOR = (15, 15, 25)               # Dark navy
WALL_COLOR = (60, 60, 80)             # Border
TEXT_COLOR = (255, 255, 255)          # White
ACCENT_COLOR = (255, 215, 0)          # Gold
DIM_TEXT_COLOR = (150, 150, 160)      # Gray
OVERLAY_ALPHA = 180                   # Semi-transparent overlay

# --- Game States ---
STATE_MENU = "menu"
STATE_PLAYING = "playing"
STATE_PAUSED = "paused"
STATE_GAMEOVER = "gameover"
STATE_SETTINGS = "settings"
STATE_DIFFICULTY = "difficulty"
STATE_CONTROLS = "controls"
STATE_HIGHSCORE = "highscore"

# --- Storage ---
APP_DATA_DIR = None  # resolved at runtime to %APPDATA%/GluttonousSnake
SETTINGS_FILE = "settings.json"
HIGHSCORE_FILE = "highscore.json"

# --- Timing ---
FPS = 60  # rendering frames per second (game logic runs on its own tick)
