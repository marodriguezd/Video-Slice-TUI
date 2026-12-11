"""VideoSuite TUI main application."""

import shutil

from textual.app import App, ComposeResult
from textual.widgets import Footer, Header

from i18n import init_locale
from ui.screens import HubScreen


def check_ffmpeg_available() -> tuple[bool, str]:
    """Check if ffmpeg and ffprobe are available on the system."""
    ffmpeg = shutil.which("ffmpeg")
    ffprobe = shutil.which("ffprobe")

    if not ffmpeg:
        return False, "ffmpeg not found in PATH"
    if not ffprobe:
        return False, "ffprobe not found in PATH"
    return True, ""


class VideoSliceApp(App):
    """Main application class for VideoSuite TUI."""

    TITLE = "VideoSuite TUI"

    CSS = """
    Screen {
        align: center middle;
    }
    """

    BINDINGS = [
        ("q", "quit", "Quit"),
        ("escape", "quit", "Quit"),
    ]

    def __init__(self, start_tab: str = None, video_path: str = None, **kwargs):
        init_locale()
        super().__init__(**kwargs)
        self.start_tab = start_tab
        self.start_video_path = video_path
        self._ffmpeg_checked = False

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        yield HubScreen()
        yield Footer()

    async def on_mount(self) -> None:
        # Check FFmpeg availability
        if not self._ffmpeg_checked:
            self._ffmpeg_checked = True
            available, error = check_ffmpeg_available()
            if not available:
                self.notify(
                    f"⚠️ FFmpeg Warning: {error}.\n"
                    "Please install FFmpeg to use this application.",
                    severity="error",
                    timeout=20,
                )

        hub = self.query_one(HubScreen)
        if self.start_video_path:
            hub.shared_video_path = self.start_video_path
        if self.start_tab:
            hub.active_tab_id = self.start_tab
