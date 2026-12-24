# Campaign 10, stream G (errata): report

Date 2026-12-25. Stream: errata of the published parts and of two pre-published DASH-IF documents.
Nothing is pushed, filed or published. Every candidate is "not approved".

Principle: the published normative baselines are kept. Each errata candidate contains only
editorial corrections (typing errors, wrong cross-references and citations, field error text,
numbering, mistyped identifiers, template residue). Everything that changes or adds a requirement or
content is in a separate `enhancements-partNN.md` list for a later version.

## 1. Branches and commits

All branches are local. Parts 1, 5 and 6 start from 87e50e9 (published-baseline working branch
`tstockhammer-rag-workflow`), worktree `IOPv5-c10-errata`. Part 7 extends the existing candidate in
worktree `IOPv5-part7-maint`.

| Part | Branch | Commit | Candidate | Editorial corrections | Deferred items |
|---|---|---|---|---|---|
| 1 | `maintenance/part01-5.0.1-candidate` | 9f99dac (+ this report) | 5.0.1-draft.1 | 19 change-list rows (19 text edits) | 12 (ENH-P1-1 to 12) |
| 5 | `maintenance/part05-5.0.1-candidate` | 73ab7ef | 5.0.1-draft.1 | 19 rows (23 text edits) | 10 (ENH-P5-1 to 10) |
| 6 | `maintenance/part06-5.1.1-candidate` | 5f6969d | 5.1.1-draft.1 | 21 rows (22 text edits) + 6 notes resolved | 4 (ENH-P6-1 to 4) |
| 7 | `maintenance/part07-5.1.1-candidate` | 57239b1 (on e42111d) | 5.1.1-draft.2 | 1 new row (E-P7-1); draft.1 had 9 | 4 (ENH-P7-1 to 4) |

Per part, the branch holds `docs/editor-candidate/c10/errata-partNN-changes.md` (old text → new text,
location, kind, justification, source evidence) and `enhancements-partNN.md`. Each `.bs` has the
Document Status "Candidate x.y.z-draft.n (editorial maintenance ...; not approved, not published)"
and each part a change-history row, as in the Part 7 5.1.1 candidate. `Revision` stays at the
published version (Part 7 pattern), so the template cover still shows the `publication/parts.yaml`
status (for example "Unconfirmed Web Edition 5.0.0"); changing it is a release step.

### Part 1 (5.0.1-draft.1)

- E-P1-1: Annex A "Error! Reference source not found." → "DASH-IF IOP main" (IOP v4.3 Table 1).
- E-P1-4: 5.3 "Part 10 [13]" (13 is Part 6) → Part 10 reference; item 14 added to 2.1 and a
  `DASHIF-IOP5-PART10` biblio entry ("Events and Timed Metadata", cover of IOP-10 V5.0.0).
- ETSI → DASH-IF in 2.2; "2300-19" → 23000-19 and bracket; HTTP, ISO, MPEG, XML names; Part 9
  description no longer says "the present document"; typing errors in 5.1, 5.3, 5.4.6, 5.4.8, 6, Annex A.
- Not in the errata: E-P1-2 and E-P1-3 (new Annex A content, OQ-14), **E-P1-5 (Part 11 scope)
  left unchanged and marked pending the Part 11 stream** (scope-neutral wording prepared in
  ENH-P1-3), D3 (missing Table A.2: restore or delete is an editor choice), D5, D19 and others.

### Part 5 (5.0.1-draft.1)

- Table 5 (E-P5-1): `@availabilityTimeOffset` moved one level under **BaseURL** (2 rows); "clause 0"
  and "Error! Reference source not found." → link to 5.7.3 MPD Proxy Operation Guidelines (verified:
  the only clause describing those operations); "remote slate content Period" in the ad content
  Period rows → "remote Ad content Period"; "Ad content Period" in the last main content Period →
  "main content Period"; `AssetIdentifier`; "0" → "O" (optional) at `Latency@target`.
- Table 1 field error text; 5.7.1 "clause 0"; Figure 2 / Table 3 numbers; ISO/IEC 23009-1 for
  "23001-9"; `@minimumUpdatePeriod`; ISO/IEC 13818-1, EIDR, ANSI, SMPTE name.
- Not in the errata: the broken requirement sentence of InitializationSet ("must", D20), "must"
  modal use (D31), "refer to Table 3" (target unclear), attribute name D14, figure labels.

### Part 6 (5.1.1-draft.1) and the six reconciliation notes

Errata: defects 1 to 13 of `docs/reconciliation/part06/defects.md`: ETSI → DASH-IF (2×),
"clause 0" → 7.4, XML examples made well-formed (space in the HDCP scheme URI, curly quotes, missing
">"), spelling. Defect 14 (date) is for the editor.

The six Issue boxes are **not in the web edition**; they are in four draft source files that the
build does not include. Dispositions (`part06-reconciliation-notes.md`):

| Note | Subject | Disposition |
|---|---|---|
| N-1 | generalise random choice among alternative URLs | technical item ENH-P6-1 |
| N-2 | HDCP clause 7.4 backfill | web edition matches v5.1.0; errata E-P6-11 to 13 |
| N-3 | license request problem types | technical item ENH-P6-2 (not in v5.1.0) |
| N-4 | schema, `Certurl`, namespace | web edition matches v5.1.0 (Annex A, `https://dashif.org/CPS`) |
| N-5 | `Laurl` vs `laurl` casing | web edition matches v5.1.0 (`Laurl` throughout); compatibility ENH-P6-3 |
| N-6 | ECCP clause 11 migration | web edition matches v5.1.0; errata E-P6-20, 21 |

