# 🎬 Video Slice TUI

[![Python 3.14+](https://img.shields.io/badge/python-3.14+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/github/license/marodriguezd/Video-Slice-TUI)](LICENSE)
[![FFmpeg](https://img.shields.io/badge/FFmpeg-Required-green.svg)](https://ffmpeg.org/)
[![Tests](https://img.shields.io/badge/Tests-125%20passed-yellow.svg)](#-testing)

**Video Slice TUI** is a modern, high-performance terminal interface designed for effortless video manipulation. Built with [Textual](https://github.com/Textualize/textual), it provides a suite of professional tools—Clipper, Splitter, Merger, and Compressor—powered by the robust FFmpeg engine. The Compressor tool was merged in from the former Video-Compressor-TUI project, so batch compression/conversion now lives in the same suite.

![Hub Screen](https://raw.githubusercontent.com/marodriguezd/Video-Slice-TUI/main/assets/hub.png)

---

## 🚀 Overview

Tired of complex GUI video editors or bloated software? Video Slice TUI brings professional-grade video processing directly to your terminal. It offers a clean, keyboard-centric workflow that simplifies common tasks like extracting highlights, creating chunks for social media, or concatenating multiple clips.

## ✨ Key Features

### 🏠 Centralized Hub
Managing your project starts here. Select your main video and define your global export route. The Hub acts as the command center, propagating your settings across all tools for a seamless experience.

### ✂️ Video Clipper
Extract specific moments with precision. Define multiple time ranges, preview durations, and choose between lightning-fast "Stream Copy" or frame-accurate "Re-encoding".

![Clipper Tool](https://raw.githubusercontent.com/marodriguezd/Video-Slice-TUI/main/assets/clipper.png)

### 🔪 Video Splitter
Automate your content creation. Split long videos by interval (MM:SS / HH:MM:SS) or by target total chunks with a single click. Ideal for platform-specific uploads.

![Splitter Tool](https://raw.githubusercontent.com/marodriguezd/Video-Slice-TUI/main/assets/splitter.png)

### 🔗 Video Merger
Combine multiple video files into a single, high-quality output. Add videos to your queue, manage their order, and merge them instantly using the concat protocol.

![Merger Tool](https://raw.githubusercontent.com/marodriguezd/Video-Slice-TUI/main/assets/merger.png)

### 🗜️ Video Compressor
Batch-compress or convert a whole queue of files. Add files or a folder (with optional subfolders), pick an output format (MP4/MKV/MOV/WEBM), a quality profile (CRF 19/23/26/30), an encoding speed preset and a filename suffix (`_compressed` by default), and run the batch with live progress. Unlike Clipper/Splitter, which use the Hub's shared video, Compressor keeps its own file queue inside its tab; the Hub's shared export folder is honoured when set.

> Note: the Compressor tab is TUI-only for now. The CustomTkinter GUI does not have a Compressor tab yet (pending).

---

## 🛠️ Prerequisites

- **Python 3.14+**
- **FFmpeg**: Must be installed and accessible in your system's PATH.
  - **Windows**: [gyan.dev](https://www.gyan.dev/ffmpeg/builds/)
  - **macOS**: `brew install ffmpeg`
  - **Linux**: `sudo apt install ffmpeg`

## 📦 Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/marodriguezd/Video-Slice-TUI.git
   cd Video-Slice-TUI
   ```

2. **Start the app:** the launcher creates `.venv` and installs the Python dependencies the first time it runs.
   ```bash
   ./arranque.sh
   ```

   To install the environment manually, run `python3 -m venv .venv` followed by `.venv/bin/python -m pip install -r requirements.txt`.

## ⌨️ Usage

### Launch the application:
```bash
# Using the shortcut script (recommended for Linux/macOS)
./arranque.sh          # Launches TUI
./arranque.sh --gui    # Launches GUI

# Full application with all tools
python src/main.py         # Default (TUI)
python src/main.py --gui   # GUI mode

# Launch directly to a specific tool
python src/main.py --tool clipper --video "C:\path\to\video.mp4"
python src/main.py --gui --tool splitter --video "C:\path\to\video.mp4"
```

The TUI and desktop GUI both open native file and folder pickers. The TUI falls back to asking for a pasted path if Tkinter or a desktop display is unavailable. On Linux, install Tkinter for native dialogs (`python3-tkinter` on Fedora, `python3-tk` on Debian/Ubuntu, or `tk` on Arch Linux).

### CLI Arguments:
| Flag | Description |
|------|-------------|
| `--gui`, `-g` | Launch the **GUI** version instead of TUI |
| `--tool <name>` | Launch specific tool: `clipper`, `splitter`, `merger`, or `compressor` (TUI only) |
| `--video <path>` | Pre-load a video file (used with clipper/splitter) |

### Keyboard Shortcuts
| Key | Action |
|-----|--------|
| `Tab` | Cycle through controls |
| `q` / `Esc` | Quit Application |
| `Mouse` | Full click support for all buttons and tabs |

---

## 🧪 Testing

The project includes a test suite covering unit, integration, and E2E scenarios. Last verified run (Python 3.14, Linux): **125 passed, 2 failed, 12 skipped, 6 errors**. The 2 failures are a pre-existing contract disagreement in `validate_output_path` (implementation accepts a path whose nearest existing parent is writable; two tests expect non-existent paths to be invalid) — pending a decision, not hidden. The 6 errors are the GUI scroll tests requiring Tkinter, which was not installed in that environment; CI installs `python3-tk`.

### Run all tests:
```bash
# Set video path for integration tests (Windows)
set TEST_VIDEO_PATH=C:\Users\marod\Videos\2025-12-17 00-00-10.mp4

# Run all tests
python -m pytest tests/ -v

# Run only unit tests (fast)
python -m pytest tests/test_logic/ -v

# Run with test runner script
python run_tests.py
```

### Test Coverage:
- **Unit tests**: Time parsing, path cleaning, command building, models
- **Integration tests**: FFmpeg operations with real video files
- **E2E tests**: CLI arguments, syntax verification, imports

---

## 🏛️ Project Structure

```
Video-Slice-TUI/
├── src/
│   ├── main.py              # Unified entry point
│   ├── logic/               # Core processing logic
│   │   ├── __init__.py      # Module exports
│   │   ├── time_utils.py    # Time parsing/formatting
│   │   ├── ffmpeg_utils.py  # FFmpeg wrappers
│   │   ├── ffmpeg_builder.py # FFmpeg command building
│   │   ├── input_parsing.py # Path cleaning utilities
│   │   ├── output_utils.py  # Output path utilities
│   │   ├── split_utils.py   # Split range generation
│   │   └── models.py        # Domain models
│   └── ui/                  # Terminal interface
│       ├── app.py           # Main App class
│       ├── screens/         # Tool screens (hub, clipper, splitter, merger, compressor)
│       └── components/      # Reusable UI components
├── tests/                   # Test suite
│   ├── test_logic/          # Unit tests
│   ├── test_integration/    # Integration tests
│   └── test_e2e/            # End-to-end tests
├── requirements.txt         # Dependencies
├── pytest.ini               # Pytest configuration
└── run_tests.py             # Test runner script
```

## 📄 License

This project is licensed under the **Apache License 2.0**. See the [LICENSE](LICENSE) file for details.

---

*Created by [marodriguezd](https://github.com/marodriguezd)*
