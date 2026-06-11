# 贪吃蛇游戏开发 实验报告

> **实验日期：** 2026-06-11  
> **开发模式：** AI 辅助编程（Claude Code + 产品经理角色扮演）  
> **技术栈：** Python 3.11 + Pygame 2.6.1  
> **最终产物：** Windows 桌面端贪吃蛇游戏，经典围栏模式，扁平化 2D 视觉

---

## 一、项目描述

本项目开发了一款 Windows 桌面端经典贪吃蛇游戏。核心功能包括：

- **经典围栏模式**：蛇在封闭矩形场地内移动，撞墙 / 撞自身即死
- **三档难度**：简单（200ms）/ 普通（130ms）/ 困难（80ms），通过速度差异区分
- **双食物系统**：普通食物（红色圆形，10 分）常驻刷新；稀有食物（金色菱形，50 分）概率刷出且限时存在
- **综合计分**：食物分值 × 难度系数，本地持久化历史最高分
- **完整菜单体系**：主菜单 / 难度选择 / 最高分 / 操作说明 / 设置 / 退出
- **游戏控制**：方向键移动 + P 暂停 + R 重开 + Esc 回主菜单
- **音效系统**：5 种音效节点，独立音量调节，缺文件时静默降级
- **全屏沉浸**：深色背景 + 绿色蛇 + 居中游戏区域

---

## 二、交互概要

本实验共进行 **28 轮交互**，按主题可分为四个阶段：需求调研、技术设计、编码实现、Bug 修复。

