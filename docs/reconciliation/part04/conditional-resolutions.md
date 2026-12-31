# Part 4: resolutions that depend on open Part 2 decisions

Status: proposals for discussion. Nothing in this document is agreed. The Part 2
decisions D-P2-01 to D-P2-12 are open; the Part 2 texts referred to here are proposals
(draft pull request #125), not agreed requirements.

For each Part 4 topic that depends on a Part 2 decision, this document shows what Part 4
would say under each Part 2 option, and the effect on the Part 4 validator
(`tools/validation/validate_part4_live_mpd.py`) and on the Part 4 rows of Part 12.
Requirement identifiers (P4-Rnnn) are those of [requirements.yaml](requirements.yaml);
line numbers refer to the Part 4 sources in `specs/part04-live-low-latency/`.
Questions P1 to P11 are those of [proposals.md](proposals.md).

## Boundary between Part 2 and Part 4

The resolutions below keep one principle: a rule that applies to every DASH-IF
presentation, static or dynamic, belongs in Part 2; a rule that applies only to live or
low-latency services belongs in Part 4. Part 4 refers to Part 2 for common rules instead
of restating them.

| Rule | Home | Reason |
|---|---|---|
| Segment addressing modes, `S` element semantics, gaps and overlaps in segment references | Part 2 | Same for static and dynamic presentations |
| Period timing, connectivity and continuity; first and last Period | Part 2 | Same for every presentation; Part 4 only adds that Periods can be added and removed by MPD updates |
| Clock synchronization mechanism (UTCTiming presence, schemes, client rule) | Part 2 | Needed by every dynamic presentation; Part 4 adds the low-latency restriction |
| `@availabilityTimeComplete` in general (forbidden or not) | Part 2 | A technique of the timing model; the low-latency exception is defined by Part 4 terms |
| Availability window, time shift buffer, presentation delay | Part 4 | Only dynamic presentations have them (today in Part 4, Timing Model text) |
| MPD updates: snapshot validity, adding and removing content, end of live, refreshes | Part 4 | Live services only; the allowed changes to `S` elements are an addressing rule and belong in Part 2 (D-P2-07 item 6) |
| Low-latency service offering: service description, Low-Latency Adaptation Sets, producer reference time, Resync, chunked delivery, client | Part 4 | Service-specific |

The duplicated Period text in Part 4 (00-live-services:87-92, P4-R004 and P4-R005: first
Period at or after the zero point, last Period with `@duration`) has the same words as
Part 2 and does not depend on any decision. The editorial change set replaces it by a
reference to Part 2.

## R1 UTCTiming (D-P2-02)

**Part 4 today.** Live clause: UTCTiming *should* be present (P4-R063), six schemes
including `ntp` and `http-ntp`; rules for MPDs without UTCTiming: the service makes
Segments available against a globally accurate clock (P4-R064), the client uses its
system clock (P4-R066). Low-latency clause: at least one UTCTiming *shall* be present,
millisecond accurate, restricted to `http-xsdate`, `http-iso`, `http-ntp` (P4-R083), and
the UTCTiming inside ProducerReferenceTime is identical to one in the MPD (P4-R096) and
across Low-Latency Adaptation Sets (P4-R091).

| D-P2-02 option | Part 4 live clause | Part 4 low-latency clause | Validator | Part 12 |
|---|---|---|---|---|
| (a) shall; four Timing Model schemes; `http-ntp` in addition for low latency | Replace P4-R060 to P4-R068 by a reference to Part 2 Clock Synchronization; delete the "no UTCTiming" rules P4-R064 and P4-R066 (no longer possible); keep P4-R062 (service clock from a globally accurate source) and P4-R067 (inaccuracy of the timing source) as live-service guidance | No change: the list is a subset of what Part 2 allows plus `http-ntp`, which (a) admits for low latency | `P4_UTC_TIMING_MISSING` becomes ERROR (Part 2 rule); new check: scheme in the permitted list; low-latency list ERROR | Clock row: one candidate check, "shall", four schemes plus `http-ntp` in low latency |
| (b) should, as in Part 4 today | No change; Part 2 states the same "should" and the six schemes, Part 4 refers to it | The low-latency "shall" stays a Part 4 restriction; `http-ntp` is in both lists | No change (WARNING); new check for low latency only: UTCTiming present (ERROR), scheme in the three-scheme list (ERROR) | Clock row: "should" for live, "shall" for low latency |
| (c) as (a), `http-ntp` for all services | As (a) | As (a) | As (a) with five schemes | As (a) |

Open under every option: whether the scheme rule also covers UTCTiming inside
ProducerReferenceTime (D-P2-02 open item 1). Part 4 already requires that element to be
identical to one in the MPD, so under (a) and (c) the rule is met whenever the MPD-level
rule is met; no Part 4 text is needed.

Note for the Working Group: no tested client implements `http-ntp` (see D-P2-02), and
livesim2 cannot emit it. Under every option the low-latency list keeps it, because r8
requires it.

## R2 `@availabilityTimeOffset` and `@availabilityTimeComplete` in low-latency services (D-P2-01, P1)

**Part 4 today.** Low-Latency Segment Adaptation Set: both attributes absent (P4-R106,
independent of D-P2-01). Low-Latency Chunked Adaptation Set: the r8 rules (clause
9.X.4.5, item 5) are not included; an Issue says so (02-low-latency:285-288). Availability
window: no attributes that affect the window on Representation level (P4-R020),
`TotalAvailabilityTimeOffset` is the sum of all applicable values (00-live-services:220-222).
Client: parses both attributes, requests the next Segment after the last chunk of the
previous one when `@availabilityTimeComplete` is `false` (P4-R142, P4-R143).

| D-P2-01 option | Part 4 Low-Latency Chunked Adaptation Set | Availability window (P4-R020) | Client (P4-R143) | Validator | Part 12 |
|---|---|---|---|---|---|
| (a) forbidden, except `false` on a SegmentTemplate or BaseURL that applies to a Low-Latency Chunked Adaptation Set | Add the r8 item 5 rules in element terms: `@availabilityTimeComplete="false"` and a finite positive `@availabilityTimeOffset` on the SegmentTemplate (or BaseURL) at Adaptation Set level; on Representation level only if P1 allows it. Write `false`, not `FALSE` (not an xs:boolean lexical form) | Depends on P1: either keep the Representation-level prohibition (r8 Representation-level option dropped) or add an exception for Low-Latency Chunked Adaptation Sets | Keep | New checks: attribute absent except as allowed; `false` only with a finite positive offset, ServiceDescription and ProducerReferenceTime | Availability row: candidate check settled |
| (b) rule removed from Part 2, left to Part 4 | Part 4 must also restate the prohibition for all other live services, then add the chunked rules as under (a) | As under (a) | Keep | As under (a), plus the general prohibition in Part 4 | As under (a) |
| (c) allowed in general | Chunked rules as under (a); other live services may use the attribute, and the client rule then applies to them too | P1 still open | Applies to all services | Only value checks | Availability row: value checks only |

Independent of the option, two questions remain for Part 4 (proposals.md P1, issue #41):
may `@availabilityTimeOffset` appear on more than one level, and are the values added
(Part 4 today, shaka) or does the deepest level win (dash.js)? The answer needs the
semantics of ISO/IEC 23009-1, which were not checked.

## R3 Gaps in the SegmentTimeline (D-P2-03)

**Part 4 today.** "Gaps are possible and indicate that no media is present for the gap"
(00-live-services:162-163; descriptive text, no requirement identifier).

| D-P2-03 option | Part 4 | Validator | Part 12 |
|---|---|---|---|
| (a) no gaps or overlaps within a Representation | Delete the sentence; refer to Part 2 Gaps and Discontinuities and Segment Loss Handling | None in Part 4; the check belongs to the Part 2 validator | Part 2 row |
| (b) signalled gaps allowed | Keep the sentence, and refer to the Part 2 rule that allows them | None | Part 2 row |

## R4 Multiple Periods in live services (D-P2-04 to D-P2-06)

**Part 4 today.** Content may be offered as one or several Periods (P4-R018); Periods may
be added and removed by MPD updates (P4-R040, P4-R045, P4-R049); the low-latency client
text does not address Period boundaries.

| D-P2-04 to -06 | Part 4 |
|---|---|
| Part 2 adopts the Timing Model Period rules (PC-P2-04 to -06) | Refer to Part 2 for connectivity, continuity, samples on Period boundaries and Period splitting; add one sentence that a new Period added by an MPD update follows the same rules. Low-latency client: consider a note on joining and catch-up across Period boundaries (no source in r8; a question for the Working Group) |
| Part 2 keeps its baseline text | Same references; the baseline Part 2 requires adjacent Periods and a continuous timeline, which the Timing Model does not (see the Timing Model coverage) |

No validator change: multi-Period checks belong to the Part 2 validator.

## R5 MPD updates and `S` elements (D-P2-07, D-P2-08)

**Part 4 today.** MPD update rules from the Timing Model: snapshot validity (P4-R036 to
P4-R038), adding content (P4-R039 to P4-R042), removing content (P4-R043 to P4-R049),
end of live (P4-R050 to P4-R053), refreshes (P4-R054 to P4-R056).

| Decision | Part 4 |
|---|---|
| D-P2-07 (a) adopted, item 6 in Part 2 | Keep the Part 4 update rules for Periods and Segment references; refer to Part 2 for the allowed changes to `S` elements |
| D-P2-07 (b) or (c) | Part 4 states the allowed changes to `S` elements itself, as live-service text, with the Timing Model wording |
| D-P2-08 Q2 (a) replace the Timing Model | The update rules stay in Part 4 as the normative text; the missing Timing Model statements on Period, Adaptation Set and Representation identity across updates (see the Timing Model coverage) are added to Part 4 |
| D-P2-08 Q2 (b) reference the Timing Model | Part 4 can shorten the update clauses to a reference and keep only what the Timing Model does not say |

The low-latency addressing rule "SegmentTimeline … with `$Number$` and `$Time$`"
(P4-R101, from r8) is a Part 4 question (P3): read literally, it requires both
identifiers. r8 itself points the other way: its live offering text supports "the
SegmentTimeline as either `$Number$` or `$Time$`", and its packager table uses one or the
other. "or" is therefore probably intended. The validator accepts either until the Working
Group decides.

The live clause sentence "A negative `@r` repeats until the next `@t` or the Period end"
(`00-live-services`, no keyword) describes ISO/IEC 23009-1 semantics, which also allow a
negative `@r` on an `S` element that is not the last. If D-P2-07 (a) adopts the Timing
Model rule (negative `@r` only on the last `S` element), Part 4 should restrict the sentence
or replace it by a reference to Part 2. Under (b) or (c) it can stay as a description.

## R6 Home of the Timing Model rules (D-P2-08)

The [Timing Model coverage](timing-model-coverage.md) lists the Timing Model statements
that have no counterpart in Part 2 or Part 4. Under D-P2-08 Q2 (a), each needs a home:
the coverage document recommends Part 4 for the live-only rules (mostly MPD updates) and
Part 2 for the others. Under Q2 (b), Part 4 can reference the Timing Model and add
nothing.

The time shift buffer, availability window, presentation delay and end-of-live text of
Part 4 (P4-R020 to P4-R031, P4-R050 to P4-R053) is Timing Model text under both options.
Issues #50, #83, #84 and #85 ask for changes to this text; their "suggested approach"
lists are proposals. Leap seconds (P4-R084 to P4-R086): a Part 4 rule from r8 under both
options.

## R7 Profile identifiers (related to D-P2-10)

**Part 4 today.** The low-latency identifier `http://www.dashif.org/guidelines/low-latency-live-v5`
(P4-R072, P4-R073). The validator keys its low-latency checks on it.

D-P2-10 is about signalling multi-Period CMAF content (P2-R106, P2-R107), not about the
low-latency identifier. It touches Part 4 only through the general question it raises: whether
IOP v5 defines identifiers, and where they are listed.

| Decision | Part 4 |
|---|---|
| D-P2-10 (a) delete P2-R106/R107 | No change. The low-latency identifier stays a Part 4 definition |
| D-P2-10 (b) a v5 identifier registry in Part 1 | The registry should list the low-latency identifier too, with a reference to Part 4 |
| D-P2-10 (c) reuse the v4.3 mixed on-demand identifier | No change for Part 4 |

Under every option the identifier itself stays as it is.

## Topics that do not depend on a Part 2 decision

Service description, Latency, PlaybackRate and Scope (P4-R075 to P4-R082); the
Low-Latency Segment Adaptation Set (P4-R103 to P4-R107); the producer reference time
constraints (P4-R094 to P4-R098); Resync signalling (P4-R112, P4-R116 to P4-R124); MPD
validity events (P4-R057, P4-R058, P4-R087, P4-R088). The validator checks those that a
single MPD can show.

Questions that need a Part 4 decision but no Part 2 decision: P2 (presentation latency
formula; r8 contradicts itself), P3 (`$Number$` and `$Time$`), P4 (segment duration
variation), P5 (robustness; r8 refers to a clause that does not exist), P6 (`emsg`
placement, with Part 10), P10 (producer reference time flags and formula).
