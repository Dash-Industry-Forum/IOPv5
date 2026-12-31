# Part 11 boundaries with Parts 2, 3, 4 and 10 (campaign 10, Part 11 revision 0.2)

Which part (or external specification) is authoritative for each function near Part 11, and
what Part 11 says about it. Anchors are those of the built documents. Decisions: see
`../part11-resolution-log.md` (D-P11-nn).

| Function | Authoritative part or specification | What Part 11 says | Cross-reference added elsewhere |
|---|---|---|---|
| Trick-mode signalling (`http://dashif.org/guidelines/trickmode`, Trick-Mode Adaptation Sets, `@maxPlayoutRate`, `@codingDependency`) | **Part 11** `#trick-mode-adaptation-sets` (from IOP v4.3 3.2.9) | Requirements P11-R001 to P11-R009 | Part 3 `#seeking-trick-modes` and scope already point to `#trick-mode` (anchor kept) |
| Trick-mode client behaviour | **Part 11** `#trick-mode-client` | P11-R010 (no regular playout) | as above |
| Trick modes in live services | **Part 11** `#trick-mode-live` (from IOP v4.3 4.10.1 to 4.10.3) | P11-R011 to P11-R015; time shift buffer depth per Adaptation Set by reference to Part 4 `#availability-window` | Part 4 `#live-to-vod-client` Note now points to Part 11 `#trick-mode-live` (was: "not part of this edition") |
| Trick modes after live-to-on-demand conversion | **Part 11** `#trick-mode-live-to-vod` (IOP v4.3 4.10.4); the conversion itself is Part 4 `#live-to-vod`, the resulting on-demand service Part 3 `#live-to-ondemand` | P11-R016 (indexed addressing per Period, should) | same Part 4 Note |
| Seeking and random access in on-demand services | Part 3 `#seeking-trick-modes` (informative), Part 2 `#subsegment-information` | none | Part 3 points to Part 11 `#mpd-anchors` for start positions |
| Trick modes with `ssix` / SubRepresentation | not specified in this edition | stated in `#trick-mode-general` | none |
| Image Segments (CMAF exception) | Part 2 `#cmaf-exceptions` item 4 (timing and addressing of Part 2 as far as applicable) | Remaining constraints of Thumbnail Tile Adaptation Sets, P11-R017 to P11-R028 | none (Part 2 already points to Part 11) |
| Thumbnail tile timing | Part 2 `#simple-addressing` | P11-R026: a tile has the time span of the Segment with the same number | none; Part 2 validator exemption is a handoff (below) |
| Timed metadata tracks (ISO BMFF metadata Representations, dispatch, event message tracks) | **Part 10** `#timed-metadata` (published) | Informative boundary; no rule; Issue on `@contentType="meta"` | Part 10 not edited (published); erratum candidate below |
| MPD events and inband events | Part 10 `#mpd-events`, `#inband-events` (published) | none | none |
| MPD updates | Part 4 `#live-mpd-updates`, Part 2 `#mpd-updates` | An MPD obtained with a patch is an MPD update under Part 4 | Part 4 `#live-mpd-updates` Note now points to Part 11 `#mpd-patch` |
| MPD Patch | ISO/IEC 23009-1 (PatchLocation, patch document) | Not profiled; P11-R029 (complete MPD also offered, open); Issue | as above |
| Restart of a live presentation (new `MPD@availabilityStartTime` at the same URL) | Part 4 `#live-mpd-update-constraints` (AST shall not change), `#live-robust-encoder-failure`, `#live-robust-redundancy` | No rule; pointer | Part 4 `#live-mpd-update-constraints` new Note pointing to Part 11 `#restart` |
| Start position from the MPD URL (`#t=`, `#period=`) | ISO/IEC 23009-1 MPD anchors | Pointer; Issue (reference point with `Period@start`) | Part 3 `#seeking-trick-modes` pointer; Part 4 `#live-to-vod-client` already mentions MPD anchors |
| CMCD | CTA-5004; MPD signalling (`ClientDataReporting`) in ISO/IEC 23009-1, 2026 edition | P11-R030 by reference | none |
| Content Steering | ETSI TS 103 998 V1.1.1 | P11-R031, P11-R032 by reference | none |
| URL query and header parameters, variable substitution, tokens | ISO/IEC 23009-1 flexible insertion of URL parameters; application-level token APIs out of scope | P11-R033 (should) | Part 5 `#ad-if7a-decisioning-url-parameters` (uses it) unchanged |
| Low-latency functions (chunked delivery, `prft`, service description) | Part 4, Part 2 | none | none |
| Identifier registration | Part 1 `#identifier-registry-general` | Informative documentation checklist `#registration-process` | none |
