"""Tests for the shared i18n catalogs and lookup helper."""

import string

import pytest

import i18n
from i18n.de import STRINGS as DE_STRINGS
from i18n.en import STRINGS as EN_STRINGS
from i18n.es import STRINGS as ES_STRINGS
from i18n.fr import STRINGS as FR_STRINGS
from i18n.it import STRINGS as IT_STRINGS
from i18n.zh import STRINGS as ZH_STRINGS
from ui.preferences import clear_language, get_language, set_language

CATALOGS = {
    "en": EN_STRINGS,
    "es": ES_STRINGS,
    "de": DE_STRINGS,
    "fr": FR_STRINGS,
    "it": IT_STRINGS,
    "zh": ZH_STRINGS,
}


@pytest.fixture(autouse=True)
def restore_locale():
    """Keep locale changes local to each test."""
    yield
    i18n.set_locale(None)


def _placeholders(text: str) -> list[str]:
    return sorted(name for _, name, _, _ in string.Formatter().parse(text) if name)


class TestCatalogParity:
    def test_same_key_set(self):
        for code, catalog in CATALOGS.items():
            assert set(catalog) == set(EN_STRINGS), code

    def test_all_values_are_non_empty_strings(self):
        for catalog in CATALOGS.values():
            for key, value in catalog.items():
                assert isinstance(value, str), key
                assert value.strip(), key

    def test_placeholders_match_between_locales(self):
        for code, catalog in CATALOGS.items():
            for key, en_text in EN_STRINGS.items():
                assert _placeholders(en_text) == _placeholders(catalog[key]), (
                    code,
                    key,
                )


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
        i18n.set_locale("pt")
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


class TestAllLocales:
    @pytest.mark.parametrize("code", ["en", "es", "de", "fr", "it", "zh"])
    def test_locale_activates_and_translates(self, code):
        i18n.set_locale(code)
        assert i18n.get_locale() == code
        for key in ("common.ready", "hub.select_media", "clipper.add_range"):
            assert i18n.t(key) == CATALOGS[code][key]

    @pytest.mark.parametrize(
        "code", ["de_DE.UTF-8", "fr_FR", "it-IT", "zh_CN.UTF-8", "es_ES"]
    )
    def test_system_style_codes_normalize(self, code):
        assert i18n.set_locale(code) == code.replace("-", "_").split("_")[0].lower()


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
        assert not set_language("pt", pref_file)
        assert get_language(pref_file) is None

    def test_clear_language_restores_system_resolution(self, tmp_path):
        pref_file = str(tmp_path / "preferences.json")
        assert set_language("de", pref_file)
        assert get_language(pref_file) == "de"
        assert clear_language(pref_file)
        assert get_language(pref_file) is None
        # Clearing twice is harmless.
        assert clear_language(pref_file)


class TestLanguageOptions:
    def test_options_cover_the_closed_set_with_auto_first(self):
        i18n.set_locale("en")
        options = i18n.language_options()
        assert options[0] == ("Auto (system)", None)
        assert [code for _, code in options[1:]] == list(i18n.SUPPORTED_LOCALES)
        assert [label for label, _ in options[1:]] == [
            "English",
            "Español",
            "Deutsch",
            "Français",
            "Italiano",
            "简体中文",
        ]

    def test_auto_label_is_localized(self):
        i18n.set_locale("es")
        assert i18n.language_options()[0][0] == "Automático (sistema)"

    def test_existing_preferences_keep_working(self, tmp_path):
        from ui.preferences import get_splitter_mode, set_splitter_mode

        pref_file = str(tmp_path / "preferences.json")
        assert set_splitter_mode("count", pref_file)
        assert set_language("es", pref_file)
        # Writing the language must not clobber other preferences.
        assert get_splitter_mode(pref_file) == "count"
        assert get_language(pref_file) == "es"


class TestOutputUtilsLocalization:
    def test_validate_output_path_message_is_localized(self, tmp_path, monkeypatch):
        import i18n as i18n_module
        from logic import output_utils

        monkeypatch.setattr(output_utils.os, "access", lambda p, m: False)
        target = str(tmp_path / "out")

        i18n_module.set_locale("en")
        ok, msg = output_utils.validate_output_path(target)
        assert not ok
        assert msg == f"Folder is not writable: {tmp_path}"

        i18n_module.set_locale("es")
        ok, msg = output_utils.validate_output_path(target)
        assert not ok
        assert msg == (f"La carpeta no tiene permisos de escritura: {tmp_path}")

    def test_ensure_output_dir_verbose_message_is_localized(
        self, tmp_path, monkeypatch
    ):
        import i18n as i18n_module
        from logic import output_utils

        monkeypatch.setattr(output_utils.os, "access", lambda p, m: False)
        i18n_module.set_locale("de")
        ok, msg = output_utils.ensure_output_dir_verbose(str(tmp_path))
        assert not ok
        assert msg == f"Verzeichnis nicht beschreibbar: {tmp_path}"