| 序号 | 提问的提示词 | 回复内容概要 | 思考及进一步打算 |
|:---:|------------|------------|---------------|
| 1 | "我想开发一个贪吃蛇游戏...请像产品经理一样通过逐步提问帮助我完善需求" | Claude 确认角色，开始第一个问题：目标平台选什么？（A-E 五选一） | 从最基础的平台定位入手，这是决定技术栈和后续所有设计的前提 |
| 2 | 回答 "B. 桌面客户端" | 追问操作系统覆盖范围（仅 Windows / 跨平台） | 平台确定后自然引出 OS 范围，进一步收窄技术选型 |
| 3 | 回答 "A. 仅 Windows" | 追问视觉风格（像素风 / 扁平 2D / 3D 等） | 窗口模式确定后，视觉风格决定渲染方案 |
| 4 | 回答 "B. 现代扁平化 2D" | 追问核心玩法模式（围栏 / 穿越 / 关卡 / 沙盒） | 视觉定调后进入玩法，这是游戏的核心差异点 |
| 5 | 回答 "A. 经典围栏模式" | 追问操作方式（方向键 / WASD / 自定义） | 玩法确定后自然关注操控体验 |
| 6 | 回答 "A. 纯键盘方向键" | 追问速度机制（恒定 / 加速 / 难度档位 / 结合） | 操作确定后，速度是影响游戏体验的关键参数 |
| 7 | 回答 "C. 手动选难度档位" | 追问单机还是联机 | 速度维度确认后，用户量级决定架构复杂度 |
| 8 | 回答 "A. 纯单机" | 追问分数计算方式（简单 / 加权 / 连击 / 综合） | 单机游戏的核心激励系统就是分数 |
| 9 | 回答 "D. 综合计分" | 追问食物种类设计（单一 / 双食物 / 多效果 / 食物链） | 分数体系选择了综合后，食物种类直接关联计分复杂度 |
| 10 | 回答 "B. 普通+稀有双食物" | 追问地图内是否有障碍物 | 食物确定后，地图复杂度影响关卡设计 |
| 11 | 回答 "A. 无内部障碍物" | 追问 UI 布局（纯画面 / 侧栏 / 顶栏 / 多页） | 地图简单则 UI 成为信息呈现的关键 |
| 12 | 回答 "A. 纯游戏画面" | 追问音效设计（无 / 基础 / 音乐 / 完整） | 全屏沉浸的纯画面需要声音辅助反馈 |
| 13 | 回答 "B. 基础音效" | 追问数据存储需求（无 / 最高分 / 排行榜 / 云端） | 单机游戏需要有留存和激励，数据存储是核心 |
| 14 | 回答 "B. 本地最高分" | 追问窗口模式（固定 / 可缩放 / 全屏 / 切换） | 桌面端的窗口体验影响沉浸感 |
| 15 | 回答 "C. 全屏模式" | 追问难度档位具体差异（仅速度 / +稀有概率 / +初始长度 / 综合） | 之前选了难度，现在细化参数差异 |
| 16 | 回答 "A. 仅速度不同" | 追问游戏控制快捷键（仅方向 / +暂停 / +R+Esc / 回菜单） | 全屏模式下快捷操作是刚需 |
| 17 | 回答 "C. 完整快捷键体系" | 追问启动流程（直接开 / 主菜单 / 选难度后开 / 完整菜单） | 快捷控制完备后，启动体验也需要设计 |
| 18 | 回答 "D. 完整主菜单" | 追问设置页面内容（仅音量 / +显示 / +按键 / 极简） | 主菜单有设置入口，需要明确设置项 |
| 19 | 回答 "A. 仅音量调节" | 追问网格系统（小 / 中 / 细 / 无可见） | 影响视觉风格和渲染方式 |
| 20 | 回答 "D. 无可见网格" | 追问结算展示细节（仅分数 / +纪录 / 详细面板 / +一键重开） | 游戏结束体验闭环 |
| 21-23 | 依次回答视觉问题 | 蛇的风格（纯色方块）、蛇头区分（亮色）、颜色方案（经典绿） | 视觉细节收尾 |
| — | **PRD 与技术方案确认** | Claude 输出完整 PRD（9 大章节）+ 技术方案 + 目录结构 + 开发计划 | 用户说"我完全同意以上方案"，需求阶段结束 |
| 24 | "开始开发" | Claude 调用 writing-plans 技能，写入计划文件，依次创建全部 11 个模块文件 | 从需求到代码的转折点 |
| 25 | "无法解析导入 pygame" | 配置 .vscode/settings.json，指定 Python 解释器路径 | 环境配置问题，与代码逻辑无关 |
| 26 | 运行报错：`TypeError: expected str, not NoneType` | 发现 `storage.py` 导入时绑定了 `APP_DATA_DIR = None`，修复为动态读取 `config.APP_DATA_DIR` | 这是典型的 Python 模块导入时序问题——常量在导入时被求值冻结，后续 `main.py` 的赋值不会反向传播到已导入模块的本地变量中 |
| 27 | R 键重开无效 + 边框未居中 | ① 中文输入法 IME 拦截按键 → 设 `SDL_IME_SHOW_UI=0` + `pygame.key.stop_text_input()`；② `renderer.py` 同样存在导入时绑定 `GRID_OFFSET_X/Y=0` 的问题 → 改为 `config.GRID_OFFSET_X/Y` 动态读取 | 两个 Bug 分别揭示了 IME 与游戏的交互冲突，以及同类导入时序 Bug（与问题 26 同根同源） |
| 28 | 写实验报告 | 输出本报告 | 对整个开发过程进行结构化复盘 |

> **交互统计：** 23 轮需求调研 + 1 轮技术方案确认 + 3 轮编码修复 + 1 轮报告 = 共 28 轮有效交互

---

## 三、测试及结果

### 3.1 单元测试：核心模块导入与基础逻辑

```python
from src.config import *
from src.snake import Snake
from src.food import FoodManager
from src.score import ScoreManager
from src.storage import load_settings, save_settings

# Test 1: Snake movement
s = Snake()
assert s.length() == 3
s.move()
assert s.get_head() == (21, 15)  # moved right from (20,15)

# Test 2: Food collision
fm = FoodManager()
assert fm.check_collision((-1, -1)) is None  # no overlap

# Test 3: Score calculation
sm = ScoreManager({'score': 0, 'date': '', 'difficulty': 'normal'})
assert sm.calc_score(10, 'easy') == 10
assert sm.calc_score(10, 'normal') == 15
assert sm.calc_score(10, 'hard') == 20
```

