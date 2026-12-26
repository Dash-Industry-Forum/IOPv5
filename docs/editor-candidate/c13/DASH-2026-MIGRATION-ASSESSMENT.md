# Assessment: moving the IOP v5 development parts to ISO/IEC 23009-1:2026

Status 2026-12-26, Campaign 13. **Assessment only; no change is made.** Editor direction ED-13 D1: keep the current dated
baselines and assess the move separately. Earlier decision: D-P2-12 option (a), stay on ISO/IEC 23009-1:2022 and
ISO/IEC 14496-12:2022 (`part02-resolution-log.md`).

## Current baseline

| Part | 23009-1 citation | `[[MPEGDASH]]` references | "number unchecked" / "to be verified" |
|---|---|---|---|
| 2 (development) | biblio 2022; 1 inline `23009-1:2022` | 68 | 10 / 3 |
| 3 (development) | biblio 2022 | 3 | 2 / 0 |
| 4 (development) | biblio 2022; **4 inline `23009-1:2020/Amd.1`** (finding F-3) | 15 | 0 / 8 |
| 11 (development) | biblio 2022; 1 inline | 9 | 0 / 1 |
| 12 (development) | `#edition-model`: 5th edition baseline; 6th edition (2026) as **additional schema check** | 2 | — |
| 13 (informative) | 6th edition for the feature timeline | — | — |
| 1, 5–10 (published) | as printed in the published PDFs | — | not changed outside a maintenance line |

## What a move would involve

1. Biblio date and catalogue reference in Parts 2, 3, 4, 11 and 12 (`MPEGDASH`), together, in one change.
2. **Re-reading every ISO-dependent claim in the 2026 edition** (the V-items of the worksheet) — answers given for 2022 do not
   carry over automatically, and vice versa.
3. Re-checking every cited clause number in the 2026 edition (numbers can differ between editions).
4. Part 12: the 6th-edition schema becomes the baseline schema; examples that are valid only against the 6th edition stop being
   "additional"; `tests/test_mpd_schema.py` expectations reviewed.
5. Part 2 P2-R185 and Part 13 timeline: features introduced in the 6th edition become baseline features; each part must still say
   whether it permits them.
6. Part 4 F-3 (`2020/Amd.1` inline) is resolved either way: cite the feature by the baseline edition.

## Assessment

| Criterion | Stay on 2022 | Move to 2026 |
|---|---|---|
| Stability for implementers | stable, widely deployed | newer; tools (dashcheck embeds 6th ed.) already move |
| Verification effort | one pass (worksheet) with the 2022 text | one pass with the 2026 text, plus clause renumbering |
| Licensed text needed | 2022 (5th edition) | 2026 (6th edition) |
| Consistency with published parts | same as Parts 1, 6, 7 prose (2022) | differs from published parts until their next versions |
| New features (6th ed.) | only via the Part 12 additional schema check | available as baseline |
| Risk | citing an edition that ISO has withdrawn | renumbered clauses; schema and text must be checked against each other |

**Recommendation.** Keep 2022 for the first releases of Parts 2, 3, 4, 11 and 12 (ED-13 D1). Answer the worksheet against the
2022 text. Plan the move to 2026 as **one coordinated technical revision** of all development parts after the first releases,
with its own verification pass in the 2026 edition. A 2026 reading done now may be recorded as background for that revision,
labelled with its edition; it does not verify the 2022 citation.

**Prerequisite to decide later:** whether the licensed 2022 text is available to the editor for the verification session (see the
owner action list). If only the 2026 text is available, the editor either obtains the 2022 text or brings the move forward.
