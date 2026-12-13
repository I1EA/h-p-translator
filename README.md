# h-p-translator

Translate H and P codes to human-readable text.

## Installation

```bash
pip install h-p-translator
```

## Pictograms

Nine GHS pictograms ship inside the package as public-domain SVGs. Sources and licences are in `h_p_translator/data/CREDITS.md`. The H-code table, including rows with no pictogram, is in `h_p_translator/data/ghs_h_statements.json` and described in `h_p_translator/data/README.md`.

```python
from h_p_translator import (
    get_pictogram_codes,
    get_signal_word,
    get_pictogram_svg_path,
    get_sds_pictograms,
    get_sds_signal_word,
)

get_pictogram_codes("H225")       # ['GHS02']
get_signal_word("H225")           # 'Danger'
get_pictogram_svg_path("GHS02")   # path to the packaged SVG

get_sds_pictograms(["H300", "H315", "H410"])
# ['GHS06', 'GHS09']
# H315 would be GHS07, which is omitted because GHS06 applies

get_sds_signal_word(["H300", "H315"])
# 'Danger'  (Danger overrides Warning)
```

`get_hazard_entries("H221")` returns one row per category. Flammable gas Category 2 has no pictogram. Pass `system="ghs"` or `system="clp"` when those instruments disagree, which they do for H200–H205 and for desensitized explosives H206 and H207.

| Code | Pictogram | Name | Symbol |
| --- | --- | --- | --- |
| GHS01 | <img src="h_p_translator/data/pictograms/GHS01.svg" alt="GHS01 Explosive" width="48"> | Explosive | Exploding bomb |
| GHS02 | <img src="h_p_translator/data/pictograms/GHS02.svg" alt="GHS02 Flammable" width="48"> | Flammable | Flame |
| GHS03 | <img src="h_p_translator/data/pictograms/GHS03.svg" alt="GHS03 Oxidising" width="48"> | Oxidising | Flame over circle |
| GHS04 | <img src="h_p_translator/data/pictograms/GHS04.svg" alt="GHS04 Gas under pressure" width="48"> | Gas under pressure | Gas cylinder |
| GHS05 | <img src="h_p_translator/data/pictograms/GHS05.svg" alt="GHS05 Corrosive" width="48"> | Corrosive | Corrosion |
| GHS06 | <img src="h_p_translator/data/pictograms/GHS06.svg" alt="GHS06 Acute toxicity" width="48"> | Acute toxicity | Skull and crossbones |
| GHS07 | <img src="h_p_translator/data/pictograms/GHS07.svg" alt="GHS07 Harmful/irritant" width="48"> | Harmful/irritant | Exclamation mark |
| GHS08 | <img src="h_p_translator/data/pictograms/GHS08.svg" alt="GHS08 Health hazard" width="48"> | Health hazard | Health hazard |
| GHS09 | <img src="h_p_translator/data/pictograms/GHS09.svg" alt="GHS09 Environment" width="48"> | Environment | Environment |
