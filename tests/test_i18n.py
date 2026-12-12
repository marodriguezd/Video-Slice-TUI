"""Tests for the shared i18n catalogs and lookup helper."""

import string

import pytest

import i18n
from i18n.en import STRINGS as EN_STRINGS
from i18n.es import STRINGS as ES_STRINGS
from ui.preferences import get_language, set_language

CATALOGS = {"en": EN_STRINGS, "es": ES_STRINGS}


@pytest.fixture(autouse=True)
def restore_locale():
    """Keep locale changes local to each test."""
    yield
    i18n.set_locale(None)


def _placeholders(text: str) -> list[str]:
    return sorted(name for _, name, _, _ in string.Formatter().parse(text) if name)


class TestCatalogParity:
    def test_same_key_set(self):
        assert set(EN_STRINGS) == set(ES_STRINGS)

    def test_all_values_are_non_empty_strings(self):
        for catalog in CATALOGS.values():
            for key, value in catalog.items():
                assert isinstance(value, str), key
                assert value.strip(), key

    def test_placeholders_match_between_locales(self):
        for key, en_text in EN_STRINGS.items():
            assert _placeholders(en_text) == _placeholders(ES_STRINGS[key]), key


class TestLookup:
    def test_english_is_the_source_locale(self):
        i18n.set_locale("en")
        assert i18n.t("hub.select_media") == EN_STRINGS["hub.select_media"]

    def test_spanish_locale_returns_spanish(self):
        i18n.set_locale("es")
        samples = {
            "common.ready": "Listo",
            "common.browse": "Examinar",
            "app.quit": "Salir",
            "dialog.cancel": "Cancelar",
            "compressor.add_files": "Añadir archivos",
        }
        for key, expected in samples.items():
            assert i18n.t(key) == expected

    def test_unknown_locale_falls_back_to_english(self):
        i18n.set_locale("fr")
        assert i18n.get_locale() == "en"
        assert i18n.t("common.ready") == EN_STRINGS["common.ready"]

    def test_missing_key_falls_back_to_key_itself(self):
        i18n.set_locale("es")
        assert i18n.t("no.such.key") == "no.such.key"

    def test_interpolation(self):
        i18n.set_locale("es")
        assert i18n.t("merger.added_videos", count=3) == ES_STRINGS[
            "merger.added_videos"
        ].format(count=3)
        i18n.set_locale("en")
        assert i18n.t("clipper.range_added", idx=2) == "Range #2 added"

    def test_env_var_override(self, monkeypatch):
        monkeypatch.setenv(i18n.ENV_VAR, "es_ES.UTF-8")
        i18n.set_locale(None)
        assert i18n.get_locale() == "es"
        assert i18n.t("common.ready") == "Listo"


class TestLanguagePreference:
    def test_roundtrip(self, tmp_path):
        pref_file = str(tmp_path / "preferences.json")
        assert get_language(pref_file) is None
        assert set_language("es", pref_file)
        assert get_language(pref_file) == "es"
        assert set_language("en", pref_file)
        assert get_language(pref_file) == "en"

    def test_invalid_language_rejected(self, tmp_path):
        pref_file = str(tmp_path / "preferences.json")
        assert not set_language("fr", pref_file)
        assert get_language(pref_file) is None

    def test_existing_preferences_keep_working(self, tmp_path):
        from ui.preferences import get_splitter_mode, set_splitter_mode

        pref_file = str(tmp_path / "preferences.json")
        assert set_splitter_mode("count", pref_file)
        assert set_language("es", pref_file)
        # Writing the language must not clobber other preferences.
        assert get_splitter_mode(pref_file) == "count"
        assert get_language(pref_file) == "es"
