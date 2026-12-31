# Campaign 10, workstream E (Part 12 media): report

Branch `campaign10/part12-media` from 04e76b2. Local commits only (nothing pushed, filed or commented).

## Commits

| commit | content |
|---|---|
| 6f50ab1 | Conformance Software mapping (code reading of 59d220b) of the 136 statements campaign 9 left unassessed; real-media vector generator |
| 4ff3942 | media vector index kept LF (generated file); snapshot commit of campaign 10 |
| 68bd16e | deterministic vectors (box times zeroed), AAC edit list removed in live packages, @sar/@maxWidth, InbandEventStream on LL vectors; `import-campaign` reads `tools/vectors-media.tsv`; tests |
| d9c66e7 | campaign 10 imported (`docs/reconciliation/part12/campaign10/`, campaigns.csv row 10); run lists read without CSV quoting so module lists are recorded in full |
| 5b34315 | Part 12 revision 0.10 (vector model, crosswalk basis, tool evidence, revision history; no statement changed); READMEs; `validator-defects-draft.md` |

## Results

- Assessed statements: before 331 of 467 active (136 not assessed: no mapping, or added or
  revised since campaign 9); after 467 of 467, all at their current revision (campaign 10, commit 4ff3942).
- Coverage buckets of the 467 (crosswalk): both 137, Conformance only 9, dashcheck only 33, neither 114, outside 174
  (before: both 78, 4, 11, 69, 169, not assessed 136).
- The 136 by theme (bucket after; executed Conformance/dashcheck): segment addressing 24 (both 5, dc-only 7,
  conf-only 1, neither 8, outside 3; 2/9); timestamps 10 (5, 3, 1, 1; 2/5); switching 1 (both; 1/1); indexing 11
  (both 8, dc-only 1, neither 2; 4/9); live-to-VoD 1 (dc-only; 0/0); prft 15 (both 2, 1, 1, neither 11; 3/3);
  edit lists 0; others 74 (both 38, 9, 2, neither 23, outside 2; 20/40).
- Media vectors: 40 (13 conforming, 27 negative, 76 MB, byte-deterministic). Of the 27 defects the Conformance
  Software detected 2, dashcheck 13, neither 14 (prft, lmsg, alignment, live-to-VoD, elst+prft, three sidx fields,
  Period start).
- Disagreeing pairs (1,189) by cause: Conformance defect 708, dashcheck defect 36, IOP spec issue 0 (+1 unmapped row,
  S-1), vector defect 3 (V-1), scope 182 (low-latency applicability 127, editor-resolved/older text 40, advisory 15),
  coverage gap 134, mapping granularity 114, consistent with rejection 12. 0 unattributed.
- New defect drafts (unfiled): C10-CS-1 (Conformance CMAF sidx single-fragment check tests only the reference type),
  C10-DC-1 (dashcheck ATO=0 message), C10-DC-2 (dashcheck: Segments wholly after the Period end dropped without a
  finding); 8 coverage requests; S-1 on hold.

## Gates and build

- `gates.sh`: all 15 gates rc=0 (workflows, release_gate, restore, links, inventory_check, inventory_tests,
  part02_inventory, build, build_template, mpd, poc, schema, mcp, part12_catalogue, part13_inventory).
- `part12_catalogue.py check`: 0 problems; `feature-inventory-review.py --check`: rc=0 (stable after two rounds).
- Part 12 HTML and PDF (65 pages) built with `--die-on warning`.

## Environment

- Validator outputs, comparison and provenance: owner's assets `campaign10/validator-comparison/` (SHA256SUMS);
  vectors: `campaign10/vectors/` (SHA256SUMS, README.md, generator and router copies).
- Conformance image rebuilt with the campaign 9 build script (59d220b), image ID sha256:6a09cc4e…; removed at the
  end. Test-environment adjustment: local W3C xlink/xml schema copies mounted after www.w3.org rate-limited the
  schema import (COMPARISON.md, "Environment changes").
- Disk: 33 GiB free at the end (never below 20 GiB).

## Issue monitoring (read-only, 2026-12-25)

DASH-IF-Conformance #786 to #794: no new replies (#786 and #794 carry only the editor's own comments).
dashcheck #26: no comments. av2-isobmff #184: no comments. New: dashcheck #27 (maintainer, 2026-12-24, dependency
update to mp4ff 0.65.0, dash-mpd 0.19.1, xsd 0.7.8); it may change dashcheck results after 3904445.

## Hand-offs

- Part 2 owner (V-1): `specs/part02-core-cmaf/examples/per-rule/utctiming-http-ntp-low-latency-profile.mpd` signals
  the low-latency profile but has no ProducerReferenceTime and no ServiceDescription. Complete it, or state in its
  comment that it tests only the Part 2 UTCTiming rule.
- Part 4 owner (S-1): verify the ISO/IEC 23009-1 (6th edition) text on element-level `@timeShiftBufferDepth`
  smaller than `MPD@timeShiftBufferDepth` (dashcheck cites 5.3.9.2; clause to be verified) for
  `time-shift-buffer-same.mpd` (P4-R020, R4-12).

## Open items

1. Filing of C10-CS-1, C10-DC-1, C10-DC-2 and the coverage requests: editor approval, within the #794 coordination.
2. The campaign 9 snapshot (`campaign9/vectors.csv`, column `modules`) has truncated module lists from the old
   importer (`"IOP MPD "` for vectors that also had `Low Latency MPD`). Campaign 10 is correct; the campaign 9
   snapshot was not re-imported (snapshots are imported, never edited). Re-import is the editor's choice.
3. The low-latency vectors omit the recommended Resync element (P4-R112); both tools warn. Add Resync in the next
   generator revision.
4. CS-D23 (Conformance @timescale cross-check) is still an unfiled campaign 8 batch 2 draft, reconfirmed on real media.
