# Status of the sources used in the reconciliation

What each kind of source is worth when a requirement is checked. Agreed text comes from the
published standards, the published DASH-IF text, the pre-published DASH-IF live2vod feature and the
agreed change request r8. Everything else is a proposal, a draft, or material derived from other
documents, and is never cited as an established requirement.

Since the IOPv5 editor directions of 2026-12-24 ([`docs/editor-candidate/EDITOR-DIRECTIONS.md`](../editor-candidate/EDITOR-DIRECTIONS.md)),
every requirement of Parts 2, 3 and 4 is classed `agreed`, `editor-resolved` or `open`. Earlier
register items are closed in [`REGISTER-RECONCILIATION.md`](../editor-candidate/REGISTER-RECONCILIATION.md);
the questions that remain are in [`OPEN-QUESTIONS.md`](../editor-candidate/OPEN-QUESTIONS.md).

| Class | Sources | Status | How the reconciliation uses it |
|---|---|---|---|
| Published standards | ISO/IEC 23009-1, ISO/IEC 23000-19, ISO/IEC 14496-12 | Published by ISO/IEC; licensed text, not available to the editors and not stored here | Cited by clause; clause numbers are re-checked against the edition the reference names |
| Published DASH-IF text | DASH-IF IOP v4.3; published parts of IOP v5; DASH-IF Timing Model ([dashif.org/Guidelines-TimingModel](https://dashif.org/Guidelines-TimingModel/), cited at commit 6202416); the pre-published DASH-IF feature "Conversion of Live Services to VoD" (Dash-Industry-Forum/DASH-IF-IOP `specs/live2vod/`, cited at commit 5618939) | Published or pre-published by DASH-IF | Source of requirements that are carried over (`migrated`) |
| Agreed change request | CR Low-Latency Live r8 ("Low-latency Modes for DASH", Live TF, 2020-03-27), public at [dashif.org/docs/CR-Low-Latency-Live-r8.pdf](https://dashif.org/docs/CR-Low-Latency-Live-r8.pdf) | The cover marks "Agreed" (not "Agreed in TF") and calls the document technically frozen; DASH-IF lists it under "Agreed Additions for Next Version". Not a published guideline: no public record of an IPR review, and none names the body that agreed it beyond the task force. Not part of a published IOP version | Cited as `Agreed change request r8`; the text can still change when it is integrated into Part 4 |
| Draft change request | CR Low-Latency Live r9 ("Fast Tune-in and Switching") | Unpublished draft | Proposals only. Not cited as a source of requirements |
| IOP v5 drafts | Part 2 and Part 4 working drafts (the `.docx` drafts and this repository's unpublished parts, including the editor's candidate of Parts 2, 3, 4, 12 and 13) | Drafts | What the reconciliation checks; not a source |
| Editor-resolved text | Text that implements the IOPv5 editor directions A to H of 2026-12-24 in Parts 2, 3, 4 and 12; the former proposals PC-P2-01 to PC-P2-08 and decision items D-P2-01 to D-P2-12 and D-P3-01 to D-P3-11 are resolved this way | Decided by the IOPv5 editor; no Working Group decision is pending for these items | Cited as `editor-resolved`, with the direction and the earlier register ID in the inventory `history`; questions that the sources cannot settle are classed `open` and listed in `OPEN-QUESTIONS.md` |
| Schema | MPEG-DASH MPD schema from [MPEGGroup/DASHSchema](https://github.com/MPEGGroup/DASHSchema): 5th edition at 169fbd3 (tag `5th-Ed`) as the primary baseline, 6th edition at cc941bd (tag `6th_Edition`) as an additional check | Maintained with ISO/IEC 23009-1. The repository's LICENSE reads: "Use of this repository and all contributions are subject to the ISO/IEC Directives including the ISO and JTC-1 Supplements". ISO's page for the schema files ([standards.iso.org](https://standards.iso.org/ittf/PubliclyAvailableStandards/MPEG-DASH_schema_files/)) permits use "in their original format without any modifications for the purposes specified in their respective ISO standard(s)". Neither grants redistribution, so the schema is not stored here | Checks schema validity (`tests/test_mpd_schema.py`): downloaded unmodified at test time, SHA-256 pinned, under both editions. Most parts cite the 5th edition (2022). Schema validity is not IOP conformance |
| Implementations | dash.js, Shaka Player, livesim2, DASH-IF Conformance Validator | Observations from reading their source code | Evidence of practice only |
| Derived reports | `rag/reports/*` (for example the r8/r9 comparisons) | Generated from extracted text | Kept for provenance; not authoritative and not a source of requirements |
