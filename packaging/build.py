#!/usr/bin/env python3
"""Build the standalone VideoSuite executable with PyInstaller.

Produces a single-file, console-mode executable in ``dist/`` named
``VideoSuite`` (``VideoSuite.exe`` on Windows) containing the TUI, the
desktop GUI and the CLI in one binary.

FFmpeg is deliberately NOT bundled: the suite drives the system
``ffmpeg``/``ffprobe`` (checked at startup, with a clear message when
missing), so the release notes declare it as a requirement instead of
hiding a large third-party binary inside the download.

Usage:  python packaging/build.py
"""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--clean",
        "--onefile",
        "--name",
        "VideoSuite",
        "--paths",
        str(ROOT / "src"),
        "--collect-all",
        "customtkinter",
        "--collect-all",
        "textual",
        str(ROOT / "src" / "main.py"),
    ]
    print("+", " ".join(cmd))
    subprocess.run(cmd, check=True, cwd=ROOT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
