# Part 7: editorial work items

Found when the Bikeshed edition was compared with the published v5.1.0 (2026-11-24). They were filed as issues on 2026-12-21. They exist in the agreed text and were left unchanged in pull request #108. None of them reopens an agreed technical decision.

Clause numbers are those of the published PDF. In the current web layout they are one higher.

| ID, issue | Work item | Where | Proposed change | Who decides |
|---|---|---|---|---|
| P7-E1, [#111](https://github.com/Dash-Industry-Forum/IOPv5/issues/111) | Clause references are out of date | See the table below | Replace typed numbers with links to the clause | Editor; two cases need the author |
| P7-E2, [#112](https://github.com/Dash-Industry-Forum/IOPv5/issues/112) | The same Role scheme is used with two spellings: `captions` for `Accessibility`, `caption` for `Role` | 5.3, attribute table | Use the spelling defined in the MPEG-DASH Role scheme in both places | Editor, after checking ISO/IEC 23009-1 |
| P7-E3, [#113](https://github.com/Dash-Industry-Forum/IOPv5/issues/113) | Terms and Symbols announce a list, but the list is empty | 3.1, 3.2 | Add the entries, or write that there are none | Editor |
| P7-E4, [#114](https://github.com/Dash-Industry-Forum/IOPv5/issues/114) | The introduction calls the series "IOP V5.0.0" | Introduction | "IOP v5", because each part has its own version | Editor |
| P7-E5, [#115](https://github.com/Dash-Industry-Forum/IOPv5/issues/115) | Part 1 still describes Part 7 as covering "H.264/AVC, H.265/HEVC, and other video codecs" | Part 1, description of Part 7 | Use the Part 7 scope: CMAF media profiles and DASH signalling for video | Part 1 editor |
| P7-E6, [#116](https://github.com/Dash-Industry-Forum/IOPv5/issues/116) | Citation numbers in the PDF do not match its reference list ([12] to [14], [21], [x]) | Published PDF only | Correct in the next PDF. The web edition cites by name | Editor |
| P7-E7, [#117](https://github.com/Dash-Industry-Forum/IOPv5/issues/117) | `@schemIdUri` instead of `@schemeIdUri`; the codec link leads to the text page instead of the video page | Published PDF only | Already correct in the web edition. Correct in the next PDF | Editor |

## P7-E2 in detail

Besides the spelling, two more points came up when the issue was written. The text requires `@value` "caption" for open or closed *signing*, although the list above it contains `sign`. It also announces two accessibility schemes and lists one. The first point changes a "shall" and needs a Working Group decision. The same text is in v5.0.0.

## P7-E1 in detail

Cause: v5.0.0 had a clause 5.1 "File format track definition", which v5.1.0 removed. The following clauses moved up by one; the typed references did not.


| Text | Reference now | Should probably be |
|---|---|---|
| CMAF track definition: "ISO BMFF track defined in subclause 5.1" | 5.1, which is the same clause | The target was removed in v5.1.0. **Ask the author** |
| CMAF switching set definition: "CMAF track … specified in subclause" | 5.2 | 5.1 |
| Playback requirements: "CMAF switching set as defined in subclause" (twice) | 5.3 | 5.2 |
| HDR dynamic mapping: "parameters in clause" | 5.5.1 | 5.4.1 or 5.4.2. **Ask the author** |
| Metadata mapping for capability discovery (twice) | 5.5.2 | 5.4.2 |
| Descriptor table: "presence of HDR dynamic metadata" | 5.5.2 | 5.4.3 |
| `Accessibility`: "when CEA-608 is used as defined in clause" | 6.4.3.3, which does not exist | Probably Part 9, clause 5.1.2.2 |

These corrections would give version 5.1.1.

## Existing issues to review

Issue #92 (HEVC levels for 4K and HD) and issues #45 and #64 (VVC, duplicates of each other) assume that Part 7 defines requirements for specific codecs. Version 5.1.0 does not. The Working Group could close them or move them to the codec registry.

## Open topics formerly listed in the web edition (FR-05)

Until Campaign 12, the web edition had an extra subclause "Document Status" in Annex A with the table
"Part 7 open issues and topics to progress". The published 5.1.0 PDF has no such subclause, so it was
removed from the reproduction (editor decision FR-05). The topics stay open here and in the issue tracker:

| Topic (as listed in the removed table) | Status | Issue |
|---|---|---|
| New video codec description: VVC | Open | [#45](https://github.com/Dash-Industry-Forum/IOPv5/issues/45) (open; #64 is a closed duplicate) |
| New video codec description: AV1 | Open | No issue yet. To be filed by the editor if the topic is kept |
| Dolby Vision | Open | [#47](https://github.com/Dash-Industry-Forum/IOPv5/issues/47) (open; #66 is a closed duplicate) |

Issues #111 to #117 are editorial points of the published text and do not cover these topics. The full
list of open Part 7 issues is in the issue tracker (label prefix "[Part 7]") and in project 33 of the
Dash-Industry-Forum organisation.
