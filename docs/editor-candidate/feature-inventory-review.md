# Part 13 feature inventory review (editor direction A)

Branch `integration/work-p13`, based on `bc76d78`. Review date 2026-12-24.

Direction A: "Review the Part 13 feature inventory comprehensively. Use it to reconcile supported DASH features, interoperability constraints, exceptions and coverage across the twelve parts." CMAF is assumed but not universally mandatory; exceptions are listed explicitly.

Files:

| File | Content |
|---|---|
| `feature-inventory-review.csv` | One row per feature (182 rows): Part 13 entry, support status, home, constraints, exceptions, coverage in other parts, requirement IDs, Part 12 check IDs and coverage, local validator codes, inconsistencies, proposed action |
| `feature-inventory-review.py` | The curated records and the generator. It checks every `Pn#anchor` against the built sources and writes the CSV and `specs/part13-feature-inventory/02-inventory-tables.inc.md`. `--check` fails if either is stale; `--summary` prints the counts below |
| `handoff-p13.md` | Changes required in the other parts, and home changes |
| `specs/part13-feature-inventory/*` | Part 13 rewritten from the records |

## 1. Method

1. **Backbone.** Every element and attribute of the 6th-edition MPD schema (`dashcheck/schema/xsd/DASH-MPD.xsd`, 57 complex types, 360 elements and attributes; read-only) was grouped into features. Attributes that IOP v5 treats separately (for example `@eptDelta`, `@pdDelta`, `S@n`, each `UTCTiming` scheme) have their own record. Features that are not MPD syntax were added from the parts: addressing modes, profiles and DASH-IF identifiers, descriptor and event schemes, timing-model concepts, low-latency Adaptation Set types, CMAF media profiles, content protection schemes, HTTP features and the DASH-IF-IOP extensions.
2. **Sources.** Only the files that each part's `.bs` includes were read (what Bikeshed builds). Parts 1, 5, 6, 7, 8, 9 and 10 are published editions; Parts 2, 3, 4, 11 and 12 are drafts at `bc76d78`. Part 6 builds `01-spec-text.inc.md` and `06-content-protection.inc.md`; the other Part 6 files are not built and were not used.
3. **Status.** Each record has one status: *supported* (used as ISO/IEC 23009-1 or the referenced specification defines it), *constrained* (restrictions or additions), *excluded* (forbidden, explicitly or by allowing only other options), *not addressed* (no IOP v5 text).
4. **Home and constraints.** The home is the clause that states the main constraints. The constraint summary names the anchors; it does not copy requirements. No ISO/IEC text is reproduced and no ISO/IEC 23009-1 clause number is given (not checked against the 2026 edition).
5. **Coverage.** "Coverage in other parts" is the union of the anchors named in the record and of a pattern search of the built sources, without example code (fenced blocks, `xmp`, `pre`) and without front matter and change histories. It shows where a change has to be checked; it does not claim a requirement.
6. **Conformance.** Requirements of Parts 2 to 4 (`docs/reconciliation/part0N/requirements.yaml`) are assigned to a feature when they are in a clause of the record and match the feature's pattern, or are in a clause that belongs wholly to the feature. Their checks come from `docs/reconciliation/part12/check-catalogue.csv` (proposed statement IDs, PC-P12-02), with the Conformance Software coverage and the local validator codes.
7. **Anchors.** All 972 `Pn#anchor` references were checked against the built sources at `bc76d78`; the generator fails on a missing anchor. Where the directions move a topic, the record keeps the existing anchor and the move is in the handoff.

## 2. Counts

### 2.1 Features by status

182 features: 49 supported, 82 constrained, 10 excluded, 41 not addressed.

| Category | supported | constrained | excluded | not addressed | Total |
|---|---:|---:|---:|---:|---:|
| MPD and presentation | 3 | 7 | 0 | 6 | 16 |
| Periods and multi-Period content | 6 | 4 | 2 | 2 | 14 |
| Adaptation Sets, Representations and descriptors | 5 | 14 | 1 | 8 | 28 |
| Segment information and addressing | 1 | 10 | 4 | 4 | 19 |
| Timing and clock synchronization | 4 | 10 | 1 | 1 | 16 |
| Live services and MPD updates | 3 | 9 | 0 | 1 | 13 |
| Low-latency services | 2 | 6 | 0 | 4 | 12 |
| Profiles and DASH-IF identifiers | 6 | 1 | 1 | 2 | 10 |
| CMAF and media formats | 8 | 8 | 0 | 1 | 17 |
| Content protection | 6 | 5 | 1 | 1 | 13 |
| Events and timed metadata | 1 | 5 | 0 | 1 | 7 |
| Ad insertion | 1 | 1 | 0 | 1 | 3 |
| Delivery, HTTP and client reporting | 3 | 2 | 0 | 6 | 11 |
| Later-edition features without IOP text | 0 | 0 | 0 | 3 | 3 |
| **All** | **49** | **82** | **10** | **41** | **182** |

