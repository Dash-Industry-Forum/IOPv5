# Part 13 handoff: changes required in other parts

Source: feature inventory review of the editor's candidate (`docs/editor-candidate/feature-inventory-review.csv`, `.md`, generator `.py`), baseline `bc76d78`, branch `integration/work-p13`.

Every anchor below exists at `bc76d78` (validated by the generator). Where the editor directions move a topic to a new home, Part 13 keeps the existing anchor; the owning part creates the new anchor and Part 13 is regenerated afterwards (section "Home changes"). Feature IDs refer to the records in Part 13 (`#feature-<id>`).

Parts 1, 5 and 7 are published: items for them are errata or next-edition candidates, not edits to the published versions.

## Home changes (Part 13 records to update after the owning part is revised)

| Record | Current home (bc76d78) | Expected home | Direction |
|---|---|---|---|
| `availability-window` | P4#availability-window | Part 2, general availability semantics (Timing Model migration); Part 4 keeps live-specific use | A, D |
| `availability-time-offset` | P4#availability-window | Part 2 (general semantics, inheritance, effective value); Part 4 low-latency use | D |
| `availability-time-complete` | P2#forbidden-techniques | Part 2 (general semantics); Part 4 chunked versus complete-segment availability | D |
| `mpd-time-shift-buffer-depth` | P4#time-shift-buffer | Part 2 (Timing Model) if the general definition moves; Part 4 live use | A |
| `segment-gaps` | P2#gap-handling (forbids gaps) | revised Part 2 clause permitting signalled gaps; status changes from "excluded" to "constrained" | C |
| `missing-content-segments` | P2#segment-loss-handling | revised Part 2 client-behaviour clause | C |
| `profile-gap-free` | none | new Part 2 clause and identifier (evaluate existing identifiers first) | C |
| `live-to-vod` | P4#live-to-vod | Part 2 general conversion rules, Part 3 static result, Part 4 live side (live2vod incorporation) | C |
| `period-splitting` | P2#period-splitting | revised Part 2 clause from live2vod | C |
| `period-boundary-samples` | P2#samples-on-period-boundaries | revised Part 2 clause (derived from agreed documents) | C |
| `edit-lists` | none | Part 2 timing model | E |
| `mpd-patching` | none | Part 4 only if MPD Patch becomes IOP text (open question 1) | G |

Regenerate with `python docs/editor-candidate/feature-inventory-review.py` after changing the `owner` or `refs` of a record; `--check` fails if the generated files are stale, and the generator fails on any anchor that does not exist.

## Part 1 (published; errata candidates)

1. `profile-dashif-mixed`: P1#annex-interoperability-points lists `http://dashif.org/guidelines/dash-if-mixed`, P3#mixed-on-demand uses `.../dash-if-mixed-ondemand`. Align after the Part 3 decision (direction F).
2. `profile-dashif-low-latency`: the identifier of P4#ll-so-general is not listed or registered in Part 1.
3. `request-params`: P1#part-11-additional says Part 11 covers query and token mechanisms; P11#scope does not.
4. `text-standalone`: P1#part-9-text excludes sidecar text files; P2#standalone-text-timing gives them timing rules.
5. `specs/part01-overview/02-architecture.inc.md` line 105: the reference for Part 10 (events) cites `[[!DASHIF-IOP5-PART6]]`.

## Part 2

