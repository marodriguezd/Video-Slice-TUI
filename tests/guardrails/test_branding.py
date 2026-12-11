"""Guardrail: the user-visible name is VideoSuite TUI in both interfaces.

The project was renamed from Video-Slice-TUI; these tests stop the old
name (or any other title) from creeping back into the app titles.
"""

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
APP_TITLE = "VideoSuite TUI"


def test_textual_app_title():
    app_py = (REPO_ROOT / "src" / "ui" / "app.py").read_text(encoding="utf-8")
    assert f'TITLE = "{APP_TITLE}"' in app_py


def test_gui_window_title():
    gui_app_py = (REPO_ROOT / "src" / "ui" / "gui" / "app.py").read_text(
        encoding="utf-8"
    )
    assert f'self.title("{APP_TITLE}")' in gui_app_py


def test_cli_description_uses_the_name():
    main_py = (REPO_ROOT / "src" / "main.py").read_text(encoding="utf-8")
    assert f'description="{APP_TITLE}' in main_py