Excluded (10): `period-zero-duration`, `empty-adaptation-set` (ad content only), `content-component`, `segment-list`, `presentation-duration`, `missing-content-segments`, `segment-gaps`, `utc-scheme-ntp`, `profile-dashif-legacy`, `mpd-level-content-protection`. Two of them (`segment-gaps`, `missing-content-segments`) change status under direction C.

### 2.2 Features by owning part

| Home | Features | supported | constrained | excluded | not addressed |
|---|---:|---:|---:|---:|---:|
| Part 1 | 6 | 2 | 3 | 1 | 0 |
| Part 2 | 50 | 11 | 30 | 7 | 2 |
| Part 3 | 4 | 4 | 0 | 0 | 0 |
| Part 4 | 31 | 9 | 20 | 0 | 2 |
| Part 5 | 9 | 4 | 3 | 1 | 1 |
| Part 6 | 13 | 6 | 6 | 1 | 0 |
| Part 7 | 8 | 2 | 6 | 0 | 0 |
| Part 8 | 12 | 7 | 5 | 0 | 0 |
| Part 9 | 6 | 2 | 4 | 0 | 0 |
| Part 10 | 7 | 2 | 5 | 0 | 0 |
| Part 11 | 2 | 0 | 0 | 0 | 2 |
| Part 12 | 0 | — | — | — | — |
| none | 34 | 0 | 0 | 0 | 34 |

Part 2 is home of 50 features (27 %), Part 4 of 31. Part 3 owns only its profiles; its other content restates Part 2 (see 2.5). Part 12 owns no feature by design.

### 2.3 The earlier Part 13 entries

| Part 13 entry | Records |
|---|---:|
| present and correct | 39 (12 from the 11 seed entries, `text-tracks` split in two; 27 only in the edition timeline or the external review) |
| present but imprecise | 2 (`segmenttemplate-number`, `segmenttimeline-time` named a template variable, not an addressing mode; now `simple-addressing` and `explicit-addressing`) |
| present with a wrong home | 4 (`mpd-patching` → Part 4, `cmcd` and `content-steering` → Part 12: none of these parts has text; `live-to-vod` listed only as an extension although Part 4 has a clause) |
| missing | 137 |

Other errors of the earlier Part 13: LCEVC pointed to the DASH-IF-IOP extension although Part 7 carries the text; inband events omitted Part 4; `service-description` and `service-description-latency` described one element without a common record; the edition timeline and the seed shared no identifier; two maintenance commands named paths that do not exist (`tools/features/extract_dashjs_samples.py`, `rag/examples/executable-examples.yaml`).

### 2.4 Coverage gaps

- **No IOP v5 text (41 features).** Among them features the editor directions touch: `mpd-patching`, `edit-lists`, `profile-gap-free`, `operating-quality`, `playback-restrictions`; extension features `cmcd`, `content-steering`, `varsub`, `fast-switching` (L3D); later-edition structures (`segment-timeline-extensions`, `segment-sequences`, `failover-content`, `extended-bandwidth`, `alternative-media-presentation`, `ari-tracks`, `nonlinear-playback`, `edrap-esr`, `multi-key`); and plain MPD syntax that no part mentions (`mpd-availability-end-time`, `mpd-min-buffer-time`, `mpd-max-segment-duration`, `period-bitstream-switching`, `period-subset`, `group`, `switching-signalling`, `rating-viewpoint`, `media-stream-structure`, `index-range-exact`, `base-url-service-location`).
- **No mention outside the home (34 features).**
- **Conformance.** 74 features have at least one Part 12 check; the review traces 296 of the 302 statement IDs of the catalogue (304 rows; `P12-3-XV-01` and `P12-3-SEG-06` each map two requirements) and 346 of the 362 requirement sentences of Parts 2 to 4 to a feature. The 6 untraced statements are manual or general (`P12-3-MAN-01`, `P12-4-MAN-03`, `P12-4-MAN-34`, `P12-4-MPD-09`, `P12-4-MPD-25`, `P12-4-MPD-30`). 15 features homed in Parts 2 to 4 have no check: `mpd-size-limits`, `period-id`, `period-splitting`, `segment-list`, `segment-timeline-extensions`, the five `utc-scheme-*` records (the scheme list is one requirement, counted under `utc-timing`), `mpd-location`, `ll-multicast`, `fast-switching`, `profile-dashif-ondemand`, `chunked-transfer`. The catalogue covers only Parts 2 to 4; the Part 12 mapping clauses for Parts 5, 7, 8 and 9 have no statement IDs.

