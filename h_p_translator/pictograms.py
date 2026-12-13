"""
GHS hazard pictograms and the H-statement label elements that use them.

The table in ``data/ghs_h_statements.json`` follows UN GHS Rev.10 Annex 1
and Annex 3. Where in-force EU CLP Annex I still differs (explosives and
desensitized explosives), both assignments are stored and each row names
its source. See ``data/README.md``.
"""

import json
from pathlib import Path

_PACKAGE_DIR = Path(__file__).resolve().parent
_DATA_PATH = _PACKAGE_DIR / "data" / "ghs_h_statements.json"
_PICTOGRAM_DIR = _PACKAGE_DIR / "data" / "pictograms"

# Names used on a GHS label. The symbol inside each diamond is in the data README.
PICTOGRAMS = {
    "GHS01": "Explosive",
    "GHS02": "Flammable",
    "GHS03": "Oxidising",
    "GHS04": "Gas under pressure",
    "GHS05": "Corrosive",
    "GHS06": "Acute toxicity",
    "GHS07": "Harmful/irritant",
    "GHS08": "Health hazard",
    "GHS09": "Environment",
}

# GHS 1.4.10.5.3.1: which exclamation-mark uses are dropped.
_SKIN_OR_EYE_IRRITATION = {"skin_irritation", "eye_irritation"}
_RESPIRATORY_DROPS = _SKIN_OR_EYE_IRRITATION | {"skin_sensitisation"}

# CLP Annex III effect codes. The suffix case is significant:
# H360FD is not H360Fd, and H361fd is not either of those.
_SUFFIX_BY_NUMBER = {
    "350": {"i": "i"},
    "360": {"F": "F", "D": "D", "FD": "FD", "Fd": "Fd", "Df": "Df"},
    "361": {"f": "f", "d": "d", "fd": "fd"},
}


def _load_entries():
    with _DATA_PATH.open(encoding="utf-8") as handle:
        payload = json.load(handle)
    entries = payload["entries"]
    by_code = {}
    for entry in entries:
        by_code.setdefault(entry["code"], []).append(entry)
    return entries, by_code


HAZARD_ENTRIES, _BY_CODE = _load_entries()


def _union_pictograms(rows):
    found = []
    for row in rows:
        for code in row["pictograms"]:
            if code not in found:
                found.append(code)
    return sorted(found)


H_TO_PICTOGRAM = {
    code: _union_pictograms(rows) for code, rows in _BY_CODE.items()
}


def _normalise_system(system):
    if system is None or system == "":
        return None
    key = str(system).strip().lower()
    if key not in ("ghs", "clp"):
        raise ValueError("system must be 'ghs', 'clp', or None")
    return key


def _normalise_code(code):
    """Return the canonical H-statement code, keeping CLP suffix case."""
    text = "".join(str(code).split())
    if not text or text[0] not in "Hh":
        return text.upper()
    rest = text[1:]
    index = 0
    while index < len(rest) and rest[index].isdigit():
        index += 1
    number, suffix = rest[:index], rest[index:]
    if not number:
        return text.upper()
    base = "H" + number
    if not suffix:
        return base
    table = _SUFFIX_BY_NUMBER.get(number)
    if table is None:
        return base if not suffix else base + suffix
    if suffix in table:
        return base + table[suffix]
    folded = suffix.lower()
    matches = [canonical for canonical in table if canonical.lower() == folded]
    if len(matches) == 1:
        return base + matches[0]
    # H360FD and H360Fd both fold to "fd"; do not guess.
    return base + suffix


def _coerce_codes(codes):
    """Accept one code, a comma-separated string, or a list. Split on '+'."""
    if codes is None:
        return []
    if isinstance(codes, str):
        if not codes.strip() or codes.strip().lower() == "nan":
            return []
        chunks = codes.replace(";", ",").split(",")
    else:
        chunks = list(codes)
    result = []
    for chunk in chunks:
        raw = "".join(str(chunk).split())
        if not raw or raw.upper() == "NAN":
            continue
        # Split before normalising so "H300+H310" is two codes, not one suffix.
        for piece in raw.split("+"):
            code = _normalise_code(piece)
            if code:
                result.append(code)
    return result


def _select_rows(codes, system=None):
    wanted = _normalise_system(system)
    selected = []
    for code in _coerce_codes(codes):
        for entry in _BY_CODE.get(code, []):
            if wanted is None or wanted in entry["systems"]:
                selected.append(entry)
    return selected


def _strictest_signal(words):
    """Danger overrides Warning. None is used when no signal word applies."""
    best = None
    rank = {None: 0, "Warning": 1, "Danger": 2}
    for word in words:
        if rank[word] > rank[best]:
            best = word
    return best


