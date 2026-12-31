# Handoff: Part 4 review fixes (fix4) to Part 12, 2026-12-24

Part 4 revision 0.7, branch `integration/fix-p4`. The Part 12 catalogue files were regenerated with
`part12_catalogue.py sync` and `generate` (commit 401f329). The tables say what the Part 12 owner
must check or finish. The per-finding detail is in `review-fixes-p4.md`.

## New identifiers

| ID | Rule | Source | Class | Part 12 statement |
|---|---|---|---|---|
| P4-R270 | MPD ending the presentation is published no later than end − MUP of the previous MPD | v43#4.4.3.1 | agreed | P12-4-XV-44 (cross, no code) |
| P4-R271 | MPD adding a Period is published no later than its start − previous MUP | v43#4.4.3.1 | agreed | P12-4-XV-45 (cross, no code; two-snapshot vector below) |
| P4-R272 | MPD@id, if present, does not change across updates | v43#4.4.3.3 | agreed | P12-4-XV-46 (cross, no code) |
| P4-R273 | Representations with the same @id stay equivalent across updates | v43#4.4.3.3 | agreed | P12-4-XV-47 (cross, no code) |
| P4-R274 | static MPD with availabilityStartTime should contain UTCTiming | v43#4.7.2 | agreed | P12-4-MPD-82 (no code yet) |
| P4-R275 | ServiceDescription@id shall be present | ed#dir-G (6th-edition schema) | editor-resolved | P12-4-MPD-83, P4_LL_SERVICE_DESCRIPTION_ID_MISSING (ERROR) |

## Retired identifiers (never reused)

| ID | Reason | Part 12 statement |
|---|---|---|
| P4-R011 | replaced by the Period end bullet restored from the Timing Model (R4-02); the end is now in the rebound P4-R012 | P12-4-MAN-04 retired |
| P4-R033 | "consistent with" rule replaced by the IOP v4.3 4.4.3.1 deadlines P4-R270/P4-R271 (R4-03) | P12-4-MAN-08 retired |
| P4-R268 | ServiceDescription precedence rule rested on recalled ISO text; withdrawn, open question (R4-25) | P12-4-CLI-72 retired |

## Changed identifiers (rebound, statement revision 2 or higher)

P4-R012 (MAN-05), P4-R020 (MPD-12, element-level TSBD), P4-R047 (XV-14), P4-R063 (MPD-17, shall for
dynamic only), P4-R175 (XV-27, adjusted SAST, Period containing PUBT), P4-R219 (MAN-50), P4-R232
(MPD-68), P4-R234 (MPD-70), P4-R240 (XV-40), P4-R250 (MPD-73, @id sentence split off), P4-R262
(MPD-81, per BaseURL path).

## Validator codes (`validate_part4_live_mpd.py`)

| Code | Change | Requirement |
|---|---|---|
| P4_LIVE_EDGE_TIMELINE | new, ERROR | P4-R175 |
| P4_TIME_SHIFT_BUFFER_DIFFERS | new, ERROR (dynamic MPDs) | P4-R020 |
| P4_LL_SEGMENT_AVAILABILITY_PRESENT | new, ERROR | P4-R106 |
| P4_LL_CHUNKED_SEGMENT_DURATION_ABOVE_HALF | new, WARNING | P4-R117, P4-R118 |
| P4_LL_SERVICE_DESCRIPTION_ID_MISSING | now ERROR and mapped to P4-R275 (was P4-R250) | P4-R275 |
| P4_LL_MPD_VALIDITY_EVENT_VALUE | now INFO: other @value codes are other MPD events | P4-R088 |
| P4_AVAILABILITY_WINDOW_DIFFERS, P4_AVAILABILITY_ON_REPRESENTATION, P4_LL_AVAILABILITY_NOT_ON_ADAPTATION_SET, chunked ATO/ATC codes | per BaseURL path; ATC parsed as xs:boolean (fixes false errors R4-19, R4-20, R4-24) | Part 2 P2-R169/P2-R206 (the first two), P4-R262, P4-R260/P4-R261 |
| P4_LL_ADAPTATION_SET_MISSING | media type also from Representation @mimeType/@codecs (R4-23) | P4-R089 |
| PRFT codes | Adaptation Set level PRFT uses each Representation's timescale; Representation-level PRFT is checked (R4-22) | P4-R094; Part 2 P2-R176 (MAPPING_CONFLICT) |
| P4_UTC_TIMING_SCHEME_NOT_PERMITTED | http-ntp allowed only in a Part 2 low-latency service (profile or Latency@target) | P4-R063 |

## For the Part 12 owner

- **Stale code.** The `sync` step adds codes but never removes them. P12-4-MPD-73 (P4-R250) still
  lists P4_LL_SERVICE_DESCRIPTION_ID_MISSING. That code now belongs only to P12-4-MPD-83. Remove it
  from MPD-73 in `check-catalogue.csv` and `crosswalk.csv` with the Part 12 tooling. Part 4 rules
  forbid hand edits.
- **Two-snapshot vector.** `per-rule/live-end-published-late.mpd` is a negative vector for P4-R270
  (end − MUP deadline). It needs the previous MPD snapshot, so the single-MPD validator reports
  nothing, and the expectation is `{}`. Classify it as a cross-snapshot vector (class `cross`), not
  as an MPD check.
- **Schema-invalid vector.** `per-rule/ll-service-description-id-missing.mpd` is valid under the
  5th-edition schema and intentionally invalid under the 6th edition (SCHEMAV_CVC_COMPLEX_TYPE_4).
- **Part revision.** The part revision in the catalogue is now "Part 4 0.7".