| 测试项 | 预期结果 | 实际结果 | 状态 |
|--------|----------|----------|:--:|
| 模块导入 | 无报错 | All imports OK | ✅ |
| Snake 初始长度 | 3 | 3 | ✅ |
| Snake 移动 | head=(21,15) | head=(21,15) | ✅ |
| Food 空碰撞 | None | None | ✅ |
| 简单计分 | 10 | 10 | ✅ |
| 普通计分 | 15 | 15 | ✅ |
| 困难计分 | 20 | 20 | ✅ |

### 3.2 集成测试：Renderer + Menu 模块

```python
import pygame
pygame.init()
screen = pygame.display.set_mode((800, 600))

from src.renderer import Renderer
from src.menu import Menu

r = Renderer(screen)  # ✅ 无报错
m = Menu(screen)      # ✅ 无报错

# Menu navigation
m.handle_input(pygame.K_DOWN)           # selected → 1
choice = m.handle_input(pygame.K_RETURN) # choice → "difficulty"
assert choice == "difficulty"             # ✅
```

| 测试项 | 预期结果 | 实际结果 | 状态 |
|--------|----------|----------|:--:|
| Renderer 初始化 | 无报错 | Renderer created OK | ✅ |
| Menu 初始化 | 无报错 | Menu created OK | ✅ |
| 菜单导航 DOWN | selected=1 | selected=1 | ✅ |
| 菜单确认 ENTER | choice="difficulty" | choice="difficulty" | ✅ |

### 3.3 集成测试：数据持久化

```python
import os, src.config as cfg
cfg.APP_DATA_DIR = os.path.join(os.getenv('APPDATA'), 'GluttonousSnake')
from src.storage import load_settings, save_settings, load_highscore, save_highscore

s = load_settings()
# → {'sound_enabled': True, 'volume': 0.7, 'last_difficulty': 'normal'} ✅
save_settings(s)  # ✅ 文件写入成功
```

| 测试项 | 预期结果 | 实际结果 | 状态 |
|--------|----------|----------|:--:|
| 加载默认设置 | 返回 default dict | 与预期一致 | ✅ |
| 写入设置文件 | 无报错 | 文件已创建 | ✅ |
| 加载默认高分 | 返回 default dict | 与预期一致 | ✅ |
| 写入高分文件 | 无报错 | 文件已创建 | ✅ |

### 3.4 Bug 修复记录

| Bug | 根因 | 修复方式 | 状态 |
|-----|------|----------|:--:|
| `TypeError: expected str, not NoneType` | `storage.py` `from config import APP_DATA_DIR` 在导入时绑定为 `None`，后续 `main.py` 修改 `cfg.APP_DATA_DIR` 不反向传播 | 改为 `from src import config` 后通过 `config.APP_DATA_DIR` 动态读取 | ✅ |
| 边框未居中 | `renderer.py` 同理，导入时 `GRID_OFFSET_X/Y = 0` 被冻结 | 改为 `config.GRID_OFFSET_X/Y` 动态读取 | ✅ |
| R/P 键在中文输入法下无响应 | Windows IME 拦截字母按键 | `SDL_IME_SHOW_UI=0` + `pygame.key.stop_text_input()` | ✅ |

---

## 四、使用说明

### 4.1 环境要求

- Windows 10/11
- Python 3.11+
- Pygame 2.6+

### 4.2 运行方式

```bash
# 安装依赖
pip install pygame

# 启动游戏
python main.py

# 打包为单文件 .exe
python build.py
```

### 4.3 操作指南

