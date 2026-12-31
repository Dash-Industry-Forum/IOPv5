# Campaign 9 cross-validator comparison: example and validator fixes

Branch `integration/fix-c9-examples`, based on 38b1ca2. Input:
`_assets/iopv5/campaign9/validator-comparison/COMPARISON.md` (run on c8ea0a8) and its
`comparison-results.csv`. Verdicts below are those of `tests/run_mpd_tests.py`
(repository validators); "accepted" = no ERROR.

## Published text check (Parts 5 and 9)

`part05-ad-insertion.bs` and `part09-text.bs` include only `_shared-ipr.inc.md`,
`_shared-diagram-style.inc.md` and their own `.inc.md`; neither `.inc.md` includes or
references a file under `examples/`. The example MPDs are repository test assets, not
published text, so they were fixed. No erratum candidate results from this task.

## R-1. Part 4 low-latency trigger: no change

At 38b1ca2 both validators use one test for a *low-latency service* (Part 2
`#low-latency-service`): `low_latency_service()` in `validate_part2_core_cmaf_mpd.py` and in
`validate_part4_live_mpd.py` (MPD@profiles has `http://www.dashif.org/guidelines/low-latency-live-v5`,
or a ServiceDescription of the MPD or a Period has `Latency@target`). This test decides
whether `urn:mpeg:dash:utc:http-ntp:2014` is permitted, as Part 2 defines.

