"""Pictogram files, H-code label elements, and GHS precedence."""

from pathlib import Path

import pytest

import h_p_translator
from h_p_translator import (
    H_CODES,
    H_TO_PICTOGRAM,
    PICTOGRAMS,
    get_all_pictograms,
    get_hazard_entries,
    get_pictogram_codes,
    get_pictogram_descriptions,
    get_pictogram_svg_path,
    get_pictogram_svg_paths,
    get_pictograms,
    get_sds_label,
    get_sds_pictograms,
    get_sds_signal_word,
    get_signal_word,
    translate,
)

DATA = Path(h_p_translator.__file__).resolve().parent / "data"
PICTOGRAM_DIR = DATA / "pictograms"

EXPECTED_CODES = set()
for number in (
    list(range(200, 212))
    + list(range(220, 233))
    + list(range(240, 243))
    + list(range(250, 253))
    + [260, 261, 270, 271, 272]
    + list(range(280, 285))
    + [290]
    + list(range(300, 306))
    + list(range(310, 321))
    + list(range(330, 337))
    + [340, 341, 342, 350, 351, 360, 361, 362]
    + list(range(370, 374))
    + [400, 401, 402, 410, 411, 412, 413, 420]
):
    EXPECTED_CODES.add(f"H{number}")
EXPECTED_CODES.update({
    "H350i",
    "H360F",
    "H360D",
    "H360FD",
    "H360Fd",
    "H360Df",
    "H361f",
    "H361d",
    "H361fd",
})


def _categories(code, system=None):
    return {row["category"] for row in get_hazard_entries(code, system=system)}


def test_nine_svg_files_are_packaged():
    for code in PICTOGRAMS:
        path = Path(get_pictogram_svg_path(code))
        text = path.read_text(encoding="utf-8")
        assert path.parent == PICTOGRAM_DIR
        assert path.name == f"{code}.svg"
        assert "<svg" in text
        lowered = text.lower()
        assert "red" in lowered or "#f00" in lowered or "#ff0000" in lowered
        assert "7010" not in path.name
    assert len(list(PICTOGRAM_DIR.glob("*.svg"))) == 9


def test_credits_record_source_and_public_domain_licence():
    credits = (DATA / "CREDITS.md").read_text(encoding="utf-8")
    assert "Public domain" in credits
    assert "ISO 7010" in credits
    for name in (
        "GHS-pictogram-explos.svg",
        "GHS-pictogram-flamme.svg",
        "GHS-pictogram-rondflam.svg",
        "GHS-pictogram-bottle.svg",
        "GHS-pictogram-acid.svg",
        "GHS-pictogram-skull.svg",
        "GHS-pictogram-exclam.svg",
        "GHS-pictogram-silhouette.svg",
        "GHS-pictogram-pollu.svg",
    ):
        assert f"https://commons.wikimedia.org/wiki/File:{name}" in credits


def test_every_expected_h_code_is_mapped_once_in_the_table():
    mapped = {row["code"] for row in h_p_translator.HAZARD_ENTRIES}
    assert mapped == EXPECTED_CODES
    assert len(mapped) == 95
    for code in H_CODES:
        assert code in mapped


def test_every_row_names_its_source_and_empty_pictograms_say_so():
    readme = (DATA / "README.md").read_text(encoding="utf-8")
    assert "source" in readme
    assert "No pictogram" in readme or "no pictogram" in readme
    for row in h_p_translator.HAZARD_ENTRIES:
        assert row["source"]
        assert row["signal_word"] in ("Danger", "Warning", None)
        assert set(row["pictograms"]) <= set(PICTOGRAMS)
        if not row["pictograms"]:
            assert "no pictogram" in row["pictogram_note"].lower()


