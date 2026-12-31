# Feature timeline of ISO/IEC 23009-1: sources and corrections

Checked on 2026-12-21. Applies to `rag/features/feature-inventory.yaml` (`dash_editions`) and the timeline in Part 13.

## Reference

The current edition is ISO/IEC 23009-1:2026 (6th edition). The timeline cites published editions only.

| Edition | Date | Source |
|---|---|---|
| 1st | 2012 | Catalogue listings (ANSI) |
| 2nd | 2014-05 | IEC preview |
| 3rd | 2019-08 | Catalogue listing |
| 4th | 2019-12 | ANSI preview, CSA; withdrawn according to ISO |
| 5th | 2022-08 | IEC/VDE preview, catalogue listings |
| 6th | 2026-07 | ISO listing (Edition 6, 2026-07); BSI (14 July 2026) |

The 3rd and 4th editions are both called ISO/IEC 23009-1:2019. The dates come from listings, not from the texts.

## Method

`tools/reconciliation/check_dash_editions.py` compares each listed element and attribute with the MPD schemas that MPEG publishes for each edition and amendment (https://github.com/MPEGGroup/DASHSchema). An item that an amendment added is listed under the next edition, with the amendment as a comment.

Limits:

- A schema is not the edition text. The 4th edition is the schema of its FDIS; the 6th-Ed branch may contain later corrections.
- Features that the schema does not show, such as descriptor schemes, are marked "not checked".
- No clause numbers are given: they have not been checked against the texts.

## Corrections

| Item | Before | After |
|---|---|---|
| 6th edition | ISO/IEC 23009-1:2025 | ISO/IEC 23009-1:2026 |
| 4th edition | "2020 revision" | ISO/IEC 23009-1:2019 |
| `SegmentBase@timeShiftBufferDepth` | 3rd | 1st: in the 1st schema, absent from the 2nd and 2nd Amd 1 schemas, again from 3rd; text not checked |
| `MPD.EssentialProperty`, `MPD.SupplementalProperty`, `Period.SupplementalProperty` | 2nd | 3rd, via 2nd edition Amd 1 |
| `MPD.UTCTiming` | 3rd | 3rd, via 2nd edition Amd 1 |
| `SegmentTimeline.S@n` | 2nd and 3rd (listed twice) | 3rd, via 2nd edition Amd 1 |
| `MPD.PatchLocation`, `RepresentationBase.Resync`, `RepresentationBase.OutputProtection`, `ContentProtection@ref`, `@refId`, `@robustness` | 5th | 5th, via 4th edition Amd 1 |
| `Event.SelectionInfo` | 6th | 6th, via 5th edition Amd 1 |
| `Representation@tag` | name | `RepresentationBase@tag` |
| `MultiSegmentBase@endNumber`, `SegmentTemplate@tolerance` | names | `MultipleSegmentBase@endNumber`, `MultipleSegmentBase@tolerance` |
| `SegmentTemplate.Pattern`, `SegmentTemplate.S@p`, `@pE`, `@ssp` | names | `SegmentTimeline.Pattern`, `SegmentTimeline.S@p`, `@pE`, `@ssp` |
| Clause numbers of the timeline | given | removed until checked |

Not checked: the "4th" in the row "Availability Time Offset" (the schema shows the attribute from the 2nd edition on), "Supplementary video services" and "EDRAP/ESR".