def _label_from_rows(rows):
    """Apply GHS pictogram and signal-word precedence to selected rows."""
    has_skull = False
    has_corrosion = False
    has_respiratory = False
    ghs07_groups = []
    pictograms = []
    signal_words = []
    for row in rows:
        signal_words.append(row["signal_word"])
        group = row.get("precedence_group") or "other"
        pictures = row["pictograms"]
        if "GHS06" in pictures:
            has_skull = True
        if "GHS05" in pictures:
            has_corrosion = True
        if group == "respiratory_sensitisation" and "GHS08" in pictures:
            has_respiratory = True
        for picture in pictures:
            if picture == "GHS07":
                ghs07_groups.append(group)
            elif picture not in pictograms:
                pictograms.append(picture)
    if has_skull:
        keep_exclamation = False
    else:
        drop = set()
        if has_corrosion:
            drop |= _SKIN_OR_EYE_IRRITATION
        if has_respiratory:
            drop |= _RESPIRATORY_DROPS
        keep_exclamation = any(group not in drop for group in ghs07_groups)
    if keep_exclamation:
        pictograms.append("GHS07")
    return sorted(pictograms), _strictest_signal(signal_words)


def _copy_row(row):
    copied = dict(row)
    copied["pictograms"] = list(row["pictograms"])
    copied["systems"] = list(row["systems"])
    return copied


def get_hazard_entries(code, system=None):
    """
    Return every class/category row for an H code.

    Parameters:
    - code: one H code, a combined code such as "H300+H310", or a list
    - system: "ghs", "clp", or None for every stored source

    A code with no pictogram has an empty ``pictograms`` list and a
    ``pictogram_note`` that says so. When categories disagree, each
    category is its own row.
    """
    return [_copy_row(row) for row in _select_rows(code, system)]


def get_pictogram_codes(h_code, system=None):
    """
    Return the pictogram codes for one H code.

    Combined codes ("H300+H310") are split. Where several categories or
    sources assign different pictograms, every assigned pictogram is
    returned; use get_hazard_entries() for the category split. GHS
    precedence is applied when a combined code brings in more than one
    hazard (see get_sds_pictograms).
    """
    pictograms, _signal = _label_from_rows(_select_rows(h_code, system))
    return pictograms


def get_signal_word(h_code, system=None):
    """
    Return "Danger", "Warning", or None for one H code.

    None means no signal word. If the code is used for more than one
    category, Danger overrides Warning. Category-by-category words are
    in get_hazard_entries().
    """
    _pictograms, signal = _label_from_rows(_select_rows(h_code, system))
    return signal


def get_pictogram_svg_path(pictogram_code):
    """
    Return the filesystem path of a packaged GHS pictogram SVG.

    Parameters:
    - pictogram_code: "GHS01" through "GHS09"
    """
    code = str(pictogram_code).strip().upper()
    if code not in PICTOGRAMS:
        raise ValueError(
            f"Unknown pictogram {pictogram_code!r}. Expected one of {', '.join(PICTOGRAMS)}."
        )
    path = _PICTOGRAM_DIR / f"{code}.svg"
    if not path.is_file():
        raise FileNotFoundError(path)
    return str(path)


def get_pictogram_svg_paths(h_code, system=None):
    """Return SVG paths for the pictograms of one H code."""
    return [get_pictogram_svg_path(code) for code in get_pictogram_codes(h_code, system)]


def get_sds_pictograms(codes, system=None):
    """
    Return the pictograms for H codes taken from one SDS.

    The list is deduplicated and ordered GHS01 to GHS09. Precedence
    follows GHS 1.4.10.5.3.1:

    - if the skull and crossbones (GHS06) applies, the exclamation mark
      (GHS07) does not appear;
    - if the corrosion pictogram (GHS05) applies, the exclamation mark
      does not appear for skin irritation or eye irritation;
    - if the health hazard pictogram (GHS08) applies for respiratory
      sensitisation, the exclamation mark does not appear for skin
      sensitisation, skin irritation or eye irritation.

    GHS07 is kept when it is still required for another hazard, for
    example acute toxicity Category 4 or specific target organ toxicity
    Category 3.
    """
    pictograms, _signal = _label_from_rows(_select_rows(codes, system))
    return pictograms


def get_sds_signal_word(codes, system=None):
    """
    Return the label signal word for H codes from one SDS.

    Danger overrides Warning (GHS 1.4.10.5.3.2). None means no signal word.
    """
    _pictograms, signal = _label_from_rows(_select_rows(codes, system))
    return signal


def get_sds_label(codes, system=None):
    """
    Return pictograms, signal word and SVG paths for an SDS.

    ``signal_word`` is "Danger", "Warning", or None.
    """
    pictograms, signal = _label_from_rows(_select_rows(codes, system))
    return {
        "pictograms": pictograms,
        "signal_word": signal,
        "svg_paths": [get_pictogram_svg_path(code) for code in pictograms],
    }


def get_pictograms(h_codes_string, system=None):
    """
    Return pictogram codes for a comma-separated string of H codes.

    Same rules as get_sds_pictograms. "H301,H315" drops GHS07 because
    GHS06 applies.
    """
    return get_sds_pictograms(h_codes_string, system)


def get_pictogram_descriptions(h_codes_string, system=None):
    """Return the pictogram names for a comma-separated string of H codes."""
    return [PICTOGRAMS[code] for code in get_pictograms(h_codes_string, system)]


def get_all_pictograms():
    """Return the nine pictogram codes and their names."""
    return PICTOGRAMS
