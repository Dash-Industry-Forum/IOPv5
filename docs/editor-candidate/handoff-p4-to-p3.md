# Handoff: Part 4 to Part 3 (editor's candidate 0.5, 2026-12-24)

Part 4 `#live-to-vod` holds the live-side procedure of the conversion of a live service to
on demand (DASH-IF live2vod feature, decision D-P3-06: Part 4 owns the transition). P4-R224
requires the resulting static MPD to conform to Part 2 and to the on-demand constraints of
Part 3. Part 3 needs to state, or confirm, the following for static MPDs that come from a live
service:

1. `MPD@availabilityStartTime` may be present (kept from the live MPD or set later); D-P3-03.
2. `MPD@timeShiftBufferDepth` and `MPD@minimumUpdatePeriod` should not be present (P4-R227;
   D-P3-03 "should not" for live-only attributes). The current
   `validate_part3_on_demand_mpd.py` reports `P3_TIME_SHIFT_BUFFER_DEPTH_PRESENT`; please
   confirm its severity matches "should not".
3. Simple and explicit addressing (`SegmentTemplate` with `$Number$` or `$Time$`) are permitted
   in the static MPD, since the Segment URLs of the live service are kept (P4-R230). If Part 3
   restricts on-demand services to indexed addressing, an exception or a statement for
   converted live content is needed.
4. A `SegmentTimeline` with gaps is permitted (direction C; P4-R229 and P4-R243); the gap-free
   constraint set of Part 2 does not apply unless claimed.
5. `emsg` boxes left in the Segments without an `InbandEventStream` element are ignored by
   clients (P4-R244).
6. Presentation duration: `MPD@mediaPresentationDuration` or the last `Period@duration`;
   the former takes precedence (see also handoff-p4-to-p2.md H-5).

Example: `specs/part04-live-low-latency/examples/live2vod-scheduled-static.mpd` (passes the
Part 2 and Part 3 validators; schema-valid under the 5th and 6th edition schemas).
