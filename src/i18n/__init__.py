"""Internationalization for VideoSuite TUI.

One shared string catalog serves both interfaces (Textual TUI and
CustomTkinter GUI) plus the CLI. English is the source locale; other
locales fall back to English for any missing key.

The active locale is resolved, in order, from:
1. the ``VIDEOSUITE_LANG`` environment variable,
2. the saved ``language`` preference (see ``ui.preferences``),
3. the system locale (its base code is used when it is one of the
   supported locales, English otherwise).
"""

from __future__ import annotations

import locale as _locale_module
import os

from .de import STRINGS as _DE_STRINGS
from .en import STRINGS as _EN_STRINGS
from .es import STRINGS as _ES_STRINGS
from .fr import STRINGS as _FR_STRINGS
from .it import STRINGS as _IT_STRINGS
from .zh import STRINGS as _ZH_STRINGS

SUPPORTED_LOCALES = ("en", "es", "de", "fr", "it", "zh")
DEFAULT_LOCALE = "en"
ENV_VAR = "VIDEOSUITE_LANG"

# Each supported locale named in its own language, for selector UIs.
LANGUAGE_NAMES = {
    "en": "English",
    "es": "Español",
    "de": "Deutsch",
    "fr": "Français",
    "it": "Italiano",
    "zh": "简体中文",
}

_CATALOGS = {
    "en": _EN_STRINGS,
    "es": _ES_STRINGS,
    "de": _DE_STRINGS,
    "fr": _FR_STRINGS,
    "it": _IT_STRINGS,
    "zh": _ZH_STRINGS,
}

_active_locale: str | None = None


def _normalize(code: str | None) -> str | None:
    """Reduce a locale name like ``es_ES.UTF-8`` to its base code."""
    if not code:
        return None
    base = code.replace("-", "_").split("_")[0].strip().lower()
    return base or None


def _system_locale() -> str:
    try:
        name = _locale_module.getlocale()[0] or ""
    except Exception:
        name = ""
    base = _normalize(name)
    return base if base in SUPPORTED_LOCALES else DEFAULT_LOCALE


def resolve_locale() -> str:
    """Resolve the locale to use from env var, preference, system."""
    env_code = _normalize(os.environ.get(ENV_VAR))
    if env_code in SUPPORTED_LOCALES:
        return env_code

    pref_code = None
    try:
        from ui.preferences import get_language

        pref_code = _normalize(get_language())
    except Exception:
        pref_code = None
    if pref_code in SUPPORTED_LOCALES:
        return pref_code

    return _system_locale()


def init_locale() -> str:
    """Resolve and pin the active locale. Idempotent."""
    global _active_locale
    if _active_locale is None:
        _active_locale = resolve_locale()
    return _active_locale


def set_locale(code: str | None) -> str:
    """Pin the active locale.

    Unknown codes fall back to English. Passing ``None`` clears the
    pin so the locale is resolved again on next use.
    """
    global _active_locale
    if code is None:
        _active_locale = None
        return resolve_locale()
    normalized = _normalize(code)
    _active_locale = normalized if normalized in SUPPORTED_LOCALES else DEFAULT_LOCALE
    return _active_locale


def get_locale() -> str:
    """Return the active locale, resolving it on first use."""
    return init_locale()


def language_options() -> list[tuple[str, str | None]]:
    """Selector entries: ``(label, locale code)``, Auto first.

    The Auto entry carries ``None``: it means "no saved preference",
    so the locale falls back to the system resolution.
    """
    options = [(t("hub.language_auto"), None)]
    options.extend((LANGUAGE_NAMES[code], code) for code in SUPPORTED_LOCALES)
    return options


def t(key: str, **fmt: object) -> str:
    """Translate ``key`` into the active locale.

    Missing keys fall back to English, then to the key itself.
    ``fmt`` values are interpolated with ``str.format``.
    """
    catalog = _CATALOGS.get(get_locale(), _EN_STRINGS)
    text = catalog.get(key) or _EN_STRINGS.get(key) or key
    if fmt:
        text = text.format(**fmt)
    return text


__all__ = [
    "DEFAULT_LOCALE",
    "ENV_VAR",
    "LANGUAGE_NAMES",
    "SUPPORTED_LOCALES",
    "get_locale",
    "init_locale",
    "language_options",
    "resolve_locale",
    "set_locale",
    "t",
]