| 按键 | 功能 |
|------|------|
| ↑ ↓ ← → | 控制蛇的移动方向 |
| P | 暂停 / 继续 |
| R | 重新开始 |
| Esc | 返回主菜单 / 退出游戏 |
| Enter / Space | 菜单确认 |

### 4.4 界面流程

```
启动 → [主菜单]
         ├─ 开始游戏     → [游戏界面] → 死亡 → [结算画面]
         ├─ 选择难度     → [简单/普通/困难] → 返回主菜单
         ├─ 最高分       → [历史最高分详情]
         ├─ 操作说明     → [按键列表]
         ├─ 设置         → [音效开关 + 音量滑块]
         └─ 退出游戏     → 关闭程序
```

### 4.5 食物识别

| 类型 | 外观 | 分值 | 出现方式 |
|------|------|------|----------|
| 普通食物 | 🔴 红色圆形 | 10 分 × 难度系数 | 常驻，吃后立即刷新 |
| 稀有食物 | ✨ 金色菱形（闪烁） | 50 分 × 难度系数 | 每吃 5 个普通食物后 40% 概率刷出，8 秒后消失 |

### 4.6 计分公式

```
本局得分 = Σ(食物分值 × 难度系数)

简单: ×1.0  普通: ×1.5  困难: ×2.0
```

---

## 五、附录：完整交互过程

> 以下记录完整的需求调研 → 设计 → 实现 → 调试过程，已省略中间代码输出的冗长内容，保留关键决策点和问题分析。

---

### 阶段一：需求调研（23 轮细致问答）

<details>
<summary><b>展开查看完整 23 轮问答过程</b></summary>

**第 1 轮 — 目标平台**

> Claude：你打算在哪个平台上运行这款贪吃蛇游戏？  
> A. Web 浏览器 / B. 桌面客户端 / C. 移动端 App / D. 命令行 / E. 全平台

用户选择 **B. 桌面客户端**。

思考：平台是最基础的决策，它决定了后续的技术栈、UI 框架、打包方式。桌面客户端范围仍然较大，需要进一步收窄。

---

**第 2 轮 — 操作系统**

> Claude：桌面客户端需要覆盖哪些操作系统？  
> A. 仅 Windows / B. Windows + macOS / C. 全平台

用户选择 **A. 仅 Windows**。

思考：OS 锁定为 Windows 后，技术选型空间缩小到 Windows 原生方案（.NET/WPF）或跨平台方案（Electron/Pygame）。

---

**第 3 轮 — 视觉风格**

> Claude：你希望这款贪吃蛇是什么视觉风格？  
> A. 经典复古像素 / B. 现代扁平化 2D / C. 2.5D 立体 / D. 3D

用户选择 **B. 现代扁平化 2D**。

思考：扁平化 2D 意味着不需要 3D 引擎，用 Canvas/2D 图形库即可，Pygame 或 HTML5 Canvas 都是合理选择。

---

**第 4 轮 — 核心玩法**

> Claude：你希望游戏是哪种核心玩法？  
> A. 经典围栏 / B. 无边界穿越 / C. 关卡闯关 / D. 自由沙盒

用户选择 **A. 经典围栏模式**。

思考：这是最原始、最经典的玩法——撞墙即死。MVP 范围清晰。

---

**第 5-8 轮 — 操作、速度、单机联机、计分**

用户依次选择：**纯键盘方向键 → 手动选难度档位 → 纯单机 → 综合计分**。

思考：用户偏好"有选择但不复杂"的体验——难度可选但不动态变化，单机无社交压力，但计分体系希望有层次感。

---

**第 9-11 轮 — 食物、障碍、UI 布局**

用户依次选择：**普通+稀有双食物 → 无内部障碍物 → 纯游戏画面**。

思考：食物系统的"双轨制"是合理的设计——既保持简洁又有惊喜感。无内部障碍物让 MVP 实现量更可控。

---

**第 12-17 轮 — 音效、存储、窗口、难度细节、控制、启动流程**

