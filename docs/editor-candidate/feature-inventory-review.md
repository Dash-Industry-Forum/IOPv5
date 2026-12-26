# Part 13 feature inventory review (editor direction A)

Branch `integration/work-p13b`, based on `758338b` (Part 2 0.4, Part 3 0.3, Part 4 0.6, Part 12 0.8). Review date 2026-12-24. Part 13 revision 0.3. The earlier review (Part 13 revision 0.2) was made on `bc76d78`.

Direction A: "Review the Part 13 feature inventory comprehensively. Use it to reconcile supported DASH features, interoperability constraints, exceptions and coverage across the twelve parts." CMAF is assumed but not universally mandatory; exceptions are listed explicitly.

Files:

| File | Content |
|---|---|
| `feature-inventory-review.csv` | One row per feature (182 rows): Part 13 entry, support status, home, constraints, exceptions, coverage in other parts, requirement IDs, Part 12 statement IDs and coverage, local validator codes, inconsistencies with their state (open or new), resolved inconsistencies, proposed action |
| `feature-inventory-review.py` | The curated records and the generator. It checks every `Pn#anchor`, every feature ID of the Part 12 catalogue, `tests/executable-examples.yaml` and `rag/features/feature-inventory.yaml`, and writes the CSV, `specs/part13-feature-inventory/02-inventory-tables.inc.md` and `feature-coverage-check.md`. `--check` fails if one of them is stale; `--summary` prints the counts |
| `feature-coverage-check.md` | Generated coverage check: counts, Part 2 to 4 gaps, features without a home, per-part summary |
| `handoff-p13.md` | Changes required in the other parts |

`tools/conformance/part12_catalogue.py generate` reads the review CSV; it was rerun, which regenerated `docs/reconciliation/part12/feature-coverage.csv` and `specs/part12-conformance-reference-tools/02-catalogue-crosswalk.inc.md` (no hand edits).

## 1. Method (changes from revision 0.2)

