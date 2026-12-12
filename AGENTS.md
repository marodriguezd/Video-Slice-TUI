# AGENTS.md — VideoSuite TUI

## The gauntlet

One command verifies everything:

```bash
./gauntlet.sh
```

1. `ruff format --check .` — formatting.
2. `ruff check .` — lint; any finding fails.
3. `pytest tests/guardrails/ -q` — house-rule guardrail tests.
4. `pytest tests/ -q` — the full suite (under `xvfb-run` when headless).

**A change is not done until the gauntlet is green.** CI runs
`./gauntlet.sh` on every pull request — the same command locally and in
CI, with no CI-only side checks.

## Mechanized rules

If a rule can be mechanized, it lives in a mechanism — ruff config, a
guardrail test, or the gauntlet itself — and this file only points at it.

| Rule | Mechanism |
| --- | --- |
| Code formatted with ruff, target Python 3.14 | Gauntlet step 1; `[tool.ruff]` in `pyproject.toml` |
| Zero lint findings (E, F, I, UP, B, SIM) | Gauntlet step 2 (`ruff check`) |
| Public repo, public docs only: no internal docs at the root | `tests/guardrails/test_repo_hygiene.py` |
| CI runs the gauntlet, never a hand-rolled test command | `tests/guardrails/test_repo_hygiene.py` |
| The app is called "VideoSuite TUI" in the TUI, the GUI and the CLI | `tests/guardrails/test_branding.py` |
| Dependencies carry exact `==` pins, identical in `pyproject.toml` and `requirements.txt` | `tests/guardrails/test_packaging.py` |
| Version is semver; the release tag is `v<major>.<minor>.<patch>` and equals the pyproject version | `tests/guardrails/test_packaging.py` |
| UI languages are exactly EN/ES/DE/FR/IT/ZH; every catalog matches the English key set and placeholders | `tests/guardrails/test_i18n_parity.py` |
| Executables are built by PyInstaller on Windows/macOS/Linux, smoke-tested (`--help`) before upload, and published only as pre-releases; FFmpeg stays an external, declared requirement | `tests/guardrails/test_distribution.py` |

## Solo disciplina

These rules have no mechanism. They hold only because we keep them —
discipline only:

- Work lands via branches and pull requests; merging waits for Miguel's
  explicit go-ahead, even with a green gauntlet.
- Every release is a pre-release until Miguel has tested it himself.
- Internal docs (PRDs, progress diaries, agent notes) live outside this
  public repository.
- Changes to FFmpeg command building need a real-FFmpeg smoke check on
  top of the suite.
