# Part 9 (Text): comparison with version 5.0.0

**Result:** the text follows the published version 5.0.0 word for word, with the same clause order and clause numbers. All 27 sentences with modal verbs are identical. The editor has not yet confirmed the comparison.

| Source | |
|---|---|
| Published version | DASH-IF IOP-9 V5.0.0 (2022-01), [PDF](https://dash-industry-forum.github.io/docs/IOP-Guidelines/DASH-IF-IOP-Part9-v5.0.0.pdf), 12 pages |
| Earlier draft | `specs/part09-text` at commit 637da81 |
| Compared on | 2026-12-21, with `compare_published.py` and by eye, page by page |

Files: [differences](differences.md), [defects in the published text](defects.md), [text moved out](proposals.md), and the four CSV files.

## How the numbers were checked

`publication/parts.yaml` does not enable the template for Part 9, so `build_all.py --template` has no effect here. The comparison used a build with the template switched on by a temporary script outside the repository. In that build the clause and table numbers are the same as in the PDF. In the normal build the IPR clause has number 1, so every clause number is one higher.

In `clauses.csv`, clause 3.1 shows 90 %. The six defined terms are in the HTML, but the tool does not read them, because it drops every element whose class contains `dfn-panel`, including `dfn-paneled`. In `figures.csv`, the eight "check" lines are text such as "Table 13." and not captions.

## Anchors

| Anchor | Now |
|---|---|
| `codecs-cea608` | Kept. It is clause 5.1.2.2, "CTA 608/708", the target for Part 7 |
| `codecs-imsc1` | Removed; see proposals P9-7. Nearest clause: `text-cmaf-media-profiles` |
| `text-adaptation-set` | Removed; see P9-2. Nearest clause: `text-tracks` |
| `terms-general` | Removed; use `terms` |
| `requirements`, `open-issues` | Removed; internal notes |
| Generated anchors: `issues-index`, `issue-0a529508`, `issue-ca4bbd9a`, `example-e284c9c7`, `biblio-dvbdash`, `biblio-smpte2052-10`, `biblio-smpte2052-11` | Removed |
| `definitions`, `exec_summary`, `normative-references`, `informative-references`, `symbols`, `video-tracks-general`, `t_text_media_profiles`, `t_text_adaptationset_attr_elem`, `t_video_adaptationset_attr_elem`, `biblio-dashif-iop5-part2` | New |

`symbols-abbreviations` is kept for clause 3.3, "Abbreviations".

## Examples and tests

No example file was changed or removed. The specification text never showed the MPD files in `examples/`, so no informative annex was needed. `tests/executable-examples.yaml` has only two backlog entries for Part 9, WebVTT and IMSC playback.

The examples and the validator follow the older text in some points:

- `valid-cea708-service.mpd` and the two `invalid-cea708-…` files use `urn:scte:dash:cc:cea-708:2015`, which v5.0.0 does not have.
- `tools/validation/validate_part9_text_mpd.py` accepts the CEA-708 scheme, `application/ttml+xml` and `text/vtt`.
- The validator gives a warning when `@lang` or `Accessibility` for captions is missing. The published text says "shall" for both.

## Open

1. The editor confirms the comparison.
2. The Working Group decides on the [proposals](proposals.md) and the [defects](defects.md).
3. Align the examples and the validator with v5.0.0.
4. Enable the template for Part 9 in `publication/parts.yaml`.
