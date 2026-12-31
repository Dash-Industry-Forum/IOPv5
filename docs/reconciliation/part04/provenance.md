# Part 4: provenance of the migrated text

This page keeps the research provenance of Part 4 outside the specification sources. Until
Campaign 11 it was held in an HTML comment at the top of
`specs/part04-live-low-latency/02-low-latency.inc.md` and in an image manifest in
`specs/part04-live-low-latency/Images/`. Both named paths of the local authoring workspace
(`rag/`), which must not appear in the publication sources. The specification sources now
point here.

Nothing on this page is normative. The requirement inventory of Part 4 with the source of
every requirement sentence is `requirements.yaml` (see `traceability.md`).

## Clause "Low-Latency Live Services" (`02-low-latency.inc.md`)

| Item | Value |
|---|---|
| Source document | Agreed DASH-IF IOP v5.0 Part 4 draft, revision r1 (Word file `DASH-IF-IOPv5.0-Part4-DRAFT - r1.docx`), clause 6 |
| Location in the authoring workspace | `rag/corpus/drafts/DASH-IF-IOPv5.0-Part4-DRAFT - r1.docx` (gitignored by the access policy; not public) |
| Source id in the local index | `dashif-iop-v5-part4-draft-r1` |
| Chunk ids | `dashif-iop-v5-part4-draft-r1#102..#147` |
| Grounding | Migrated with the local RAG index (`rag/indexes/index.json`), as described in `AGENTS.md` |
| Image manifest of the source | [`dashif-iop-v5-part4-draft-r1-images.md`](dashif-iop-v5-part4-draft-r1-images.md), written by `rag/tools/extract_images.py` |

Editorial notes of the migration, as recorded in the source comment at dc8c258:

- OCR artefacts from the source DOCX were corrected.
- Normative keywords (shall/should/may) were preserved from the source.
- Tables and figures from the source were marked as Issue placeholders pending image and
  table triage. The fast tune-in sequence (`#ll-fast-switching`) was redrawn as Mermaid from
  the corresponding source figure.
- Reconciled on 2026-12-21 with the DASH-IF change request "Low-Latency Modes for DASH", r8
  (2020-03-27): lost requirements of r8 clauses 9.X.3 to 9.X.6 were restored with r8's words.
  Every difference is in this folder ([README](README.md)).
- Editor's candidate 0.5 (2026-12-24, editor directions D, E and G): r8 contradictions
  resolved (see `#ll-r8-reconciliation`), availability rules for chunked delivery,
  presentation latency computation, ProducerReferenceTime placement and linkage, service
  description placement, latency control and failover restored. Record:
  `docs/editor-candidate/part04-resolution-log.md`.

The source comment as it read at dc8c258:

```text
Low-Latency Live Services — migrated from
rag/corpus/drafts/DASH-IF-IOPv5.0-Part4-DRAFT - r1.docx (clause 6),
grounded via the local RAG index.
Provenance: dashif-iop-v5-part4-draft-r1#102..#147
```

## Other provenance comments of Part 4

These comments stay in the sources, because they name no workspace path:

| File | Provenance |
|---|---|
| `00-live-services.inc.md` | `dashif-iop-v4-3#91..#174`; `dashif-iop-v5-part4-draft-r1#30..#100`; `iso-iec-23009-1-2026` (UTCTiming, MPD@type, segment availability) |

## Reader-visible pointers removed in Campaign 11

The built Part 4 pointed readers to internal working notes. The pointers were replaced by
neutral wording; the notes themselves are unchanged:

| Clause | Former pointer | Now |
|---|---|---|
| `#ll-introduction` | `Images/dashif-iop-v5-part4-draft-r1-images.md` | "Tables and figures of that draft that are not reproduced in this clause are pending editorial triage." |
| `#ll-fast-switching` | `Images/dashif-iop-v5-part4-draft-r1-images.md` | "redrawn as Mermaid from the corresponding figure of the source draft" |
| `#change-history`, 0.5 | `docs/editor-candidate/part04-resolution-log.md` | removed |
| `#change-history`, Part 2 reconciliation | `docs/editor-candidate/p2-p4-consistency.md` | removed |
| `#change-history`, review corrections | `docs/editor-candidate/review-fixes-p4.md` | removed |

## Note on regeneration

`rag/tools/extract_images.py` writes its manifest to `specs/<part>/Images/`. If it is run again
for this source, move the new manifest here; the build does not read it
(`publication/tools/build_all.py` skips `.md` files in image folders, and
`publication/tools/check_independence.py --part part04-live-low-latency` records no read of it).