`validate_low_latency()` (the `P4_LL_*` Low-Latency Service Offering checks) still runs only
when MPD@profiles has the low-latency profile identifier. This is not an inconsistency with
Part 2: Part 4 `#ll-so-general` (0.7) says that "The requirements of [[#ll-so-requirements]]
apply when the profile identifier is signalled; a low-latency service without it is a legacy
offering ([[#ll-legacy]])", and `#ll-legacy` permits the missing ServiceDescription,
ProducerReferenceTime and Resync that the external tools report. The validator docstring
records the two tests. The 104 R-1 pairs are therefore a scope difference, not a defect.
Running the LL checks on every low-latency service would contradict `#ll-legacy`; whether
legacy offerings should get the LL checks as warnings is campaign 9 question Q1 (editor).

## R-2. Incomplete Part 5 and Part 9 examples

Defect: 8 Part 5 examples had no `@mimeType` and no `@codecs`, and those 8 plus 4 Part 9
examples had no segment information (no SegmentTemplate, SegmentBase or SegmentList) in one
or more Periods. The dynamic Part 5 examples also had no `@availabilityStartTime`,
`@publishTime` or UTCTiming (Part 2 P2-R026: a dynamic MPD shall contain UTCTiming).

Why no repository code caught it: the Part 5 and Part 9 validators check only the
Part 5/9 rules and were the only validators run on these files. The Part 2 validator
already has the checks: `P2_CODECS_MISSING` (ISO/IEC 23009-1, no Part 2 identifier),
`P2_SEGMENT_ADDRESSING_MISSING` (P2-R035, warning), `P2_UTCTIMING_MISSING_DYNAMIC`
(P2-R026), `P2_DYNAMIC_PUBLISHTIME_MISSING` (ISO/IEC 23009-1). Part 5 Table 5 says that
any value it does not specify is as in ISO/IEC 23009-1, and Part 9 refers to the Part 2
provisions, so no Part 5 or Part 9 requirement adds to these.

Change (minimal, purpose kept; Part 5/9 rule content and Period structure untouched):

- Part 5, each video AdaptationSet: `mimeType="video/mp4" codecs="avc1.64001f"` and
  `<SegmentTemplate timescale="90000" duration="180000" startNumber="1"
  media="video/$RepresentationID$/$Number$.m4s" initialization="video/$RepresentationID$/init.mp4"/>`
  before the Representation. The ad and slate Periods keep their BaseURL with
  `@availabilityTimeOffset` (the Table 5 rule under test); the template resolves against it.
- Part 5, MPD: `availabilityStartTime="2026-01-01T00:00:00Z" publishTime="2026-01-01T00:00:00Z"`
  and `<UTCTiming schemeIdUri="urn:mpeg:dash:utc:http-iso:2014" value="https://time.example.com/iso"/>`.
- Part 9, each AdaptationSet: a SegmentTemplate as above (text: `timescale="1000"
  duration="2000"`, `text/$RepresentationID$/...`). `@mimeType`/`@codecs` were already present.

| File (specs/...) | Own validator, before → after | Part 2 validator, before → after |
|---|---|---|
| part05-ad-insertion/examples/scte35/valid-scte35-eventstream.mpd | accepted → accepted | rejected (P2_CODECS_MISSING, P2_DYNAMIC_PUBLISHTIME_MISSING, P2_UTCTIMING_MISSING_DYNAMIC; W P2_SEGMENT_ADDRESSING_MISSING) → accepted, no findings |
| part05-ad-insertion/examples/table5/scenario-continuity-transition.mpd | accepted → accepted | rejected (same codes) → accepted |
| part05-ad-insertion/examples/table5/scenario-eventstream-split.mpd | accepted → accepted | rejected → accepted |
| part05-ad-insertion/examples/table5/scenario-exact-duration.mpd | accepted → accepted | rejected → accepted |
| part05-ad-insertion/examples/table5/scenario-multi-ad-pod.mpd | accepted → accepted | rejected → accepted |
| part05-ad-insertion/examples/table5/scenario-overrun-truncation.mpd | accepted → accepted | rejected → accepted |
| part05-ad-insertion/examples/table5/scenario-underrun-slate.mpd | accepted → accepted | rejected → accepted |
| part05-ad-insertion/examples/table5/valid-if5-spliced.mpd | accepted → accepted | rejected → accepted |
| part09-text/examples/cea-captions/valid-cea608-multichannel.mpd | accepted → accepted | accepted with W P2_SEGMENT_ADDRESSING_MISSING → no findings |
| part09-text/examples/cea-captions/valid-cea608-shorthand.mpd | accepted → accepted | same |
| part09-text/examples/cea-captions/valid-cea708-service.mpd | accepted → accepted | same |
| part09-text/examples/text/valid-text-tracks.mpd | accepted → accepted | same |

All 12 stay schema-valid (5th and 6th edition). Regression guard: the 12 files are now
also listed under `validate_part2_core_cmaf_mpd.py` in `tests/mpd-expectations.yaml`
(expected `{}`), so the existing Part 2 checks run on them.

Validator defect found and fixed: `P2_AS_TYPE_MISSING` accepted `@contentType` in place of
`@mimeType`, although its own mapping comment (and ISO/IEC 23009-1, as quoted by the
Conformance Schematron: "Either the Representation or the containing AdaptationSet shall
have the mimeType attribute") requires `@mimeType`. That is why the Part 5 examples with
`contentType="video"` and no `@mimeType` would have passed even the Part 2 validator. The
check now requires `@mimeType` on the Adaptation Set or on every Representation. It still
maps to no Part 2 identifier (ISO/IEC 23009-1 rule, as before). New negative vector
`part02-core-cmaf/examples/per-rule/as-mimetype-missing.mpd` (contentType only): expected
`P2_AS_TYPE_MISSING`, schema-valid. No other verdict changed (all files run by the Part 2
validator already had `@mimeType`).

Gap recorded (no rule invented): Part 2 has no sentence of its own that requires
`@mimeType`, `@codecs` or segment information to be present; `P2_AS_TYPE_MISSING`,
`P2_CODECS_MISSING` and `P2_DYNAMIC_PUBLISHTIME_MISSING` rest on ISO/IEC 23009-1, and only
`P2_SEGMENT_ADDRESSING_MISSING` has an identifier (P2-R035, a warning).

## R-3. Shared SegmentTemplate@media without $RepresentationID$

Defect: an Adaptation Set-level SegmentTemplate without `$RepresentationID$` or
`$Bandwidth$` shared by two Representations, so both resolve to the same Segment (and
Initialization Segment) URLs. In none of the files is the shared URL the point of the
example. Change: `media="video/$RepresentationID$/$Number...$.m4s"` (or `$Time$`) and
`initialization="video/$RepresentationID$/init.mp4"` on the shared template, the
convention of `per-rule/availability-window-differs.mpd` (Part 2). Verdicts are unchanged:

| File (specs/...) | Verdict (unchanged) |
|---|---|
| part02-core-cmaf/examples/per-rule/prft-mapping-differs.mpd | Part 2: accepted, W P2_PRFT_MAPPING_DIFFERS |
| part02-core-cmaf/examples/per-rule/availability-low-latency-baseurl.mpd (not in the c9 list; found by a scan of all examples, see below) | Part 2: accepted |
| part02-core-cmaf/examples/per-rule/connectivity-representations-differ.mpd (video, both Periods) | Part 2: rejected, P2_CONNECTIVITY_REPRESENTATIONS_DIFFER |
| part02-core-cmaf/examples/per-rule/prft-level.mpd | Part 2: rejected, P2_PRFT_LEVEL |
| part04-live-low-latency/examples/per-rule/availability-on-representation.mpd | Part 2: W P2_AVAILABILITY_REPRESENTATION_LEVEL; Part 4: W P4_AVAILABILITY_ON_REPRESENTATION |
| part04-live-low-latency/examples/per-rule/ll-chunked-segment-duration.mpd | Part 4: W P4_LL_CHUNKED_SEGMENT_DURATION; Part 2 (new entry): accepted |
| part04-live-low-latency/examples/per-rule/ll-prft-mapping-differs.mpd | Part 2: W P2_PRFT_MAPPING_DIFFERS; Part 4: W P4_LL_PRFT_MAPPING_DIFFERS |
| part04-live-low-latency/examples/per-rule/ll-prft-representation-level.mpd | Part 4: accepted; Part 2 (new entry): accepted |
| part04-live-low-latency/examples/per-rule/availability-window-differs.mpd | Part 2: rejected, P2_AVAILABILITY_WINDOW_DIFFERS; Part 4: rejected, P4_AVAILABILITY_WINDOW_DIFFERS |
| part04-live-low-latency/examples/per-rule/ll-prft-not-on-every-representation.mpd | Part 4: rejected (P4_LL_ADAPTATION_SET_MISSING, P4_LL_PRFT_NOT_ON_EVERY_REPRESENTATION); Part 2 (new entry): rejected, P2_PRFT_LEVEL |

Scan: a temporary check (resolve BaseURL + SegmentTemplate@media per Representation with
`$RepresentationID$`/`$Bandwidth$` substituted; same result twice in a Period = duplicate)
was run over all `specs/**/*.mpd`. It found exactly the 9 campaign 9 files plus
`availability-low-latency-baseurl.mpd`; after the fix it finds none.

Gap recorded (no check added): the only Part 2 sentence on the subject, P2-R005 ("The MPD
shall provide sufficient information for a DASH client to ... derive Segment URLs ..."),
is retired (editor direction A, informative goal statement), and P2-R044/P2-R048 require
`$Time$` or `$Number$` only. No active Part 2 requirement says that the Segment URLs of
different Representations shall differ, so `P2_SEGMENT_URL_NOT_UNIQUE` (dashcheck
`MPD-TEMPLATE-REPID`) was not added. Editor candidate if wanted: a Part 2 sentence in
`#template-variables`, e.g. "A SegmentTemplate that applies to more than one Representation
shall make their Segment URLs differ, for example with `$RepresentationID$`", after which the
scan above can become a check.

## R-5. Part 3 P3-R036: confirmed

`docs/reconciliation/part03/requirements.yaml` P3-R036 (Part 3 0.4, `#mixed-on-demand`):
"MPD@profiles shall also contain each identifier that is signalled on the Adaptation Sets and
Representations." `P3_MIXED_PROFILE_NOT_IN_MPD` is an ERROR (`validate_part3_on_demand_mpd.py`),
and `per-rule/mixed-profile-not-in-mpd.mpd` is expected rejected. This agrees with both tools.

## Other disagreement rows

Rows in `comparison-results.csv` where the repository does not detect and both tools do, on
a vector the repository accepts (classes "tool coverage gap", "mapping granularity" and
unclassified rows):

- Part 5/9 (R-2 above) and the low-latency rows of Part 2 `valid-low-latency-chunked.mpd`,
  `availability-chunked-minimal.mpd`, `availability-representation-level-same.mpd`,
  `availability-time-complete-true.mpd` and Part 4 `ll-mpd-validity-events-missing.mpd`
  (P12-4-*): LL checks on MPDs without the LL profile, the R-1 scope (no change).
- Part 2 `per-rule/timeline-with-duration.mpd` (P12-2-MPD-16/-23, "mapping granularity"):
  repo warning `P2_TIMELINE_WITH_DURATION` (P2-R212, *should not*, interim rule of a Part 2
  open question); Conformance Schematron and dashcheck `ADDR-TEMPLATE` treat
  SegmentTemplate@duration with SegmentTimeline as an error. Not a repository defect: it is
  the existing open question of Part 2 (editor decides shall vs should not); no change.
- Part 3 `per-rule/mixed-identifier-v43.mpd` and `valid-mixed-on-demand.mpd` (P12-3-MPD-12):
  dashcheck `MPD-IOP-ONDEMAND` applies the on-demand Adaptation Set rules to the live-profile
  Period `p0` of a mixed MPD; the Conformance finding is its known Schematron defect
  (line 408). Tool scope/defect, not a repository defect.
- Part 3 `per-rule/time-shift-buffer-depth-present.mpd` (P12-2-MPD-33): repo warning
  `P3_TIME_SHIFT_BUFFER_DEPTH_PRESENT`; dashcheck `MPD-IOP-STATIC` (older IOP text) makes it an
  error. Older IOP text, editor-resolved class; no change.

No further genuine example or validator defect was found in these rows.

## Part 12 catalogue

`tools/conformance/part12_catalogue.py sync` and `generate` were run: `vectors.csv` gets the new
SHA-256 of the changed examples, the new vector `as-mimetype-missing`, the new Part 2
validator rows, and `specs/part12-conformance-reference-tools/02-catalogue-crosswalk.inc.md`
the new repo vector count (242 → 258). The same run also refreshed the stale row of
`part04-live-low-latency/examples/live2vod-scheduled-static.mpd` (expected
`P2_UTCTIMING_MISSING_STATIC_AST` → accepted), which 38b1ca2 changed without regenerating.
`check-catalogue.csv`, `crosswalk.csv` and `feature-coverage.csv` are unchanged.
