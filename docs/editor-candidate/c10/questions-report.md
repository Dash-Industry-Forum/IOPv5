# Campaign 10, stream "questions" (workstream D): report

Branch `campaign10/open-questions`, from 04e76b2. Local only: not pushed, not merged.

## Scope

The technical questions OQ-01 to OQ-14 and OQ-18 of `OPEN-QUESTIONS.md`. OQ-15 to OQ-17 belong to
the Part 11 stream. The settled decisions in section 4 and the editor directions are preserved.
No requirement was changed.

## Sources and limits

**What was read**

- Public DASH-IF texts:
  - IOP v4.3, including a table-mode re-extraction of Tables 8 and 13;
  - CR Low-Latency r8;
  - the Timing Model 6202416;
  - live2vod 5618939.
- DVB-DASH ETSI TS 103 285 V1.4.1 (2023-09), which is public.
- The DASH-IF Identifiers registry, at 4975cdc.
- Public source code, read with `gh api` GET requests and pinned to these commits:

  | Repository | Commit |
  |---|---|
  | FFmpeg | 271954a4f86e |
  | GPAC | 372ac036e368 |
  | mp4ff | c6588a2e2fe5 |
  | livesim2 | 114291b212be |
  | dash.js | 5694d9dc2c53 |
  | Shaka Player | 2b1f86d4d6bd |
  | DASH-IF Conformance | 59d220bc6607 |
  | dashcheck | 3904445ff317 |
  | DASHSchema | cc941bd4e2e4 |
  | common-media-library | 6da921900ef2 |

**What was not available**

- No ISO text. The standards library refused access: the gateway's project binding is "none", and
  the reviewer and reflector searches were refused as well.
- No clause was guessed. Each one is marked "to be verified", and four verification tasks are
  added (V-08 to V-11).

## What changed

| Commit | Content |
|---|---|
| a1c5e20 | **Editorial (class d)**, Part 4 informative statements only:<br>1. `#ll-prft-linkage`: GPAC writes `prft` flags 0 and 4, not 24. FFmpeg writes 24 by default. The mp4ff library defines 1 as the encoder output time.<br>2. `#live-to-vod-transition` Issue: the Timing Model applies the update constraints to content changes made *together with* the type change.<br>No modal keyword, requirement or line count changed. |
| (this commit) | Documentation:<br>- `c10/questions/OQ-01..14, OQ-18.md` and `SUMMARY.md`;<br>- `c10/mpeg-clarification-package.md` (4 questions);<br>- `OPEN-QUESTIONS.md`: a recommendation pointer per question, V-08 to V-11 and T-21, all additions; no history deleted;<br>- this report. |

## Gate results

All 15 CI-equivalent gates reported rc=0 on the working tree with both commits' content:
workflows, release_gate, restore, links, inventory_check, inventory_tests, part02_inventory,
build, build_template, mpd, poc, schema, mcp, part12_catalogue and part13_inventory.

## Key results

- **15 questions examined.**
- **Settled by agreed DASH-IF text that the interim rules did not use:**
  - OQ-03: Timing Model, `@duration` "is not present" with a SegmentTimeline.
  - OQ-07: r8, flags 0 for `encoder` and 24 for `captured`.
  - OQ-11: r8, ATO below the maximum Segment duration, so no early announcement.
  - OQ-12: IOP v4.3 Tables 8 and 13, `Period@start` mandatory for the first Period of a dynamic
    MPD.
- **IOP design choices with exact wording, for the editor:** OQ-05, 06, 08, 09, 10, 11, 13, 14 and 18.
- **Verification tasks instead of MPEG questions:** OQ-02 and OQ-03 (V-08), OQ-04 (V-09), OQ-07
  (V-10) and OQ-08 (V-11).
- **MPEG package:** M-1 (OQ-01, high priority), M-2 (OQ-07 `application`, low), M-3 (OQ-02,
  conditional on V-08) and M-4 (OQ-10 residual, low).
- **New tool-defect candidate T-21** (Conformance `@profiles` substring test). Not filed.
- Other tool observations are recorded in the OQ files, not filed:
  - dash.js skips a dynamic first Period without `@start`;
  - dash.js and Shaka ignore Period-level ServiceDescriptions and choose opposite ends of the
    list;
  - dash.js maps flags 16 to `application`;
  - dashcheck rejects `$Time$`+`$Number$`.

## Handoffs

**Part 12 stream**

These apply after the editor's decisions; experimental checks are possible earlier.

1. P12-2-MPD-86 (`@duration` with a SegmentTimeline): experimental to normative (OQ-03).
2. P12-2-MPD-85 and P12-2-MPD-89: normative if V-08 or V-09 confirm the rules (OQ-02, OQ-04).
3. New check: mixed identifier missing on an Adaptation Set (OQ-05). New statement for the IOP
   v4.3 3.2.4 presence rules under `dash-if-ondemand`, with the campaign 9 unmapped findings
   re-mapped to it (OQ-06).
4. PRFT linkage: flags 1 becomes "other" (information) instead of `encoder` (OQ-07).
5. New checks:
   - at most one unscoped ServiceDescription per level (OQ-08);
   - no MPD-level `Latency@referenceId` in a multi-Period MPD (OQ-08);
   - ServiceDescription parameters equal across seamless Period boundaries (OQ-13);
   - first Period of a dynamic MPD without `@start` (OQ-12, normative).
6. Client test entries, experimental (OQ-09, OQ-11, OQ-13).
7. The `#conformance-check-classes` sentence on unchecked ISO restatements (OQ-18).
8. T-21 goes in the tool-defect table and `upstream-issues.csv`, as not filed.

**Part 3 examples and tests**

- If OQ-05 option A is chosen: the examples `valid-mixed-on-demand.mpd` and
  `per-rule/mixed-*.mpd` and `tests/mpd-expectations.yaml` need the extra identifier.

**Published-parts stream**

- E-P1-3, the low-latency identifier in Part 1 Annex A (OQ-14).
- Prepare a DASH-IF registry entry for the low-latency, `dash-if-ondemand` and `dash-if-mixed`
  identifiers. Do not submit it.

**Part 11 stream**

- None needed. OQ-15, OQ-16 and OQ-17 have no dependency on these answers, except that a type change
  carried by MPD Patch (OQ-15) would also fall under OQ-10.

**Part 13**

- Record `profile-dashif-low-latency`: "registered: no (2026-12-24)".

## Open items and what was not done

- No requirement text was changed. Every recommendation needs the editor's decision.
- V-08 to V-11 need the licensed ISO text.
- The MPEG package is a local draft. It was not circulated.
- No real-player tests were run. The client evidence comes from source code only.
- DVB BlueBook revisions newer than V1.4.1 were not checked.
- GPAC writer behaviour with an effective edit list (OQ-01) comes from the source, not from an
  artefact.