用户依次选择：**基础音效 → 本地最高分 → 全屏模式 → 仅速度不同 → 完整快捷键 → 完整主菜单**。

思考：全屏 + 完整主菜单的组合意味着需要有一个页面状态机来管理不同界面。

---

**第 18-23 轮 — 设置、网格、结算、蛇外观、蛇头、颜色**

用户依次选择：**仅音量调节 → 无可见网格 → 分数+纪录提示 → 纯色方块 → 亮色蛇头 → 经典绿色**。

到此，需求完整度达到 100%。

</details>

---

### 阶段二：PRD 输出与技术方案

Claude 一次性输出完整 PRD，包含：

- 项目目标（Windows 桌面竞分游戏）
- 用户群体（休闲 / 怀旧 / 竞分）
- 11 项功能需求（P0/P1 优先级）
- 游戏规则（围栏/食物/速度/计分/死亡 5 个子规则表）
- UI 设计（7 个页面 + 蛇/食物视觉规范）
- 数据存储（3 个 JSON 字段 + 存储路径）
- 难度设计（3 档参数表）
- 音效设计（5 个节点 + 优先级）
- 后续扩展路线（V1.1 → V3.0）

接着输出技术方案：

- **技术选型**：Python + Pygame（对比了 Electron/Pygame/Rust/.NET 四方案）
- **项目目录结构**：12 个源文件 + 资产目录
- **开发计划**：S1-S11，MVP 6 天
- **迭代路线图**：V1.1 → V3.0

用户回复：**"我完全同意以上方案"**

---

### 阶段三：编码实现

用户说 **"开始开发"**，Claude 依次创建全部模块：

```
1. src/__init__.py     (空包)
2. src/config.py       (50 行 — 全部常量)
3. main.py             (35 行 — 入口 + 全屏初始化)
4. src/game.py         (290 行 — 7 状态状态机 + 主循环)
5. src/snake.py        (68 行 — 移动/碰撞/增长)
6. src/food.py         (72 行 — 普通+稀有食物/计时)
7. src/renderer.py     (172 行 — 全部绘制逻辑)
8. src/score.py        (38 行 — 计分+纪录比对)
9. src/storage.py      (56 行 — JSON 持久化)
10. src/audio.py       (55 行 — 音效+静默降级)
11. src/menu.py        (238 行 — 5 个页面菜单系统)
12. assets/sounds/     (音效目录)
13. assets/fonts/      (字体目录)
14. build.py           (30 行 — PyInstaller 打包)
```

验证结果：
```
All imports OK
Snake: length=3, head=(20,15) → (21,15) after move ✅
Food: collision test passed ✅
Score: easy=10, normal=15, hard=20 ✅
Renderer + Menu + Audio: all initialized OK ✅
```

---

### 阶段四：Bug 修复

#### Bug 1：`TypeError: expected str, not NoneType`

```python
# storage.py（修复前）
from src.config import APP_DATA_DIR  # 导入时 = None
def _read_json(filename, default):
    filepath = os.path.join(APP_DATA_DIR, filename)  # 💥 None!
```

**原因分析：**
`storage.py` 在模块导入时执行 `from src.config import APP_DATA_DIR`，此时 `APP_DATA_DIR = None`（尚未运行 `main.py` 的赋值逻辑）。Python 的 `from X import Y` 会将 `Y` 的值**绑定**到本地变量，后续 `main.py` 修改 `cfg.APP_DATA_DIR` 只更新了 `config` 模块中的值，不会反向传播到 `storage.py` 的本地副本。

```python
# storage.py（修复后）
from src import config
def _data_dir():
    return config.APP_DATA_DIR  # 动态读取，每次调用获取最新值
```

**反思：** 这是一个经典的 Python 模块导入时序陷阱。当常量需要在运行时计算时，应避免 `from module import CONSTANT`，改为 `import module` 后通过 `module.CONSTANT` 动态访问。`renderer.py` 存在完全相同的 Bug（`GRID_OFFSET_X/Y`），一并修复。

