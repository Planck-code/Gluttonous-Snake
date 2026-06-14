"""
Build script — packages the game into a single Windows .exe using PyInstaller,
then creates a distributable .zip archive.

Run: python build.py

Output:
  dist/贪吃蛇.exe          — standalone executable
  dist/贪吃蛇_vX.X.zip     — distributable zip (exe + README)
"""
import subprocess
import sys
import os
import zipfile


VERSION = "1.0"  # bump this when releasing new versions


def build():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    dist_dir = os.path.join(base_dir, "dist")
    os.makedirs(dist_dir, exist_ok=True)

    # ----------------------------------------------------------------
    # 1. Ensure PyInstaller is installed
    # ----------------------------------------------------------------
    try:
        import PyInstaller  # noqa: F401
    except ImportError:
        print("Installing PyInstaller...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])

    # ----------------------------------------------------------------
    # 2. Build command — only include assets folder if it exists
    # ----------------------------------------------------------------
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onefile",
        "--windowed",
        "--name", "贪吃蛇",
        "--clean",
        "--noconfirm",
        os.path.join(base_dir, "main.py"),
    ]

    # Add assets folder if it exists and has content
    assets_dir = os.path.join(base_dir, "assets")
    if os.path.isdir(assets_dir) and os.listdir(assets_dir):
        cmd.insert(-1, "--add-data")
        cmd.insert(-1, f"assets{os.pathsep}assets")

    print("=" * 50)
    print("Building standalone .exe with PyInstaller...")
    print("=" * 50)
    subprocess.check_call(cmd)

    # ----------------------------------------------------------------
    # 3. Create distributable zip
    # ----------------------------------------------------------------
    exe_path = os.path.join(dist_dir, "贪吃蛇.exe")
    if not os.path.exists(exe_path):
        print("\nERROR: .exe not found after build!")
        sys.exit(1)

    # Generate a simple README for the zip
    readme_path = os.path.join(dist_dir, "README.txt")
    readme_content = f"""贪吃蛇 (Gluttonous Snake) v{VERSION}
=====================================

如何运行:
  解压后双击 "贪吃蛇.exe" 即可开始游戏。

操作说明:
  ↑ ↓ ← →    控制蛇的移动方向
  P           暂停 / 继续
  R           重新开始
  Esc         返回主菜单 / 退出游戏

游戏规则:
  - 吃红色圆形食物增长身体并得分
  - 金色菱形食物是稀有食物，分值更高，但只出现 8 秒
  - 撞墙或撞到自己身体则游戏结束
  - 禁止直接掉头（如向右走时不能立刻按左）

设置:
  在主菜单选择"设置"可以开关音效和调整音量。
  游戏数据保存在 %APPDATA%\\GluttonousSnake 目录下。

祝你好运！🍀
"""
    with open(readme_path, "w", encoding="utf-8") as f:
        f.write(readme_content)

    # Create zip
    zip_name = f"贪吃蛇_v{VERSION}.zip"
    zip_path = os.path.join(dist_dir, zip_name)
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.write(exe_path, "贪吃蛇.exe")
        zf.write(readme_path, "README.txt")

    # Clean up temp README
    os.remove(readme_path)

    # ----------------------------------------------------------------
    # 4. Report
    # ----------------------------------------------------------------
    exe_size = os.path.getsize(exe_path) / (1024 * 1024)
    zip_size = os.path.getsize(zip_path) / (1024 * 1024)
    print("\n" + "=" * 50)
    print("Build complete!")
    print(f"  贪吃蛇.exe  →  {exe_size:.1f} MB")
    print(f"  {zip_name}  →  {zip_size:.1f} MB")
    print(f"\nDistributable files are in: {dist_dir}")
    print("Share the .zip file — extract and run 贪吃蛇.exe!")
    print("=" * 50)


if __name__ == "__main__":
    build()