Each box is replaced by a comment pointing to the disposition file.

### Part 7 (5.1.1-draft.2)

E-P7-1 (settled as an erratum in OPEN-QUESTIONS section 4): "Additional non-CMAF video profiles can be
found in DASH-IF IOP v4.3" → "Non-CMAF video profiles, such as those of DASH-IF IOP v4.3, are not part
of the present document." This repeats the published scope; the "should" of clause 4 is unchanged
(ENH-P7-1). E-P7-2 ("subclause 5.1" without a document) cannot be corrected without the author:
ENH-P7-2.

## 2. Live-to-VoD Period duration (E-L2V-1)

Files: `_assets/iopv5/campaign10/errata/live2vod/` (README with the derivation, patch against
`specs/live2vod/01-live2vod.inc.md` at 5618939, `check_formula.py`). Not filed upstream. The upstream
`master` file is the same blob, so the error is still there.

- Old (5618939): first Period duration = *PeriodStart*(second) − *T0*; last = *T1* − *PeriodStart*(*P1*)
  (MPD-timeline seconds minus media presentation times); *P1* "not earlier than *P1*".
- Corrected: τ0 = *PeriodStart*(*P0*) + (*T0* − *PTO0*)/*TS*, τ1 = *PeriodStart*(*P1*) + (*T1* − *PTO1*)/*TS*;
  first = *PeriodStart*(second) − τ0 (or τ1 − τ0 if *P0* = *P1*); last = τ1 − *PeriodStart*(*P1*);
  PTO of the first VoD Period = *T0*; with `Period@start`, later Periods start at live *PeriodStart* − τ0.
- Example (TS 90000, PTO 0, *P0* at 3600 s, *T0* 10 s in, *P1* at 3700 s, *T1* 60 s in): corrected 90 s +
  60 s = 150 s; source 3690 s and −3640 s. The source rule is right only if *PTO*/*TS* = *PeriodStart*.
- Integration branch 04e76b2: **Part 4 `#live-to-vod-offering` is already corrected** (same formula,
  same 90 s example, P4-R232/P4-R234). Parts 2 and 3 have no formula. No fix needed.

## 3. Timing Model (E-TM-1)

Files: `_assets/iopv5/campaign10/errata/timing-model/` (README, patch). Not filed upstream.
`22-Addressing`: `tkhd` → `mdhd` for the timescale of indexed addressing (the same file names the
Media Header Box elsewhere). `29-Misc`: "greater than 2^53 (`9007199254740991`)" → "2^53 − 1", and
"timescales are start times ... a DASH presentations" → "timescales and start times ... DASH presentations".
The "exceeding 2^53" bound of the SHALL sentence is left to the editor. Part 2 on the integration
branch already uses `mdhd` and 2^53 − 1; no fix needed.

## 4. Gates

`gates.sh` (15 gates of the integration-branch workflow) on each branch, outdirs under the scratchpad
`c10/errata/gates-p1`, `-p5`, `-p6`, `-p7`:

| Gate | P1 | P5 | P6 | P7 |
|---|---|---|---|---|
| workflows, release_gate, restore, links, inventory_check, inventory_tests, build, build_template, mpd, schema, mcp | 0 | 0 | 0 | 0 |
| poc (`tests/test_conformance_poc.py`) | n/a | n/a | n/a | n/a |
| part02_inventory, part12_catalogue, part13_inventory | skipped | skipped | skipped | skipped |

"n/a": the test file does not exist on the 87e50e9 base (rc=2, file not found); it is not in this
base's `.github/workflows/build.yml` either. The three "skipped" gates are conditional in `gates.sh`
and their files are absent on this base. No requirement ID or inventory changed, so the generators
were not run.

Per-part builds (strict `--die-on warning`, `--template`, PDF) all succeed. PDFs:
`_assets/iopv5/campaign10/errata/pdf/` (Part 1 25 pages, Part 5 47, Part 6 33, Part 7 18).

## 5. Handoffs to the coordinator (integration branch, not edited here)

1. Part 2 `#cmaf-exceptions`, exclusion `cmaf-video-profiles`: replace "Part 7 defines only CMAF video
   media profiles" by "Part 7 does not include them", because Part 7 lists no profile (wording in
   `enhancements-part07.md`).
2. Part 4 `#live-to-vod-offering` (optional clarification): after "`Period@start` may be used
   instead", add "in this case the `Period@start` of each Period after the first is its *PeriodStart*
   in the live MPD minus τ0".
3. Part 11 stream: Part 1 5.4.11 still says Part 11 covers "Query and Token Mechanisms"; the Part 1
   candidate leaves it. When the Part 11 scope is fixed, tell the errata stream/editor whether
   ENH-P1-3 becomes an erratum.
4. OPEN-QUESTIONS section 6: E-L2V-1 and E-TM-1 can be marked "prepared, not filed" with the asset
   paths above; E-P1-1, E-P1-4, E-P5-1, E-P7-1 "in candidate".

## 6. Open items

- Editor approval of the four candidates; none is approved or published.
- Filing E-L2V-1 (DASH-IF-IOP repository) and E-TM-1 (Guidelines-TimingModel) upstream needs approval.
- ISO clause numbers cited in the evidence columns (23009-1 BaseURL semantics, 14496-12 box
  clauses) are marked "to be verified"; the standards library was not accessible to this stream.
- Not corrected, by choice, to keep the candidates mechanical: the remaining language defects of
  Parts 1 and 5 (listed in the enhancement files); they can go into a draft.2 if wanted.
- The four unused Part 6 draft files could be moved out of `specs/` (repository decision).
