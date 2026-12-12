## VideoSuite TUI — executables

Standalone executables for Windows, macOS and Linux: no Python
installation needed. Each file contains the terminal interface (TUI),
the desktop GUI (`--gui`) and the CLI in a single binary.

| Download | Platform |
| --- | --- |
| `VideoSuite-windows-x64.exe` | Windows 10/11, x64 |
| `VideoSuite-macos-arm64` | macOS, Apple Silicon |
| `VideoSuite-linux-x64` | Linux, x64 |

On macOS and Linux, make the file executable first: `chmod +x VideoSuite-*`,
then run it.

### ⚠️ FFmpeg is NOT included — you need to install it

VideoSuite drives the **system** `ffmpeg` and `ffprobe`; they are **not
bundled** in these executables. Install FFmpeg and make sure it is on
your `PATH` before running:

- **Windows**: download a build from [gyan.dev](https://www.gyan.dev/ffmpeg/builds/)
  (or `winget install Gyan.FFmpeg`) and add its `bin` folder to `PATH`.
- **macOS**: `brew install ffmpeg`
- **Linux**: `sudo apt install ffmpeg` (or your distro's equivalent).

If FFmpeg is missing, VideoSuite tells you at startup instead of
failing silently.

### Prefer the source?

The source route is unchanged: clone the repo and run `./arranque.sh`
(Linux/macOS) or `python src/main.py` with Python 3.14+ and the
dependencies from `requirements.txt`.

This is a **pre-release**: it has not been declared stable yet.
