"""
Build script — packages the game into a single Windows .exe using PyInstaller.
Run: python build.py
"""
import subprocess
import sys
import os


def build():
    # Ensure PyInstaller is installed
    try:
        import PyInstaller  # noqa: F401
    except ImportError:
        print("Installing PyInstaller...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])

    base_dir = os.path.dirname(os.path.abspath(__file__))

    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onefile",                          # single .exe
        "--windowed",                         # no console window
        "--name", "贪吃蛇",
        "--add-data", f"assets{os.pathsep}assets",  # bundle assets folder
        os.path.join(base_dir, "main.py"),
    ]

    print("Building...")
    subprocess.check_call(cmd)
    print("\nBuild complete! Executable is in the 'dist' folder.")


if __name__ == "__main__":
    build()
