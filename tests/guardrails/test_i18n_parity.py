"""Guardrail: the language set is closed and the catalogs stay in parity.

Miguel's standard fixes the UI languages to exactly EN/ES/DE/FR/IT/ZH.
Adding a locale file, dropping one, or letting a catalog drift from the
English key set (or its placeholders) must fail the gauntlet, not slip
through as a silent partial translation.
"""

import string
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
I18N_DIR = REPO_ROOT / "src" / "i18n"
CLOSED_LOCALES = {"en", "es", "de", "fr", "it", "zh"}


def _catalog_codes() -> set[str]:
    return {path.stem for path in I18N_DIR.glob("*.py")} - {"__init__"}


def _placeholders(text: str) -> list[str]:
    return sorted(name for _, name, _, _ in string.Formatter().parse(text) if name)


def test_catalog_modules_are_exactly_the_closed_set():
    assert _catalog_codes() == CLOSED_LOCALES


def test_supported_locales_are_the_closed_set():
    import i18n

    assert set(i18n.SUPPORTED_LOCALES) == CLOSED_LOCALES


def test_valid_languages_are_the_closed_set():
    from ui.preferences import VALID_LANGUAGES

    assert set(VALID_LANGUAGES) == CLOSED_LOCALES


def test_every_catalog_matches_english_keys_and_placeholders():
    import importlib

    english = importlib.import_module("i18n.en").STRINGS
    for code in sorted(CLOSED_LOCALES - {"en"}):
        catalog = importlib.import_module(f"i18n.{code}").STRINGS
        assert set(catalog) == set(english), code
        for key, en_text in english.items():
            assert _placeholders(en_text) == _placeholders(catalog[key]), (
                code,
                key,
            )