---

#### Bug 2：R 键在中文输入法下无响应

**原因分析：**
Windows 中文输入法（IME）处于激活状态时，字母按键事件被 IME 拦截用于拼音组合，不会生成 `pygame.K_r` 的 `KEYDOWN` 事件。在中文输入法下按 R → IME 认为在输入拼音"r"，在英文输入法下按 R → 正常产生 KEYDOWN 事件。

**修复：**
```python
# main.py
os.environ["SDL_IME_SHOW_UI"] = "0"  # pygame.init() 之前
pygame.init()
pygame.key.stop_text_input()          # 禁用文本输入，IME 不再拦截
```

**反思：** 这是桌面游戏开发的特有问题。Web 游戏或移动游戏不会遇到此问题。对于不需要文本输入的全屏游戏，直接禁用 IME 是最简单的解决方案。

---

#### Bug 3：游戏边框在屏幕左上角

**原因分析：**
与 Bug 1 同根同源。`renderer.py` 导入时 `GRID_OFFSET_X/Y = 0`，`main.py` 在 `pygame.init()` 后才计算正确的居中偏移量，但渲染器已经绑定了 0。

```python
# renderer.py（修复前）
from src.config import GRID_OFFSET_X, GRID_OFFSET_Y  # = 0, 0

# renderer.py（修复后）
from src import config
# 使用 config.GRID_OFFSET_X / config.GRID_OFFSET_Y 动态读取
```

**反思：** 三个 Bug 中有两个是同类型的导入时序问题。在项目的 `config.py` 中，如果常量值在模块加载时已知且不变（如颜色、尺寸），用 `from config import` 是安全的。如果值需要在运行时由 `main.py` 计算，应使用 `import config` + `config.VALUE` 的动态访问模式。

---

### 项目结构总览

```
Gluttonous Snake/
├── main.py              # 入口：IME 禁用 + 全屏初始化
├── build.py             # PyInstaller 打包脚本
├── src/
│   ├── config.py        # 游戏常量（50 行）
│   ├── game.py          # 状态机 + 主循环（290 行）
│   ├── snake.py         # 蛇实体（68 行）
│   ├── food.py          # 食物系统（72 行）
│   ├── renderer.py      # 渲染器（172 行）
│   ├── menu.py          # 菜单系统（238 行）
│   ├── score.py         # 计分逻辑（38 行）
│   ├── storage.py       # 数据持久化（56 行）
│   └── audio.py         # 音效管理（55 行）
├── assets/
│   ├── sounds/          # 音效文件目录
│   └── fonts/           # 字体文件目录
├── docs/
│   ├── superpowers/
│   │   ├── specs/       # PRD 需求文档
│   │   └── plans/       # 实施计划
│   └── experiment-report.md  # 本报告
└── .vscode/
    └── settings.json    # Python 解释器配置
```

总代码量约 **1040 行**（含空行和注释），符合 MVP 预期。

---

### 开发心得

1. **需求先行，代码后置**：23 轮问答看似耗时，但每一轮都收窄了不确定性。从"贪吃蛇"三个字到 9 章节 PRD，每个参数都有明确的决策依据。最终代码实现一气呵成，没有因为需求不明确而返工。

2. **Python 导入机制陷阱**：`from module import CONSTANT` 绑定的是导入时刻的值，而 `import module; module.CONSTANT` 绑定的是引用。对于运行时才能确定的配置值，必须采用动态访问模式。

3. **桌面游戏与 IME 的冲突**：中文用户的全屏游戏需要考虑输入法拦截问题。`SDL_IME_SHOW_UI=0` + `stop_text_input()` 是目前 Pygame 最简洁的解决方案。

4. **静默降级策略**：`audio.py` 在音效文件缺失时不报错而是静默运行，这种设计让 MVP 可以立即运行，音效文件后续按需补充即可。