### 2.5 Cross-part inconsistencies (43 records)

All 43 are in the CSV column `inconsistencies` and in Part 13, clause "Cross-part inconsistencies". Grouped:

**Contradictions between parts (19 records).**

| Feature | Inconsistency |
|---|---|
| `utc-timing`, `utc-scheme-http-ntp`, `utc-scheme-ntp` | P2#clock-sync: UTCTiming required, four schemes (+`http-ntp` for low latency), no default time source. P4#live-sync-service: "should", six schemes incl. `urn:mpeg:dash:utc:ntp:2014` and `http-ntp` for all live services. P4#live-sync-client: system clock if no UTCTiming |
| `segment-gaps` | P2#gap-handling forbids gaps; P3#segment-information-derivation and P4#live-segment-derivation describe gaps in SegmentTimeline. Direction C permits signalled gaps |
| `explicit-addressing`, `template-variables` | P4#ll-adaptation-set requires `$Number$` **and** `$Time$` with SegmentTimeline; P2#explicit-addressing requires either (r8 LL064 literal; Part 12 check P12-2-MPD-22 follows r8) |
| `availability-time-offset` | P4#availability-window forbids Representation-level attributes; r8 allows them (Issue in P4#ll-chunked-as) |
| `availability-time-complete` | P2#forbidden-techniques' exception depends on an r8 rule that P4#ll-chunked-as does not state |
| `producer-reference-time` | P2#clock-sync leaves open whether the UTCTiming rules apply inside ProducerReferenceTime; P4#ll-adaptation-set states only the Adaptation Set placement, direction E asks for the per-Representation equivalent |
| `mpd-static`, `mpd-media-presentation-duration` | P3#common-mpd-requirements and P4#live-segment-derivation accept `MPD@mediaPresentationDuration` alone; P2#first-last-period-timing requires Period@duration on the last static Period and tells clients not to rely on it |
| `period-timing` | P5#ad-if5-media-presentation-requirements forbids Period@duration on main-content Periods of any IF-5 MPD; P2#first-last-period-timing requires it on the last Period of a static MPD |
| `pd-delta` | Part 5 uses `@pdDelta` (P5#ad-if4d-ad-content-storage, P5#ad-if5-mpd-proxy-guidelines); Part 2 does not mention it and forbids `@presentationDuration` |
| `profile-dashif-mixed` | P1#annex-interoperability-points: `http://dashif.org/guidelines/dash-if-mixed`; P3#mixed-on-demand: `.../dash-if-mixed-ondemand` |
| `mpd-profiles` | P3#mixed-on-demand requires per-Period profile signalling; `Period@profiles` exists in no schema edition |
| `text-standalone` | P1#part-9-text and P9#scope exclude sidecar files; P2#standalone-text-timing gives them timing rules |
| `request-params` | P1#part-11-additional: Part 11 covers query and token mechanisms; P11#scope does not |
| `trick-mode-attributes` | P3#open-issues asks Part 3 or Part 11; P11#trick-mode claims trick modes |
| `timed-metadata` | P11#specific-metadata-tracks asks for a split with Part 10 |

**Repeated statements instead of differences (5):** `dynamic-mpd-live` (P2#first-last-period-timing and P4#live-period-timing), `mpd-publish-time` (P2#mpd-updates, P4#live-so-requirements, P4#live-updates-requirements), `addressing-modes` (P3#segment-information-derivation, P4#live-segment-derivation), `necessary-segment-references` (P3#period-timing), `mpd-updates` (P2#mpd-updates Issue).

**Text that the editor directions change (10):** `period-boundary-samples` (decodability rule PC-P2-05, direction C), `period-splitting` and `live-to-vod` (live2vod, direction C), `missing-content-segments` (direction C), `availability-window` (direction A/D), `cmaf-container` (direction A; D-P2-08 still open in the text), `live-robustness`, `ll-client`, `service-description-latency` (r8 latency computation open; direction E/G), `leap-seconds` (low latency only).

**Implicit or incomplete statements (4):** `content-component` (exclusion stated only for indexed addressing), `segment-list` (excluded only implicitly), `cmaf-video-profiles` (Part 7 lists no video media profile), `profile-dashif-low-latency` (identifier not registered, host `www.dashif.org` unlike the other DASH-IF identifiers).

**Errors of the earlier Part 13, corrected (5 records):** `initialization-set`, `simple-addressing`, `service-description`, `lcevc`, `inband-emsg-events`; in addition the wrong homes of `mpd-patching`, `cmcd`, `content-steering`.

### 2.6 CMAF exceptions (9)

Listed in Part 13, clause "CMAF exceptions", and marked in the records: `content-component` (multiplexed content), `cmaf-chunked-delivery` (legacy chunked Adaptation Sets need not follow the DASH profile for CMAF content), `profile-other-iso` (MPEG-2 TS profiles), `profile-dashif-legacy`, `cmaf-video-profiles` (non-CMAF video profiles of IOP v4.3), `audio-non-cmaf` (TrueHD, DTS-HD Lossless, MPEG Surround, MPEG-H `mha1`/`mha2`), `text-standalone` (sidecar IMSC1/WebVTT), `text-non-cmaf`, `thumbnails` (image Segments). Part 2 states only one of them (`text-standalone`) as an exception.

## 3. Changes made in Part 13

- `part13-feature-inventory.bs`: revision 0.2, abstract and status; includes `01-feature-inventory.inc.md`, the generated `02-inventory-tables.inc.md` and `03-timeline-maintenance.inc.md`.
- `01-feature-inventory.inc.md`: informative purpose and review status; record fields; support status vocabulary; CMAF assumption; parts table with the scope and homes found in the review; DASH-IF-IOP extensions with their IOP v5 status; the tool lens of the seed records (mapped to the new records).
- `02-inventory-tables.inc.md` (generated): status summary; 14 category tables with 182 records, each with a stable anchor `feature-<id>`, status, home link, constraints and exceptions, other clauses, Part 12 check counts; CMAF exception table; cross-part inconsistency table. Links point to `https://dashif.org/Guidelines/iop-v5/<part>.html#<anchor>`, the convention of the other parts.
- `03-timeline-maintenance.inc.md`: edition timeline with an "Inventory record" column; executable examples (registry path corrected, seed ID `segmenttimeline-time` mapped); maintenance workflow with existing paths; the reproduction of the external (DVB) feature review and the link to the external working document removed (maturity report, Part 13 package 2); open editorial issues and change history updated.
- Seed identifiers are kept where the feature is the same (`dynamic-mpd-live`, `utc-timing`, `availability-time-offset`, `low-latency-live`, `service-description-latency`, `cmaf-chunked-delivery`, `mpd-patching`, `cmcd`, `content-steering`, `content-protection`, `multi-audio`, `inband-emsg-events`, `lcevc`), so that `tests/executable-examples.yaml` still resolves; `segmenttemplate-number`, `segmenttimeline-time` and `text-tracks` are mapped in the text.
- No modal keyword is used in the generated tables (Part 13 is informative).

## 4. Changes required in other parts

See `handoff-p13.md` (per part, with anchors).

## 5. Open questions

Only questions that the specifications, DASH-IF documents and implementation evidence available here do not settle:

1. **Extension specifications.** Should MPD Patch, CMCD, Content Steering and MPD Variable Substitution get IOP v5 text, or stay as DASH-IF-IOP extension specifications that IOP v5 points to? Today no part has text on any of them, so IOP v5 says nothing about their combination with the IOP v5 timing and addressing rules (for example MPD Patch with the SegmentTimeline update restrictions of P2#explicit-addressing).
2. **Later-edition SegmentTimeline and template features** (`S@k`, `S@p`, `Pattern`, `@endNumber`, `$SubNumber$`): may IOP v5 content use them? Part 2 forbids "addressing modes not defined in this part", and it is not clear whether these features change the addressing mode or only its encoding. There is no evidence here of client support in dash.js or other players.
3. **`$Number$` together with `$Time$`.** Part 4 (from r8) requires both identifiers in one `@media` template for SegmentTimeline-based low-latency Adaptation Sets. Whether ISO/IEC 23009-1:2026 allows both in one template has not been checked against the edition text; if it does not, the Part 4 rule cannot be met.
4. **Period@duration in IF-5 MPDs.** Part 5 forbids Period@duration on main-content Periods. It is not clear whether the rule is meant for static (VoD) IF-5 MPDs, where Part 2 requires Period@duration on the last Period.

## 6. Gates

On this branch (output outside the repository):

| Gate | Result |
|---|---|
| `publication/tools/build_all.py --die-on warning` | 13 of 13 built, 0 failed |
| `publication/tools/build_all.py --die-on warning --template` | 13 of 13 built, 0 failed |
| `publication/tools/check_links.py` | 45 files, no issues |
| `tests/run_mpd_tests.py` | 123 of 123 as expected |
| `tools/reconciliation/requirements_inventory.py all check` | Parts 2, 3, 4: 0 problems |
| `docs/editor-candidate/feature-inventory-review.py --check` | up to date |
