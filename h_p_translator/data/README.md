# H-statement label elements

`ghs_h_statements.json` maps each H statement code from H200 through H420 onto its pictogram code or codes, signal word (`Danger`, `Warning`, or `null` for none) and hazard class/category.

Each row has a `source` field. That field is the instrument the row follows:

- **UN GHS Rev.10 Annex 1 and Annex 3; EU CLP Annex I** — GHS Rev.10 and in-force EU CLP assign the same pictogram and signal word.
- **UN GHS Rev.10 Annex 1 and Annex 3 (this category is not used in EU CLP)** — the category is in GHS Rev.10 only. This covers flammable liquid Category 4 (H227), acute toxicity Category 5 (H303, H313, H333), skin irritation Category 3 (H316), eye irritation Category 2B (H320), aspiration Category 2 (H305), acute aquatic Categories 2 and 3 (H401, H402), and chemicals under pressure (H282, H283, H284).
- **UN GHS Rev.10 Annex 1 and Annex 3** — used for the Rev.10 explosives categories (H204 Category 2B and 2C, H209, H210, H211) that in-force CLP has not adopted.
- **EU CLP Annex I Table 2.1.2 (in force)** — division-based explosives that GHS Rev.10 deleted (H200, H201, H202, H203, H204 Division 1.4, H205).
- **UN GHS Rev.10 Annex 3 Table A3.1.1** — H200, H201, H202, H203 and H205 are deleted. Those rows assign no pictogram.
- **UN GHS Rev.10 Table 2.17.2** and **EU CLP Annex I Table 2.17.2** — desensitized explosives. Rev.10 uses the flame for Categories 1 to 4. In-force CLP still uses the exploding bomb for Categories 1 to 3 and the flame for Category 4.
- **EU CLP Annex III** — route and effect codes H350i, H360F, H360D, H360FD, H360Fd, H360Df, H361f, H361d and H361fd. They use the same pictogram and signal word as H350, H360 or H361.
- **Not a hazard statement in UN GHS Rev.10 or EU CLP** — H342, which this library already lists. No pictogram is assigned.

EUH supplemental statements are not in this table. This library's statement lists do not include them, and they are not GHS pictogram codes.

Combined statements in GHS Annex 3 (for example H300+H310) are not separate rows. The library splits them on `+` and applies the label elements of each part, including the precedence rules.

Where one code covers more than one category, there is one row per category. `pictograms` is empty, and `pictogram_note` says **no pictogram**, when that category has no symbol.

## Codes and categories with no pictogram

| Code | Category | Signal word | Why there is no pictogram |
| --- | --- | --- | --- |
| H200, H201, H202, H203 | deleted in GHS Rev.10 | none | Deleted in Rev.10. In-force CLP still assigns the exploding bomb; see the CLP rows. |
| H205 | deleted in GHS Rev.10 | none | Deleted in Rev.10. |
| H205 | Division 1.5 (CLP) | Danger | CLP assigns no symbol to Division 1.5. |
| H221 | Flammable gas Category 2 | Warning | No symbol in GHS Rev.10 or CLP. Category 1B uses the flame. |
| H227 | Flammable liquid Category 4 | Warning | No symbol. Not used in CLP. |
| H229 | Aerosol Category 3 | Warning | No symbol. Categories 1 and 2 carry the flame on H222 or H223. |
| H303, H313, H333 | Acute toxicity Category 5 | Warning | No symbol. Not used in CLP. |
| H316 | Skin irritation Category 3 | Warning | No symbol. Not used in CLP. |
| H320 | Eye irritation Category 2B | Warning | No symbol. Not used in CLP. |
| H342 | not a GHS or CLP code | none | Not assigned. |
| H362 | Effects on or via lactation | none | No symbol and no signal word. |
| H401, H402 | Acute aquatic Categories 2 and 3 | none | No symbol and no signal word. Not used in CLP. |
| H412, H413 | Long-term aquatic Categories 3 and 4 | none | No symbol and no signal word. |

H411 (long-term aquatic Category 2) does have the environment pictogram and has no signal word.

Explosives Division 1.6, self-reactive Type G and organic peroxide Type G have no H statement and no label elements, so they are not rows.

Pictogram files and their licences are in [CREDITS.md](CREDITS.md).
