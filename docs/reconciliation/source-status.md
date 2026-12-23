# Status of the sources used in the reconciliation

What each kind of source is worth when a requirement is checked. Only the first two rows are
agreed text. Everything else is a proposal, a draft, or material derived from other documents,
and is never cited as an established requirement.

| Class | Sources | Status | How the reconciliation uses it |
|---|---|---|---|
| Published standards | ISO/IEC 23009-1, ISO/IEC 23000-19, ISO/IEC 14496-12 | Published by ISO/IEC; licensed text, not available to the editors and not stored here | Cited by clause; clause numbers are re-checked against the edition the reference names |
| Published DASH-IF text | DASH-IF IOP v4.3; published parts of IOP v5; DASH-IF Timing Model ([dashif.org/Guidelines-TimingModel](https://dashif.org/Guidelines-TimingModel/), cited at commit 6202416) | Published by DASH-IF | Source of requirements that are carried over (`migrated`) |
| Agreed change request | CR Low-Latency Live r8 ("Low-latency Modes for DASH", 2020-03-27) | The cover page marks an agreed status and calls the document technically frozen. The extracted text leaves open whether the mark is on "Agreed in TF" or on "Agreed": it was agreed at least in the task force; whether DASH-IF agreed it too is to be confirmed. It is not part of a published IOP version | Cited as `Agreed change request r8`; the text can still change when it is integrated into Part 4 |
| Draft change request | CR Low-Latency Live r9 ("Fast Tune-in and Switching") | Unpublished draft | Proposals only. Not cited as a source of requirements |
| IOP v5 drafts | Part 2 and Part 4 working drafts (the `.docx` drafts and this repository's unpublished parts) | Drafts | What the reconciliation checks; not a source |
| Proposed changes | PC-P2-01 to PC-P2-08 in Part 2, each marked by an `Issue:` | Proposals of the editors; need Working Group decisions D-P2-01 to D-P2-12 | Never treated as agreed requirements; in the inventory their sentences carry `agreement: Not agreed (Part 2 draft)` or, when taken from a published guideline, "not agreed for IOP v5" |
| Schema | MPEG-DASH MPD schema, 6th edition: [MPEGGroup/DASHSchema](https://github.com/MPEGGroup/DASHSchema) at cc941bd (tag `6th_Edition`) | Maintained with ISO/IEC 23009-1. The repository's LICENSE reads: "Use of this repository and all contributions are subject to the ISO/IEC Directives including the ISO and JTC-1 Supplements". ISO's page for the schema files ([standards.iso.org](https://standards.iso.org/ittf/PubliclyAvailableStandards/MPEG-DASH_schema_files/)) permits use "in their original format without any modifications for the purposes specified in their respective ISO standard(s)". Neither grants redistribution, so the schema is not stored here | Checks schema validity (`tests/test_mpd_schema.py`): downloaded unmodified at test time, SHA-256 pinned. Most parts cite the 5th edition (2022); every example is valid or invalid alike under the 5th-edition schema. Schema validity is not IOP conformance |
| Implementations | dash.js, Shaka Player, livesim2, DASH-IF Conformance Validator | Observations from reading their source code | Evidence of practice only |
| Derived reports | `rag/reports/*` (for example the r8/r9 comparisons) | Generated from extracted text | Kept for provenance; not authoritative and not a source of requirements |
