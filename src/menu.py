"""
Menu system — main menu, difficulty select, settings, highscore, controls.
"""
import pygame
from src.config import (
    TEXT_COLOR, ACCENT_COLOR, DIM_TEXT_COLOR, BG_COLOR,
    DIFFICULTY,
)


class Menu:
    MAIN_ITEMS = [
        ("start",      "开始游戏"),
        ("difficulty", "选择难度"),
        ("highscore",  "最高分"),
        ("controls",   "操作说明"),
        ("settings",   "设置"),
        ("quit",       "退出游戏"),
    ]

    def __init__(self, screen):
        self.screen = screen
        self._font_title = None
        self._font_item = None
        self._font_small = None
        self._font_large = None
        self._init_fonts()
        self._selected_index = 0
        self._difficulty_selection = None  # current difficulty key
        self._settings_cursor = 0           # 0=sound toggle, 1=volume bar
        self._settings_dirty = False

    def _init_fonts(self):
        font_candidates = [
            "simhei", "microsoftyahei", "msgothic", "notosanscjk",
            "arial", None
        ]
        for name in font_candidates:
            try:
                self._font_title = pygame.font.SysFont(name, 64, bold=True)
                self._font_item = pygame.font.SysFont(name, 36)
                self._font_small = pygame.font.SysFont(name, 22)
                self._font_large = pygame.font.SysFont(name, 72)
                return
            except Exception:
                continue

    def handle_input(self, key):
        """Handle main menu input. Returns the action key string or None."""
        if key == pygame.K_UP:
            self._selected_index = (self._selected_index - 1) % len(self.MAIN_ITEMS)
        elif key == pygame.K_DOWN:
            self._selected_index = (self._selected_index + 1) % len(self.MAIN_ITEMS)
        elif key in (pygame.K_RETURN, pygame.K_SPACE):
            return self.MAIN_ITEMS[self._selected_index][0]
        return None

    def draw_main(self):
        self._draw_centered_menu("🐍 贪吃蛇", self.MAIN_ITEMS, self._selected_index)

    # ================================================================
    #  Difficulty Select
    # ================================================================

    def enter_difficulty(self, current_key):
        self._difficulty_selection = current_key

    def handle_difficulty_input(self, key):
        """Handle difficulty menu input. Returns the chosen key or None."""
        keys = list(DIFFICULTY.keys())
        idx = keys.index(self._difficulty_selection)
        if key == pygame.K_UP:
            idx = (idx - 1) % len(keys)
            self._difficulty_selection = keys[idx]
        elif key == pygame.K_DOWN:
            idx = (idx + 1) % len(keys)
            self._difficulty_selection = keys[idx]
        elif key in (pygame.K_RETURN, pygame.K_SPACE):
            return self._difficulty_selection
        return None

    def draw_difficulty(self):
        keys = list(DIFFICULTY.keys())
        idx = keys.index(self._difficulty_selection)
        items = []
        for k in keys:
            d = DIFFICULTY[k]
            label = f"{d['name']}  (速度系数 ×{d['multiplier']})"
            items.append((k, label))
        self._draw_centered_menu("选择难度", items, idx)

    # ================================================================
    #  Highscore
    # ================================================================

    def enter_highscore(self, data):
        self._hs_data = data

    def draw_highscore(self):
        screen_w = self.screen.get_width()
        screen_h = self.screen.get_height()

        title = self._font_title.render("最高分", True, ACCENT_COLOR)
        if self._hs_data["score"] > 0:
            score_str = str(self._hs_data["score"])
            diff_name = DIFFICULTY.get(
                self._hs_data["difficulty"], {"name": "普通"}
            )["name"]
            score = self._font_large.render(score_str, True, TEXT_COLOR)
            detail = self._font_small.render(
                f"难度: {diff_name}  |  日期: {self._hs_data['date']}",
                True, DIM_TEXT_COLOR
            )
        else:
            score = self._font_item.render("暂无记录", True, DIM_TEXT_COLOR)
            detail = None

        back = self._font_small.render("按 Esc 返回", True, DIM_TEXT_COLOR)

        y = screen_h // 2 - 120
        self._blit_center(title, y)
        y += 80
        self._blit_center(score, y)
        if detail:
            y += 60
            self._blit_center(detail, y)
        y += 80
        self._blit_center(back, y)

    # ================================================================
    #  Controls / How to Play
    # ================================================================

    def draw_controls(self):
        title = "操作说明"
        lines = [
            "↑ ↓ ← →    —  控制蛇的移动方向",
            "P           —  暂停 / 继续",
            "R           —  重新开始",
            "Esc         —  返回主菜单 / 退出",
            "",
            "🐍 吃红色食物增长，吃金色稀有食物得更高分",
            "撞墙或撞到自己即游戏结束",
            "禁止直接掉头（如向右时不能立刻向左）",
            "",
            "按 Esc 返回",
        ]
        self._draw_text_page(title, lines)

    # ================================================================
    #  Settings
    # ================================================================

    def enter_settings(self, settings):
        self._settings_cursor = 0

    def handle_settings_input(self, key, settings):
        """Handle settings menu input. Returns True if settings changed."""
        if key in (pygame.K_UP, pygame.K_DOWN):
            self._settings_cursor = 1 - self._settings_cursor  # toggle 0↔1
        elif key == pygame.K_LEFT:
            if self._settings_cursor == 1:
                settings["volume"] = max(0.0, settings["volume"] - 0.1)
                return True
            elif self._settings_cursor == 0:
                settings["sound_enabled"] = not settings["sound_enabled"]
                return True
        elif key == pygame.K_RIGHT:
            if self._settings_cursor == 1:
                settings["volume"] = min(1.0, settings["volume"] + 0.1)
                return True
            elif self._settings_cursor == 0:
                settings["sound_enabled"] = not settings["sound_enabled"]
                return True
        elif key in (pygame.K_RETURN, pygame.K_SPACE):
            if self._settings_cursor == 0:
                settings["sound_enabled"] = not settings["sound_enabled"]
                return True
        return False

    def draw_settings(self, settings):
        screen_w = self.screen.get_width()
        screen_h = self.screen.get_height()

        title = self._font_title.render("设置", True, TEXT_COLOR)
        y = screen_h // 2 - 100
        self._blit_center(title, y)
        y += 80

        # Sound toggle line — show actual state
        sound_on = settings.get("sound_enabled", True)
        state_label = "开" if sound_on else "关"
        cursor_marker = "▶ " if self._settings_cursor == 0 else "   "
        sound_text = self._font_item.render(
            f"{cursor_marker}音效  [{state_label}]", True,
            ACCENT_COLOR if self._settings_cursor == 0 else TEXT_COLOR
        )
        self._blit_center(sound_text, y)
        y += 50

        # Volume line — show current volume as bar
        vol = settings.get("volume", 0.7)
        bar_len = 20
        filled = int(vol * bar_len)
        vol_bar = "█" * filled + "░" * (bar_len - filled)
        cursor_marker = "▶ " if self._settings_cursor == 1 else "   "
        vol_text = self._font_item.render(
            f"{cursor_marker}音量  {vol_bar}  {int(vol * 100)}%",
            True,
            ACCENT_COLOR if self._settings_cursor == 1 else TEXT_COLOR
        )
        self._blit_center(vol_text, y)
        y += 60

        back = self._font_small.render(
            "← → 调整  |  ↑ ↓ 切换选项  |  Esc 返回",
            True, DIM_TEXT_COLOR
        )
        self._blit_center(back, y)

    # ================================================================
    #  Drawing Helpers
    # ================================================================

    def _draw_centered_menu(self, title_text, items, selected_index):
        """Generic centered menu with title and list of (key, label) items."""
        screen_w = self.screen.get_width()
        screen_h = self.screen.get_height()

        title = self._font_title.render(title_text, True, ACCENT_COLOR)
        y = screen_h // 2 - 40 - len(items) * 25
        self._blit_center(title, y)

        y += 80
        for i, (_, label) in enumerate(items):
            color = ACCENT_COLOR if i == selected_index else TEXT_COLOR
            prefix = "▶ " if i == selected_index else "   "
            surf = self._font_item.render(prefix + label, True, color)
            self._blit_center(surf, y)
            y += 50

        y += 30
        hint = self._font_small.render("↑ ↓ 选择  |  Enter 确认  |  Esc 返回", True, DIM_TEXT_COLOR)
        self._blit_center(hint, y)

    def _draw_text_page(self, title_text, lines):
        """Generic text info page."""
        screen_w = self.screen.get_width()
        screen_h = self.screen.get_height()

        title = self._font_title.render(title_text, True, ACCENT_COLOR)
        y = screen_h // 2 - 30 - len(lines) * 14
        self._blit_center(title, y)
        y += 80

        for line in lines:
            if line:
                surf = self._font_small.render(line, True, TEXT_COLOR)
            else:
                surf = self._font_small.render(" ", True, TEXT_COLOR)
            self._blit_center(surf, y)
            y += 30

    def _blit_center(self, surf, y):
        """Blit a surface horizontally centered at given y."""
        x = (self.screen.get_width() - surf.get_width()) // 2
        self.screen.blit(surf, (x, y))