def test_unambiguous_label_elements():
    assert get_pictogram_codes("H225") == ["GHS02"]
    assert get_signal_word("H225") == "Danger"
    assert get_pictogram_codes("h300") == ["GHS06"]
    assert get_signal_word("H300") == "Danger"
    assert get_pictogram_codes("H314") == ["GHS05"]
    assert get_pictogram_codes("H318") == ["GHS05"]
    assert get_signal_word("H290") == "Warning"
    assert get_pictogram_codes("H280") == ["GHS04"]
    assert get_signal_word("H280") == "Warning"
    assert get_pictogram_codes("H270") == ["GHS03"]
    assert get_pictogram_codes("H241") == ["GHS01", "GHS02"]
    assert get_pictogram_codes("H340") == ["GHS08"]
    assert get_pictogram_codes("H350") == ["GHS08"]
    assert get_pictogram_codes("H360") == ["GHS08"]
    assert "GHS06" not in get_pictogram_codes("H340")
    assert get_pictogram_codes("H420") == ["GHS07"]
    assert get_signal_word("H420") == "Warning"
    assert get_pictogram_codes("H410") == ["GHS09"]
    assert get_signal_word("H411") is None
    assert get_pictogram_codes("H411") == ["GHS09"]
    assert get_pictogram_codes("H282", system="ghs") == ["GHS02", "GHS04"]
    assert get_pictogram_codes("H305") == ["GHS08"]
    assert get_signal_word("H305") == "Warning"
    assert get_pictogram_codes("H350i") == ["GHS08"]
    assert get_signal_word("H360Fd") == "Danger"
    assert get_pictogram_codes("H361fd") == ["GHS08"]


def test_codes_with_no_pictogram_are_explicit():
    for code in ("H227", "H229", "H303", "H313", "H316", "H320", "H333", "H362", "H401", "H402", "H412", "H413", "H342"):
        rows = get_hazard_entries(code)
        assert rows, code
        assert any(not row["pictograms"] for row in rows), code
        assert any("no pictogram" in row["pictogram_note"].lower() for row in rows), code
    assert get_pictogram_codes("H227") == []
    assert get_signal_word("H227") == "Warning"
    assert get_pictogram_codes("H362") == []
    assert get_signal_word("H362") is None
    assert get_signal_word("H401") is None
    category_2 = [
        row for row in get_hazard_entries("H221") if row["category"] == "2"
    ]
    assert category_2[0]["pictograms"] == []
    assert "no pictogram" in category_2[0]["pictogram_note"].lower()
    assert get_signal_word("H221") == "Danger"


def test_rev10_and_clp_explosives_disagree_and_both_are_recorded():
    assert get_pictogram_codes("H200", system="ghs") == []
    assert get_signal_word("H200", system="ghs") is None
    assert get_pictogram_codes("H200", system="clp") == ["GHS01"]
    assert get_signal_word("H200", system="clp") == "Danger"
    assert get_pictogram_codes("H209") == ["GHS01"]
    assert get_signal_word("H209") == "Danger"
    assert get_pictogram_codes("H205", system="clp") == []
    assert get_signal_word("H205", system="clp") == "Danger"
    assert "no pictogram" in get_hazard_entries("H205", system="clp")[0]["pictogram_note"].lower()
    assert get_pictogram_codes("H204", system="ghs") == ["GHS01", "GHS07"]
    assert get_pictogram_codes("H204", system="clp") == ["GHS01"]
    assert "2C" in _categories("H204", system="ghs")
    explosive_2c = [
        row for row in get_hazard_entries("H204", system="ghs") if row["category"] == "2C"
    ]
    assert explosive_2c[0]["pictograms"] == ["GHS07"]
    assert get_pictogram_codes("H206", system="ghs") == ["GHS02"]
    assert get_pictogram_codes("H206", system="clp") == ["GHS01"]
    assert get_pictogram_codes("H208") == ["GHS02"]
    assert get_signal_word("H208") == "Warning"


