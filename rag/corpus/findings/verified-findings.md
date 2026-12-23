# IOP v5 verified technical findings

Knowledge-base input for the local RAG index (`rag/sources.yaml` id `iopv5-verified-findings`).
Each finding records what was verified, against which source versions, the implementation evidence,
issue references and the decision status. A finding is evidence, not agreed IOP text: decisions are
taken by the DASH-IF IOP Working Group. No ISO/IEC text is quoted; statements about ISO/IEC semantics
that were not checked against the standard are marked [STD unchecked].

Status values: **verified** (reproduced or read at the stated revision), **reported** (an upstream
report exists), **open decision** (needs a Working Group decision). Recorded 2026-12-23.

## VF-001 Period@profiles is not defined in any MPD schema edition

- Status: verified. Decision status: open decision D-P3-02 together with D-P2-10.
- Sources and versions: MPEGGroup/DASHSchema, all edition tags (1st to 6th edition, amendments) and all
  commits of master and dev; pinned validation schemas 5th edition (tag 5th-Ed, commit 169fbd3) and
  6th edition (tag 6th_Edition, commit cc941bd). DASH-IF IOP v4.3 (2018-11-15) clause 3.10.4.
- Evidence: an MPD with `Period@profiles` fails both pinned schemas with
  `SCHEMAV_CVC_COMPLEX_TYPE_3_2_2 Period@profiles`. `@profiles` is defined on MPD, AdaptationSet,
  Representation, SubRepresentation, Preselection and InitializationSet (and, since the 4th edition,
  on two initialization elements). Period has SupplementalProperty (since the 2nd edition with its
  first amendment) but no EssentialProperty. Test vector:
  `specs/part03-on-demand/examples/per-rule/period-profiles.mpd` (PR #128).
- IOP v4.3 3.10.4 asks for profile signalling in each Period for mixed on-demand content; no
  schema-valid MPD can carry it on the Period element. The DASH-IF Conformance Software
  (MixedOnDemand.php at 59d220bc) tests `Period@profiles`, following the v4.3 wording.
- Editors' proposal (not agreed): MPD@profiles carries the mixed identifier; every Adaptation Set
  carries `@profiles` with one live or one on-demand profile, the same for the whole Period.

## VF-002 Mixed on-demand identifier has two spellings in IOP v4.3

- Status: verified. Decision status: open decision D-P3-02.
- Sources: IOP v4.3 profile table (`http://dashif.org/guidelines/dash-if-mixed`) and clause 3.10.4
  (`http://dashif.org/guidelines/dash-if-mixed-ondemand`). IOP v5 Part 1 lists `dash-if-mixed`; the
  Part 3 draft uses `dash-if-mixed-ondemand`. The Conformance Software triggers on `dash-if-mixed`.

## VF-003 IOP v4.3 Table 6 names SegmentTemplate@indexRange for the On-Demand profile

- Status: verified. Decision status: open decision D-P3-01 (restore the v4.3 constraints).
- Sources: IOP v4.3 clause 3.10.3.2 (one Indexed Self-Initializing Media Segment per Representation;
  `@indexRange` present; a single `sidx`) and Table 6, whose row reads "SegmentTemplate@indexRange".
  The v4.3 example MPDs use `SegmentBase@indexRange`.
- Implementation evidence: the Conformance Software (app/Modules/IOP/MPD/OnDemand.php at 59d220bc)
  requires a SegmentTemplate with `@indexRange` for `dash-if-ondemand` and so fails SegmentBase content.
  Part 3 inventory note: P3-R017 means SegmentBase@indexRange.
- Reproduced with the Conformance Software CLI (Docker image built from 59d220bc): an on-demand MPD with
  `SegmentBase indexRange="924-1003"` gives FAIL "SegmentTemplate@indexRange attribute SHALL be
  present". Reported: Dash-Industry-Forum/DASH-IF-Conformance#787 (2026-12-23).

## VF-004 ProducerReferenceTime placement for Low-Latency Adaptation Sets

- Status: verified. Decision status: open decision I-3 (Part 4). Classification: specification
  ambiguity, not an FFmpeg defect.
- Sources: CR "Low-latency Modes for DASH" r8 (agreed change request; approval question W0 open) says a
  Low-Latency Adaptation Set shall include a ProducerReferenceTime, without saying whether it is a direct
  child. MPD schema: ProducerReferenceTime is in RepresentationBaseType since the 4th edition (DASHSchema
  commit d3973619), so it is allowed on AdaptationSet and Representation.
- Implementation evidence: FFmpeg writes it per Representation since commit 7e5d143b (2019), with
  wall-clock times that differ by about 31 ms between Representations (FFmpeg 9.0.1 run); livesim2 writes
  it at Adaptation Set level; dash.js (since PR #3895) and Shaka Player read both levels; the Conformance
  Software searches descendants.
- Editors' recommendation (not agreed): allow Adaptation Set level, or every Representation with the
  same time mapping.

## VF-005 FFmpeg does not XML-escape the UTCTiming URL

- Status: verified (implementation defect). Decision status: none needed.
- Versions: FFmpeg 9.0.1 (reproduced); FFmpeg master ce586c2 (2026-12-23), libavformat/dashenc.c lines
  721 (UTCTiming inside ProducerReferenceTime) and 1097 (MPD-level UTCTiming) print
  `utc_timing_url` with `%s`. Commit eef62f63a escaped the language and role attributes only.
- Reproduction: `-f dash -utc_timing_url "https://time.example.com/?iso&ms"` gives
  `value="https://time.example.com/?iso&ms"`, which XML parsers reject; expected `&amp;`.
- Report: prepared for the FFmpeg issue tracker (code.ffmpeg.org, which needs a signed-in account);
  not yet filed. No existing report found (web search, 2026-12-23).

## VF-006 DASH-IF Conformance Software: IOP v4.3 live-profile check never runs

- Status: verified (implementation defect). Decision status: none needed.
- Version: Dash-Industry-Forum/DASH-IF-Conformance development 59d220bc (2026-10-23),
  app/Modules/IOP/MPD/Live.php.
- Evidence: the check runs only if MPD@profiles contains both `http://dashif.org/guidelines/dash`
  (not an identifier defined by IOP v4.3 or IOP v5 Part 1) and `urn:mpeg:dash:profile:iofff-live:2011`
  (misspelling of isoff-live). Inside, it checks only Representations whose profiles contain
  `http://dashif.org/guidelines/dash-if-ondemand`, misspelled `guidlines`. It cites section 3.10.3; the
  rule (SegmentTemplate@media for live profiles used on demand) is IOP v4.3 3.10.2.1, Table 5.
- Reproduced with the Conformance Software CLI: SKIP "Corresponding profile(s) not signalled" for a
  static isoff-live MPD with and without `SegmentTemplate@media`.
- Reported: Dash-Industry-Forum/DASH-IF-Conformance#786 (2026-12-23).

## VF-010 DASH-IF Conformance Software CLI reuses the previous MPD

- Status: verified (implementation defect). Decision status: none needed.
- Version: DASH-IF-Conformance development 59d220bc. `php artisan app:analyze-manifest` stores the MPD
  in the fixed session directory `storage/sessions/CLI/`; `MPDCache::getMPD()` reuses `resolved.mpd`
  from there without checking the URL, so a second run with another URL reports on the first MPD.
- Consequence for IOP v5 work: run each MPD in a fresh installation or container until fixed.
- Reported: Dash-Industry-Forum/DASH-IF-Conformance#788 (2026-12-23).

## VF-011 Conformance Software mixed on-demand check follows the IOP v4.3 wording

- Status: verified. Decision status: open decision D-P3-02; not reported as a defect.
- Version: DASH-IF-Conformance development 59d220bc, app/Modules/IOP/MPD/MixedOnDemand.php: for
  `dash-if-mixed` it requires `Period@profiles`, which no schema-valid MPD can carry (VF-001). This
  follows the v4.3 text literally; it is a specification question, to be raised after D-P3-02.

## VF-007 GPAC on-demand output and the proposed SegmentBase@timescale rule

- Status: verified. Decision status: open decision D-P2-07 (P2-R039, proposed).
- Version: GPAC MP4Box 26.07-rev0-ga07cbfff (`-dash 2000 -frag 2000 -rap -profile onDemand`).
- Evidence: the Part 12 proof of concept (`tools/conformance/check_ondemand_segments.py`) finds one
  top-level sidx, references to media only, reference_ID equal to track_ID, sidx timescale equal to the
  mdhd timescale, SAP type 1 at every subsegment, subsegments tiling the file, and an `@indexRange` that
  matches the sidx exactly. `SegmentBase@timescale` is absent (DASH default 1 [STD unchecked]); the
  proposed Part 2 rule P2-R039 would require it.

## VF-008 Live-to-on-demand conversion conflicts with "first Period starts at 0"

- Status: verified. Decision status: open decision D-P3-06.
- Sources: IOP v4.3 clause 4.6 (conversion keeps the availability start time and offsets Period@start);
  DASH-IF Timing Model (commit 6202416) and the Part 2/Part 3 drafts (first Period starts at 0, P3-R008).
- Evidence: Part 3 validator v2 reports P3_FIRST_PERIOD_START_NOT_ZERO for a converted static MPD with
  Period@start 3600 s (PR #128).

## VF-009 Example defects in CR r8 low-latency FFmpeg example

- Status: verified. Decision status: editorial (Part 4, P8).
- Source: CR "Low-latency Modes for DASH" r8 example: `-write_prft 0` while PRFT is required, audio
  without PRFT, `wallclockTime` misspelling, unescaped `&` in the UTCTiming URL.

## VF-012 Specification builds do not depend on the RAG knowledge base

- Status: verified. Decision status: none needed.
- Evidence: at 87e50e9 the publication-layout build (`publication/tools/build_all.py --template`) of a
  clone with `rag/` deleted gives the same 124 files, byte for byte, as the build with `rag/`. Some
  specifications name `rag/reports/` files in prose; the build does not read them.
  `tests/test_build_independence.py` keeps the build tools and Bikeshed includes free of `rag/` paths.
- Note: `docs/document-inventory.md` (generated from `rag/sources.yaml`) has a "Local file" column that
  depends on the machine that generated it; regenerate it only where the corpus is present.
