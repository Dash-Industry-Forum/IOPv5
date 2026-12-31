# Handoff: Part 3 to the other parts (editor's candidate 0.3, 2026-12-24)

From branch `integration/work-p3`. Only Part 3 files were edited. Items for Part 12 are in
`handoff-p3-to-p12.md`; the resolutions are in `part03-resolution-log.md`.

## Part 1 (published; errata candidates, not edits)

1. **Mixed on-demand identifier.** Part 3 now uses `http://dashif.org/guidelines/dash-if-mixed`,
   the spelling of Part 1 Annex A (`specs/part01-overview/02-architecture.inc.md` line 281), so
   the mismatch reported by the Part 13 review (Part 1 item 1) is gone and no erratum is
   needed for the identifier itself. Optional erratum: note in the Annex A row that IOP v4.3
   clause 3.10.4 spells it `.../dash-if-mixed-ondemand`, which IOP v5 Part 3 treats as
   equivalent for clients (P3-R038) and discourages for content (P3-R037).
2. **Defining part of the on-demand identifiers.** The Annex A rows for `dash-if-ondemand` and
   `dash-if-mixed` give version 4.3 only. Erratum candidate: add that IOP v5 Part 3
   (`#ondemand-profile`, `#mixed-on-demand`) keeps both with their v4.3 meaning.
3. **Defect found in passing.** The Annex A row for `http://dashif.org/guidelines/dash-if-main`
   shows the text "Error! Reference source not found." instead of the name of the
   interoperability point (line 279). Erratum candidate (outside Part 3; reported only).

## Part 2

1. Part 3 relies on these Part 2 anchors; keep them stable: `#static-services`,
   `#first-last-period-timing`, `#necessary-references-static`, `#signalled-gaps`,
   `#gap-client-behaviour`, `#gap-free-constraints`, `#segment-information`, `#segment-list`,
   `#segment-template-parameters`, `#explicit-addressing`, `#simple-addressing`,
   `#simple-addressing-inaccuracy`, `#segment-list-computation`, `#segment-time-mapping`,
   `#indexed-addressing`, `#index-segment-structure`, `#subsegment-information`,
   `#multi-period-profile-signalling`, `#good-multi-period`, `#period-connectivity`,
   `#segment-availability-general`.
2. `#multi-period-profile-signalling` says the mixed on-demand identifier "is specified for IOP
   v5 by Part 3, with per-Adaptation-Set signalling": this is now true (P3-R028). No change
   needed.
3. `#index-segment-structure` gives the `sidx` field values as "should" for all indexed
   addressing; Part 3 makes them "shall" for the DASH-IF On-Demand Profile (P3-R031). If Part 2
   ever makes them "shall", P3-R031 becomes a restatement and can be retired.
4. D-P3-05 assigned `#t=` media fragments and MPD anchors (issue #77) and restart (issue #82)
   to Part 2, for all presentations. Part 2 has no text on either; Part 3 has none either.
   Decide whether Part 2 takes them (they are not on-demand specific).

## Part 4

1. The items of `handoff-p4-to-p3.md` are confirmed (see the resolution log). `#live-to-vod`
   P4-R224 ("the resulting static MPD conforms to Part 2 and to the on-demand constraints of
   Part 3") can now point to Part 3 `#live-to-ondemand`.
2. `live2vod-scheduled-static.mpd` is used as a positive Part 3 vector
   (`tests/mpd-expectations.yaml`, Part 3 section). If the file is renamed or removed, update
   that entry.

## Part 11 (not edited; question for its editor)

1. **Trick-mode ownership.** The Part 13 review found that Part 3 (`#open-issues`, scope) and
   Part 11 (`#trick-mode`) both claimed trick modes. Part 3 now states no trick-mode rule and
   refers to Part 11 `#trick-mode` in `#seeking-trick-modes` and in its scope (D-P3-05). Part 11
   is asked to confirm that it owns trick-mode signalling (for example `@maxPlayoutRate`,
   `@codingDependency`, trick-mode Adaptation Sets of IOP v4.3 3.2.9) and client behaviour for
   both on-demand and live services, and to keep the anchor `#trick-mode` stable.

## Part 13 (not edited)

1. The records `profile-dashif-mixed` ("Each Period signals its structure"),
   `profile-dashif-ondemand` ("Historic identifier; status open"), `mpd-static` ("the last
   Period has Period@duration (P3#period-timing)"), `segment-gaps` and
   `trick-mode-attributes` describe the earlier Part 3 text. Suggested updates: mixed: identifier
   `dash-if-mixed`, per-Adaptation-Set `@profiles` (P3-R028, R035 to R038); on-demand: kept with
   the v4.3 constraints (P3-R016 to R021, R030 to R033); static: duration by `Period@duration`
   or `MPD@mediaPresentationDuration` (Part 2); trick modes: owned by Part 11, Part 3
   references only. New Part 3 anchors that records can use: `#live-to-ondemand`,
   `#ondemand-profile-mpd`, `#seeking-trick-modes`.
2. `python docs/editor-candidate/feature-inventory-review.py --check` reports the generated
   files out of date; this is already the case on the base commit e6ab8a1, before any Part 3
   change.

## DASH-IF Conformance Software (owner decision; nothing filed)

1. `app/Modules/IOP/MPD/OnDemand.php` checks `SegmentTemplate@indexRange` (IOP v4.3 Table 6
   error); Part 3 requires `SegmentBase@indexRange` (P3-R017).
2. `app/Modules/IOP/MPD/MixedOnDemand.php` and `schematron/schematron.sch` (Period rule)
   require `Period@profiles`, which fails the tool's own schema step; Part 3 uses Adaptation
   Set or Representation `@profiles` (P3-R028).
3. `app/Modules/IOP/MPD/Live.php` misspells `urn:mpeg:dash:profile:isoff-live:2011` and
   `http://dashif.org/guidelines/dash-if-ondemand`, so its check never runs.