1. Every record was re-curated against the built sources at `758338b`: status, home anchor, constraints, CMAF exception or exclusion, other clauses, requirements and Part 12 statements. Homes use the new anchors (for example P2#segment-list, P2#segment-addressing-features, P2#template-variables, P2#segment-durations, P2#signalled-gaps, P2#gap-free-constraints, P2#segment-availability-general, P2#availability-time-offset, P2#availability-time-complete, P2#producer-reference-time, P3#live-to-ondemand, P3#seeking-trick-modes, P4#live-mpd-update-constraints, P4#live-mpd-last-segment, P4#live-robustness, P4#live-to-vod and subclauses, P4#ll-latency-control).
2. Retired requirements (`status: retired`) and retired catalogue rows, or rows of retired requirements, are skipped.
3. Part 12 statements are bound to a feature by its requirements, by the catalogue column `feature_ids`, and by two mappings kept in the generator until the catalogue carries them: `EXTRA_REQ` (7 requirements) and `P12_FEATURES` (`P12-3-XV-02` and the 24 feature-level statements of Parts 5, 7, 8 and 9).
4. CMAF: the records follow P2#cmaf-exceptions (5 exceptions, 4 exclusions) instead of the nine cases found by the earlier review.
5. Each earlier inconsistency is either resolved (CSV column `resolved_inconsistencies`, with the resolving anchor) or still open; new inconsistencies are marked `new`.

## 2. Counts

| | bc76d78 | 758338b |
|---|---:|---:|
| Features | 182 | 182 |
| supported | 49 | 45 |
| constrained | 82 | 93 |
| excluded | 10 | 12 |
| not addressed | 41 | 32 |
| Features without any home | 34 | 26 |
| Homed in Parts 2 to 4 | 85 | 95 |
| Homed in Parts 2 to 4 without a Part 12 statement | 15 | 5 |
| Features with Part 12 statements | 74 | 114 |
| Part 12 statement IDs traced | 296 of 302 | 449 of 449 active |
| Part 2 to 4 requirements traced | 346 of 362 | 421 of 421 active |
| Inconsistency records (contradictions) | 43 (19) | 5 open, of which 2 with a new conflict |

Status changes (17): `mpd-profiles`, `mpd-suggested-presentation-delay`, `period-id`, `leap-seconds`, `live-to-vod`, `profile-dashif-ondemand`, `profile-dashif-mixed` supported → constrained; `mpd-max-segment-duration`, `edit-lists`, `profile-gap-free` not addressed → constrained; `mpd-availability-end-time`, `mpd-min-buffer-time`, `operating-quality` not addressed → supported; `segment-timeline-extensions`, `segment-sequences`, `profile-other-iso` not addressed → excluded; `segment-gaps` excluded → constrained.

Excluded (12): `period-zero-duration`, `empty-adaptation-set` (ad content only), `content-component`, `segment-list`, `presentation-duration`, `segment-timeline-extensions`, `segment-sequences`, `missing-content-segments`, `utc-scheme-ntp`, `profile-other-iso`, `profile-dashif-legacy`, `mpd-level-content-protection`.

### 2.1 Features by category

| Category | supported | constrained | excluded | not addressed | Total |
|---|---:|---:|---:|---:|---:|
| MPD and presentation | 3 | 10 | 0 | 3 | 16 |
| Periods and multi-Period content | 5 | 5 | 2 | 2 | 14 |
| Adaptation Sets, Representations and descriptors | 5 | 14 | 1 | 8 | 28 |
| Segment information and addressing | 1 | 11 | 5 | 2 | 19 |
| Timing and clock synchronization | 3 | 12 | 1 | 0 | 16 |
| Live services and MPD updates | 2 | 10 | 0 | 1 | 13 |
| Low-latency services | 3 | 6 | 0 | 3 | 12 |
| Profiles and DASH-IF identifiers | 4 | 4 | 2 | 0 | 10 |
| CMAF and media formats | 8 | 8 | 0 | 1 | 17 |
| Content protection | 6 | 5 | 1 | 1 | 13 |
| Events and timed metadata | 1 | 5 | 0 | 1 | 7 |
| Ad insertion | 1 | 1 | 0 | 1 | 3 |
| Delivery, HTTP and client reporting | 3 | 2 | 0 | 6 | 11 |
| Later-edition features without IOP text | 0 | 0 | 0 | 3 | 3 |
| **All** | **45** | **93** | **12** | **32** | **182** |

### 2.2 Features by owning part

P1 4, P2 60, P3 4, P4 31, P5 9, P6 13, P7 8, P8 12, P9 6, P10 7, P11 2, P12 0, none 26. The per-part table with status, mentions, traced requirements and open inconsistencies is in `feature-coverage-check.md`, section 5.

## 3. Cross-part inconsistencies

### 3.1 Resolved (39 of 43)

Resolved by the revised parts (resolving anchor in the CSV and in Part 13, table "resolved inconsistencies"): `mpd-static`, `mpd-media-presentation-duration`, `period-timing` (P2#first-last-period-timing); `dynamic-mpd-live` (P4#live-period-timing); `mpd-profiles`, `profile-dashif-mixed` (P3#mixed-on-demand); `mpd-publish-time` (P4#live-so-requirements); `period-boundary-samples` (P2#samples-on-period-boundaries); `period-splitting` (P2#period-splitting); `content-component`, `cmaf-container`, `text-standalone` (P2#cmaf-exceptions); `trick-mode-attributes` (P3#seeking-trick-modes); `addressing-modes` (P3#segment-information-derivation, P4#live-segment-derivation); `explicit-addressing`, `template-variables` (P4#ll-adaptation-set, P2#template-variables); `segment-list` (P2#segment-list); `pd-delta` (P2#segment-addressing-features); `missing-content-segments` (P2#gap-client-behaviour); `segment-gaps` (P2#signalled-gaps); `necessary-segment-references` (P3#period-timing); `utc-timing`, `utc-scheme-http-ntp`, `utc-scheme-ntp`, `leap-seconds` (P4#live-sync-service); `producer-reference-time` (P2#producer-reference-time); `availability-window`, `availability-time-offset` (P2#segment-availability-general); `availability-time-complete` (P2#availability-time-complete); `mpd-updates` (P4#live-mpd-update-constraints); `live-to-vod` (P2#static-services, P3#live-to-ondemand, P4#live-to-vod); `live-robustness` (P4#live-robustness); `service-description-latency`, `ll-client` (P4#ll-client, P4#ll-so-requirements); and the five errors of the earlier Part 13 (`initialization-set`, `simple-addressing`, `service-description`, `lcevc`, `inband-emsg-events`), corrected in revision 0.2.

17 of the 19 contradictions are resolved; `request-params` and `timed-metadata` remain. `utc-timing` is resolved for live services but has a new conflict (section 3.3).

### 3.2 Still open (3)

| Feature | Inconsistency |
|---|---|
| `profile-dashif-low-latency` | The identifier of Part 4 is not in P1#annex-interoperability-points or the identifier registry and uses the host `www.dashif.org`, unlike P3#ondemand-profile and P2#gap-free-constraints (Part 4 Q2). |
| `request-params` | P1#part-11-additional says Part 11 covers query and token mechanisms; P11#scope does not. |
| `timed-metadata` | P11#specific-metadata-tracks asks for a split between Parts 10 and 11. |

### 3.3 New (2)

| Feature | Inconsistency |
|---|---|
| `utc-timing` | P2#clock-sync says that Part 4 *recommends* UTCTiming in a static MPD with MPD@availabilityStartTime; P4#live-sync-service *requires* it. P3#live-to-ondemand keeps MPD@availabilityStartTime in a converted MPD and is silent on UTCTiming. |
| `cmaf-video-profiles` | P2#cmaf-exceptions excludes the non-CMAF video profiles of IOP v4.3 and says Part 7 defines only CMAF video media profiles; P7#cmaf-media-profiles only recommends CMAF media profiles, lists none, and points to the v4.3 non-CMAF profiles. (Earlier record "Part 7 lists no video media profile", now a conflict with Part 2.) |

No other new conflict was found. Part 1 and Part 7 are published; their items are errata or next-edition candidates.

## 4. CMAF exceptions and exclusions

P2#cmaf-exceptions now states the CMAF exceptions (`text-standalone`, `text-non-cmaf`, `audio-non-cmaf`, `thumbnails`, `cmaf-chunked-delivery`) and exclusions (`content-component`, `profile-other-iso`, `cmaf-video-profiles`, `profile-dashif-legacy`). Part 13 lists them in the clause "CMAF exceptions and exclusions" with a Kind column. Only the ContentComponent exclusion has a requirement sentence; the other three exclusions have no modal requirement and no Part 12 statement (`profile-other-iso` is homed there without a requirement ID).

## 5. Coverage gaps

See `feature-coverage-check.md`. In short:

- Homed in Parts 2 to 4 without a requirement ID (6): `mpd-availability-end-time` (note only), `mpd-min-buffer-time` (note only), `mpd-size-limits` (placeholder), `ll-multicast`, `fast-switching` (placeholders), `profile-other-iso` (exclusion without a requirement sentence).
- Without a Part 12 statement (5): the same without `mpd-size-limits`. `part12_catalogue.py` gives a reason (`NO_STATEMENT`) only for `ll-multicast` and `fast-switching`, so Part 12 Annex A.4 shows an empty reason for the other three.
- With requirements outside the home clause only (7): `mpd-time-shift-buffer-depth`, `period-id`, `period-splitting`, `adaptation-set-structure`, `presentation-time-offset`, `mpd-timeline`, `profile-cmaf`. The home is informative or a definition; the requirements are in sibling clauses.
- No home (26): mostly later-edition MPD features and the extension specifications (MPD Patch, CMCD, Content Steering, MPD Variable Substitution). Placeholder homes (6): `mpd-size-limits`, `trick-mode-attributes`, `ll-multicast`, `fast-switching`, `thumbnails`, `ad-insertion-sgai`.
- Parts 1, 6, 10 and 11 have no Part 12 statements; Parts 5, 7, 8 and 9 have only feature-level experimental statements.

## 6. Changes made in Part 13 (revision 0.3)

- `part13-feature-inventory.bs`: revision 0.3.
- `01-feature-inventory.inc.md`: basis `758338b`; record field "Part 12 statements"; CMAF assumption refers to the Part 2 exceptions and exclusions; parts table updated (Part 2 Timing Model and CMAF exceptions, Part 3 live-to-ondemand and trick modes, Part 4 robustness, live-to-VoD, update constraints); live2vod incorporated; MPD Patch not covered (note in Part 4); tool lens with the seed identifiers.
- `02-inventory-tables.inc.md` (generated): re-curated records; CMAF exceptions and exclusions; open, new and resolved inconsistencies.
- `03-timeline-maintenance.inc.md`: executable-example identifiers are record identifiers; maintenance workflow includes the coverage check and the Part 12 regeneration; open editorial issues; change history 0.3.
- `rag/features/feature-inventory.yaml`: identifiers aligned with the records (`segmenttemplate-number` → `simple-addressing`, `segmenttimeline-time` → `explicit-addressing`, `text-tracks` → `text-imsc1` and `text-webvtt`, each with `previous_ids`); `iopv5_parts: []` for `mpd-patching`, `cmcd` and `content-steering`. Its only code consumer (`tools/reconciliation/check_dash_editions.py`) reads `dash_editions` and `timeline` only.
- `tests/executable-examples.yaml`: `segmenttimeline-time` → `explicit-addressing`.
- CI: `.github/workflows/build.yml` runs `feature-inventory-review.py --check` (see section 8).

## 7. Open questions

Only questions that the specifications and evidence available here do not settle:

1. **Extension specifications.** Should MPD Patch, CMCD, Content Steering and MPD Variable Substitution get IOP v5 text, or stay DASH-IF-IOP extensions that IOP v5 points to? Part 4 says MPD Patch is not covered; the others are not mentioned.
2. **`$Time$` together with `$Number$`.** P2#template-variables carries an Issue on whether one template may use both; not checked against the ISO/IEC 23009-1:2026 text.
3. **Edit lists and producer reference time.** P2#producer-reference-time carries Issue D-T-05; the edit-list rule is a recommendation only.
4. **UTCTiming in a static MPD with MPD@availabilityStartTime** (section 3.3): "shall" (Part 4) or "should" (Part 2 wording), and does it apply to a live-to-on-demand MPD (Part 3)?
5. **Low-latency identifier.** Register `http://www.dashif.org/guidelines/low-latency-live-v5`, or change it to the `dashif.org` host of the other identifiers (Part 4 Q2).
6. **Non-CMAF video profiles.** Part 2 excludes them; Part 7 (published) points to them. Which one is the IOP v5 position until Part 7 is revised?
7. ISO/IEC 23009-1 clause numbers and the "4th" edition of `@availabilityTimeOffset` are still not checked against the edition texts.

## 8. Gates

At the final commit, output outside the repository (Part 13 only):

| Gate | Result |
|---|---|
| `publication/tools/build_all.py --part part13-feature-inventory --die-on warning` | 1 of 1 built, 0 failed |
| the same with `--template` | 1 of 1 built, 0 failed |
| `publication/tools/check_links.py` | 45 files, no issues; no modal keyword in the generated Part 13 tables |
| `tools/reconciliation/requirements_inventory.py all check` | Parts 2, 3, 4: 0 problems |
| `tests/run_mpd_tests.py` | 201 of 201 as expected |
| `tools/conformance/part12_catalogue.py check` | 0 problems |
| `tests/test_workflows.py` | OK (with the new CI step) |
| `tests/test_mcp_server.py` | 5 tests OK |
| `docs/editor-candidate/feature-inventory-review.py --check` | up to date |