1. Timing Model migration (direction A): make Part 2 the home of `availability-window`, `availability-time-offset`, `availability-time-complete` and, if moved, the time shift buffer definition (see home changes). Part 13 cites the DASH-IF Timing Model only through Part 2 once done.
2. Gaps (direction C): replace the prohibition of P2#gap-handling by signalled gaps with client behaviour; add the gap-free profile (`profile-gap-free`); align `missing-content-segments` (P2#segment-loss-handling).
3. Period boundaries (direction C): re-derive the decodability rule of P2#samples-on-period-boundaries (PC-P2-05) from the agreed sources; incorporate live2vod into P2#period-splitting (`period-splitting`).
4. Addressing (direction B):
   - P2#segment-information-general: name SegmentList explicitly in the exclusion (`segment-list`).
   - P2#explicit-addressing: list all template identifiers and their status (`template-variables`), and the status of later-edition SegmentTimeline features (`segment-timeline-extensions`, open question 2).
   - P2#indexed-addressing: state the ContentComponent exclusion once for all addressing modes (`content-component`).
   - State the status of `@pdDelta` consistently with Part 5 (`pd-delta`; P5#ad-if4d-ad-content-storage).
5. Timing model (direction E): one rule set for timescales, P2#timing-sampletimeline (`@presentationTimeOffset`) and edit lists (`edit-lists`); state whether the UTCTiming rules of P2#clock-sync apply inside ProducerReferenceTime (`producer-reference-time`).
6. CMAF (direction A): P2#cmaf-structural-model lists one CMAF exception (`text-standalone`); the review found nine (`content-component`, `cmaf-chunked-delivery`, `profile-other-iso`, `profile-dashif-legacy`, `cmaf-video-profiles`, `audio-non-cmaf`, `text-standalone`, `text-non-cmaf`, `thumbnails`). List them or reference Part 13, clause "CMAF exceptions". Close D-P2-08 in the text (`cmaf-container`).
7. Plain MPD syntax without text (decide whether IOP adds anything): `mpd-min-buffer-time`, `mpd-max-segment-duration`, `period-bitstream-switching`, `period-xlink` (general xlink rules; today only P5#ad-if7c-remote-periods), `switching-signalling` (alignment and SAP signalling for CMAF switching sets), `extended-bandwidth` (with P2#bandwidth-signalling).
8. Static presentations: P2#first-last-period-timing requires Period@duration on the last static Period; Parts 3 and 4 accept `MPD@mediaPresentationDuration` alone (`mpd-media-presentation-duration`, `mpd-static`). Keep one rule and let Parts 3 and 4 reference it.

## Part 3

1. P3#common-mpd-requirements: align the `MPD@mediaPresentationDuration` wording with P2#first-last-period-timing (direction F).
2. P3#segment-information-derivation and P3#period-timing: replace the restated addressing and coverage descriptions (`addressing-modes`, `necessary-segment-references`) by references to Part 2; the gap description follows the revised Part 2 (direction C).
3. P3#mixed-on-demand: `Period@profiles` exists in no schema edition (`mpd-profiles`); use Adaptation Set or Representation `@profiles`. Decide one identifier (`profile-dashif-mixed`) and the future of P3#ondemand-profile (`profile-dashif-ondemand`).
4. P3#open-issues (trick mode): P11#trick-mode claims trick modes; reference Part 11 (`trick-mode-attributes`).
5. Live-to-on-demand result (`live-to-vod`): state the static-MPD side of the conversion with reference to Part 2.

## Part 4

1. Clock synchronization (direction E): P4#live-sync-service uses "should" and six schemes including `urn:mpeg:dash:utc:ntp:2014`; P2#clock-sync requires UTCTiming with four schemes plus `http-ntp` for low latency. P4#live-sync-client falls back to the system clock. Align with Part 2 (`utc-timing`, `utc-scheme-ntp`, `utc-scheme-http-ntp`).
2. P4#ll-adaptation-set requires `$Number$` and `$Time$` with SegmentTimeline; P2#explicit-addressing requires either (r8 LL064). Align (direction B); see open question 3. Part 12 check `P12-2-MPD-22` follows the r8 text.
3. `@availabilityTimeOffset`: P4#availability-window forbids Representation-level attributes, r8 allows them (Issue in P4#ll-chunked-as). Resolve with Part 2 (direction D).
4. `@availabilityTimeComplete`: the exception of P2#forbidden-techniques relies on an r8 rule that P4#ll-chunked-as does not state; state it (direction D).
5. ProducerReferenceTime: P4#ll-adaptation-set states only the Adaptation Set placement; add the per-Representation equivalent if justified (direction E).
6. P4#live-segment-derivation: gap and `MPD@mediaPresentationDuration` statements follow the revised Part 2.
7. Duplicates: Period timing (P4#live-period-timing versus P2#first-last-period-timing) and publishTime (P4#live-so-requirements, P4#live-updates-requirements, P2#mpd-updates). Keep the live-specific difference only.
8. Coverage to complete (direction G): MPD updates (P4#live-mpd-updates; decision on MPD Patch, `mpd-patching`), per-element `@timeShiftBufferDepth` (P4#time-shift-buffer), `MPD@availabilityEndTime` (no text), robustness (`live-robustness`), end of live, low-latency client (`ll-client`), latency computation (`service-description-latency`), Service Description elements without text (`operating-quality`, `playback-restrictions`, QualityLatency in P4#ll-so-requirements).
9. Low-latency identifier of P4#ll-so-general: host `www.dashif.org` unlike the other DASH-IF identifiers; confirm and register.
10. `leap-seconds`: today stated only for low latency.

## Part 5 (published; errata candidates)

1. P5#ad-if5-media-presentation-requirements forbids Period@duration on main-content Periods of any IF-5 MPD; P2#first-last-period-timing requires it on the last Period of a static MPD (`period-timing`, open question 4).
2. `@pdDelta` (P5#ad-if4d-ad-content-storage, P5#ad-if5-mpd-proxy-guidelines): align with the Part 2 status.

## Part 6

1. `mpd-level-content-protection`: state whether MPD- and Period-level ContentProtection with `@ref`/`@refId` is permitted (P6#SignalingDRM; next edition).
2. Draft files in `specs/part06-*` that the `.bs` does not include are not covered by the review.

## Part 7 (published; next edition)

1. P7#cmaf-media-profiles lists no video CMAF media profile (`cmaf-video-profiles`).
2. `specs/part07-*/` lines 138 and 148 refer to "subclause 5.1" and "subclause 5.2" without naming the document.

## Part 9

1. Cross-reference P2#standalone-text-timing for sidecar files, or state the exclusion consistently with Part 2 (P9#scope; `text-standalone`).

## Part 11

1. `trick-mode-attributes`: reconcile ownership with Part 3 (P11#trick-mode).
2. `request-params`: add the query and token topic claimed by Part 1, or Part 1 erratum.
3. `timed-metadata`: P11#specific-metadata-tracks asks for a split with Part 10.

## Part 12

1. 15 features homed in Parts 2 to 4 have no check: `mpd-size-limits`, `period-id`, `period-splitting`, `segment-list`, `segment-timeline-extensions`, `utc-scheme-http-xsdate`, `utc-scheme-http-iso`, `utc-scheme-http-head`, `utc-scheme-direct`, `utc-scheme-ntp`, `mpd-location`, `ll-multicast`, `fast-switching`, `profile-dashif-ondemand`, `chunked-transfer`.
2. Six statement IDs are not traced to a feature (manual or general checks): `P12-3-MAN-01`, `P12-4-MAN-03`, `P12-4-MAN-34`, `P12-4-MPD-09`, `P12-4-MPD-25`, `P12-4-MPD-30`.
3. `P12-3-XV-01` and `P12-3-SEG-06` each map two requirements (304 rows, 302 IDs); confirm this is intended.
4. The Part 12 mapping clauses for Parts 5, 7, 8 and 9 have no statement IDs.
5. `P12-2-MPD-22` follows the r8 template-variable text; update with Part 4 item 2.
6. Part 12 can reference features by the stable anchors `feature-<id>` of Part 13.

## Files outside the editable scope of this review

- `rag/features/feature-inventory.yaml`: still the seed with 11 entries; align with the 182 records or generate it from the review (owner of the knowledge base).
- `tests/executable-examples.yaml`: references the seed ID `segmenttimeline-time`; Part 13 maps it to `explicit-addressing`. Rename when the registry is next edited.