def test_sds_precedence_rules():
    assert get_sds_pictograms(["H300", "H315"]) == ["GHS06"]
    assert get_sds_pictograms("H300+H317") == ["GHS06"]
    assert get_sds_pictograms(["H300", "H302"]) == ["GHS06"]
    assert get_sds_pictograms(["H300", "H420"]) == ["GHS06"]
    assert get_sds_pictograms(["H314", "H315"]) == ["GHS05"]
    assert get_sds_pictograms(["H314", "H319"]) == ["GHS05"]
    assert get_sds_pictograms(["H290", "H315"]) == ["GHS05"]
    assert get_sds_pictograms(["H314", "H317"]) == ["GHS05", "GHS07"]
    assert get_sds_pictograms(["H314", "H302"]) == ["GHS05", "GHS07"]
    assert get_sds_pictograms(["H314", "H335"]) == ["GHS05", "GHS07"]
    assert get_sds_pictograms(["H314", "H420"]) == ["GHS05", "GHS07"]
    assert get_sds_pictograms(["H334", "H317"]) == ["GHS08"]
    assert get_sds_pictograms(["H334", "H315"]) == ["GHS08"]
    assert get_sds_pictograms(["H334", "H319"]) == ["GHS08"]
    assert get_sds_pictograms(["H334", "H317", "H315"]) == ["GHS08"]
    assert get_sds_pictograms(["H334", "H302"]) == ["GHS07", "GHS08"]
    assert get_sds_pictograms(["H334", "H335"]) == ["GHS07", "GHS08"]
    assert get_sds_pictograms(["H334", "H336"]) == ["GHS07", "GHS08"]
    assert get_sds_pictograms(["H350", "H317"]) == ["GHS07", "GHS08"]
    assert get_sds_pictograms(["H300", "H334", "H317"]) == ["GHS06", "GHS08"]
    assert get_sds_pictograms(["H315", "H315", "H319"]) == ["GHS07"]
    assert get_sds_pictograms(["H241"]) == ["GHS01", "GHS02"]
    assert get_sds_pictograms(["H410", "H225", "H300"]) == ["GHS02", "GHS06", "GHS09"]


def test_danger_overrides_warning_and_none_stays_none():
    assert get_sds_signal_word(["H224", "H226"]) == "Danger"
    assert get_sds_signal_word(["H300", "H315"]) == "Danger"
    assert get_sds_signal_word(["H315", "H411"]) == "Warning"
    assert get_sds_pictograms(["H315", "H411"]) == ["GHS07", "GHS09"]
    assert get_sds_signal_word(["H411", "H412"]) is None
    assert get_sds_pictograms(["H411", "H412"]) == ["GHS09"]
    assert get_sds_signal_word(["H362", "H401"]) is None
    assert get_sds_pictograms(["H362", "H401"]) == []
    assert get_signal_word("H242") == "Danger"
    warnings = [
        row["signal_word"]
        for row in get_hazard_entries("H242")
        if row["signal_word"] == "Warning"
    ]
    assert warnings


def test_svg_paths_follow_the_h_code():
    path = get_pictogram_svg_path("ghs02")
    assert path.endswith("GHS02.svg")
    assert Path(path).is_file()
    assert get_pictogram_svg_paths("H300+H315") == [get_pictogram_svg_path("GHS06")]
    label = get_sds_label(["H225", "H315"])
    assert label["pictograms"] == ["GHS02", "GHS07"]
    assert label["signal_word"] == "Danger"
    assert [Path(item).name for item in label["svg_paths"]] == ["GHS02.svg", "GHS07.svg"]


def test_string_api_and_unknown_codes():
    assert get_pictograms("H301, H315") == ["GHS06"]
    assert get_pictogram_descriptions("H225") == ["Flammable"]
    assert get_all_pictograms()["GHS03"] == "Oxidising"
    assert get_pictograms("") == []
    assert get_pictograms("nan") == []
    assert get_pictogram_codes("H999") == []
    assert get_signal_word("H999") is None
    assert get_hazard_entries("H999") == []
    assert H_TO_PICTOGRAM["H300"] == ["GHS06"]
    assert H_TO_PICTOGRAM["H205"] == []
    assert H_TO_PICTOGRAM["H340"] == ["GHS08"]
    with pytest.raises(ValueError):
        get_pictogram_svg_path("GHS99")
    with pytest.raises(ValueError):
        get_pictogram_codes("H225", system="osha")


def test_existing_translation_still_works():
    assert translate("H301") == "Toxic if swallowed"
    assert translate("P102") == "Keep out of reach of children"
