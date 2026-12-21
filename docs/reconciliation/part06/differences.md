# Part 6: remaining differences from version 5.1.0

There is no agreed change. Clause numbers are those of the PDF. R numbers are those of `requirements.csv`.

## Sentences with modal verbs

| R | Clause | Published | Draft | Class |
|---|---|---|---|---|
| R032, R036 | 5.2, 5.3 | "clauses 7.5 and 8"; "clause 7.5" | Generated links | Editorial |
| R071, R107, R135, R136 | 7.3, 8, 11.3, 11.4 | "clause 7.5", "clause 10", "clause 8", "clause 10" | Generated links | Editorial |
| R070, R072 | 7.3 | `dashif:Laurl`, `dashif:Authzurl` | `Laurl`, `Authzurl` | Editorial; prefix dropped |
| R074 | 7.3 | Example has `value="FirstDRM 2.0"` | `value="FirstDRM2"` | Lost by mistake, example only. The sentence after the example is the same; the tool joined it to the example |
| R078 | 7.3 | "If using W3C EME [8]" | Link only | Editorial |
| R084 | 7.3 | "MDP" | "MPD" | Editorial; typing error corrected |
| R092 | 7.4 | `<Representation …></Representation>` | `<Representation …/>` | Editorial; same XML. The sentence before the example is the same |
| R100 | 8 | "contentID" | "content ID" | Editorial |
| R105 | 8 | "the default KIDs signaled in the MPD" | "the `default_KID` signaled in the MPD" | Editorial; plural became singular |
| R106 | 8 | "MDP" | "MPD" | Editorial; typing error corrected |
| R117 | 9.3 | "one PSSH boxes" | "one PSSH box" | Editorial; grammar corrected |
| R132 | 10 | Example has `value="DRMNAME version"` | `value="DRMNAME"` | Lost by mistake, example only. The sentences are the same; the tool joined them to the example |
| R134 | 11.2 | "DASH-IF IOP part 1 [5] and part 2 [6]" | Links only | Editorial |

## Other differences

| # | Place | Difference | Class |
|---|---|---|---|
| 1 | Executive summary | Missing | Lost by mistake |
| 2 | 2, References | The clause is missing. The generated list at the end replaces it, but without the introductory texts | Lost by mistake |
| 3 | 3.2, Symbols | "Void." is missing, so Abbreviations is 3.2 instead of 3.3. "symbols" is also missing in the title of clause 3 | Lost by mistake |
| 4 | 7.3, two MPD examples | In the second PlayReady `cenc:pssh` value (KID `UZ4Ci2rV…`) one letter "A" is missing: `…ASwBJAEQ` + `PgBVAFo…` instead of `…ASwBJAEQAPgBVAFo…`. The value is no longer valid Base64. The value in the PDF decodes correctly | Lost by mistake |
| 5 | Annex A (normative), XML schema | It is clause 5.5 in the draft, not an annex. Text and schema are the same. 5.1 links to 5.5 and drops the word "only" in "The following is only …" | Editorial, but the annex is marked normative in the PDF |
| 6 | Annex B, Change History | Clause 13 in the draft, with two rows about the draft and other column titles | Editorial |
| 7 | Clause 12, "Open Issues and Work Items" | Only in the draft; internal notes, partly out of date | Not specification text |
| 8 | Figure 1 | See below | To decide |
| 9 | Figure 2 | See below | To decide |
| 10 | Figure 3 | See below | To decide |
| 11 | 4.1, 4.2, 9.4 | "Figure 1", "Figure 2", "Figure 3" in the text became "the following figure" or "the figure below" | Editorial |
| 12 | 4.3 | "See clause 0" links to 7.4 | Editorial; broken reference corrected |
| 13 | 4.2, 10 | "W3C EME [8]" became a link only | Editorial |
| 14 | 7.3 | "Multiple `dashif:Laurl` or `dashif:Certurl` …" without the prefix | Editorial |
| 15 | 7.3 | The page shows `\<systemid\>` with backslashes, twice | Lost by mistake; markup error |
| 16 | 8, 11.7 | "a DRM system defined by W3C in [8]" lost "by W3C" (8); "in the MPD `Laurl`" lost "MPD" (11.7) | Lost by mistake |
| 17 | 9.3 | `@cenc:default_KID` became `default_KID` | Lost by mistake |
| 18 | 7.2, 7.5, 9.3, 11.5, 11.6, 11.7 | Colons, full stops and quotation marks | Editorial |
| 19 | 3.3 | Header row "Abbreviation, Meaning" added | Editorial |
| 20 | Bibliography: editions | Published: ISO/IEC 23001-7:2023, 23000-19:2020, 14496-12:2020, CTA-5007-B April 2025. Draft: 2016, 2024, 2024, 2018. Only ISO/IEC 23009-1:2022 is the same | Lost by mistake; changes which edition applies |
| 21 | Bibliography: addresses | Parts 1 and 2 have the address `https://www`. Published: `https://dashif.org/guidelines/iop-v5/` | Lost by mistake |
| 22 | IPR text, foreword, modal verbs | Shared text for all parts; the foreword and the last IPR paragraph are missing | Lost by mistake, in the shared text |
| 23 | Modal verbs | `shall`, `should` and `may` are not marked with `modal-keyword` | Markup rule not yet applied |
| 24 | Figures | No alternative text; no `Table` caption for the abbreviations | Markup rule not yet applied |

## Figures

The captions are the same. The drawings are not.

| Figure | PDF | Draft |
|---|---|---|
| 1, 4.1 | Eight boxes | Same boxes and arrows, but an extra frame "Data protected by DRM system" around media platform, DRM system and content keys. Other labels: "Provide encrypted segments/samples" (PDF "Provides encrypted segments"), "Activate / Provide licenses" (PDF "Provides license"), "Get MPD / Get segments" (PDF "Get MPD and segments") |
| 2, 4.2 | "Solution-specific logic and conf", "Media Player" | "Solution-specific logic and configuration", "Media playback", and an extra frame "Libraries" around the DASH client |
| 3, 9.4 | Eight key periods in three rows; "Need a license" with an arrow to the start of rows 2 and 3 | A title line, other colours and other periods. "License request" is a box and an arrow that lead to the start of rows 2 and 3 |
