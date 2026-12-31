# Campaign 12: live stream report (Part 4, Part 2 timing clauses)

Branch `campaign12/live`, based on integration head `ca01af5`. Implementation commit `98d9d46`;
this report is committed separately. Nothing pushed, no GitHub action.

## 1. What changed

Part 4 is now revision 0.8 (2026-12-25), with one change-history row "Campaign 12: editor decisions
implemented".

| Item | Change | Requirements | Part 12 |
|---|---|---|---|
| Q2 (refined B) | `#ll-so-requirements`: in a multi-Period MPD, an MPD-level `Latency@referenceId` should not be present unless the mapping of the identified ProducerReferenceTime applies throughout the presentation. P4-R252 ("should be present" when there are several `@type`s) is scoped so that it gives way to this rule, which leaves no contradictory "when present" rule. Note on PRFT `@id` scope, the meaning of "applies throughout" (the same wall-clock-to-MPD-timeline offset in every Period) and Period-level references. `#ll-client`: the client uses the referenced PRFT if it is in the current Period; otherwise it uses the applicable PRFT of the current Period, of the referenced `@type` or of the `@type` it selects. Pending notes V-24 | new P4-R284, P4-R285; P4-R252 rebound | P12-4-MPD-88 (validator code), P12-4-CLI-80, both experimental |
| Q2 validator | `P4_LL_LATENCY_REFERENCE_MULTI_PERIOD` (WARNING): continuity is tested per Period and `@type` within PRFT_TOLERANCE. Examples `per-rule/ll-latency-reference-multi-period.mpd` (warning) and `...-continuous.mpd` (accepted). MPD and schema expectations added | P4-R284 | |
| 2.8 / Q4 item 4 | `#ll-prft-linkage`: other flag values are "not assigned by r8; this Part does not declare them invalid". The Issue becomes a V-10 note: r8 mapping, not normative beyond r8, `application` unresolved. The `#ll-prft` guideline cites r8 | P4-R258 unchanged | |
| Q4 item 5 | The Issue on `prft` media time and edit lists becomes a V-20 note, in both Part 4 `#ll-adaptation-set` and Part 2 `#producer-reference-time` | none | |
| 2.9 / Q4 item 6 | The levels are named (MPD element, each Period element), with at most one ServiceDescription without a Scope and one per distinct Scope. V-11 note on precedence; the warning stays a warning | P4-R279 rebound | P12-4-MPD-87 revision 2 |
| 2.10 | `Latency@target` is the target of latency control. A Note separates it from the initial playback position, and low-latency operation at the live edge from regular live | P4-R277 rebound | P12-4-CLI-76 revision 2 |
| 2.12 | The request limit is worded on the Part 2 Segment availability start time without adjustment and on the adjusted one. The text states that the limit does not change the DASH availability times | P4-R278 rebound | P12-4-CLI-77 revision 2 |
| 2.13 | V-23 note: whether ISO/IEC 23009-1 itself requires the first `Period@start` is unverified. The rule applies as an IOP v4.3 requirement. If ISO does not require it, it is recorded as an additional IOP constraint | P4-R276 unchanged | |
| 2.14 | Discontinuous producer mappings at a boundary are handled by latency control. Intended changes are signalled in a ServiceDescription of the new Period. There is an informative bullet in `#ll-latency-control` | P4-R280 to R282 unchanged | |
| FR-01 | P4-R230 applies to Representations whose live Segments are reused. Repackaged Representations (for example trick mode, indexed) are exempt from it and from the SegmentTimeline recommendation. Part 11 P11-R016 is scoped to repackaged trick-mode Representations, and reused ones keep the live addressing. The closing Note in Part 4 is aligned | P4-R230 and P11-R016 rebound, now **editor-resolved** (the Part 12 rule: a change in substance by an editor decision) | P12-4-XV-37 and P12-11-MPD-04 revision 2, editor-resolved |
| FR-02 | An MPD update may add an InbandEventStream element to an existing Period, as published Part 10 `#inband-mpd-update` allows. P4-R273 carries the exception. V-21 note on the ISO update scope | new P4-R283; P4-R273 rebound, stays agreed with revision basis "source: published Part 10" | P12-4-XV-49 experimental; P12-4-XV-47 revision 2 |
| MPD update that makes the MPD static | The Issue in `#live-to-vod-transition` becomes a V-22 note | none | |
| Drafting-only clauses | Part 4 has no "Open Issues and Work Items" clause. All three of its Issue boxes are replaced by pending notes, so the built Part 4 has no Issues Index. The outstanding items are the V-numbers below | | |

Recommendations 2.1 to 2.38 checked against the merged text and decision document section 3. The
only ones that touch Part 4 are 2.8 to 2.15, 2.17 and 2.35. 2.11 and 2.15 are fully implemented
by the merge, and 2.35 is the bump done here. The others are listed above. 2.32 names Parts 2, 3 and
11 only.

Regenerated with the tools: the requirement inventories (rebind, register and annotate for part04
and part11), the Part 12 catalogue (sync and generate, twice), the ledger (three new IDs), the
feature inventory review, and Part 13 tables 02 and 04.

## 2. V-numbers used

Existing: **V-10** (prft flags) and **V-11** (ServiceDescription precedence). New, in this
stream's range:

| V | Claim to verify | Where |
|---|---|---|
| V-20 | ISO/IEC 14496-12: is `prft` `media_time` taken before or after the edit list? | P2 `#producer-reference-time`; P4 `#ll-adaptation-set` |
| V-21 | ISO/IEC 23009-1 MPD update constraints: is adding an InbandEventStream to an existing Period permitted? | P4 `#live-mpd-update-constraints` (P4-R283) |
| V-22 | ISO/IEC 23009-1: is the MPD update that makes the MPD static subject to the update constraints? | P4 `#live-to-vod-transition` |
| V-23 | ISO/IEC 23009-1: is `Period@start` required on the first Period of a dynamic MPD (the early available Period)? | P4 `#live-so-requirements` (P4-R276) |
| V-24 | ISO/IEC 23009-1: what are the selection semantics of the ProducerReferenceTime and its `@type` when `Latency@referenceId` is absent, and is there a rule for MPD-level references in multi-Period MPDs? | P4 `#ll-so-requirements`, `#ll-client` (P4-R284, P4-R285) |

These rows are not added to the verification table in `docs/editor-candidate/OPEN-QUESTIONS.md`.
That file is shared between streams, so the coordinator should add them.

## 3. Gates

`gates.sh` with outdir `scratchpad/c12/gates-live`, run on the final tree (implementation commit
plus this report). All 15 gates pass with rc=0: workflows, release_gate, restore, links,
inventory_check, inventory_tests, part02_inventory, build, build_template, mpd (295 of 295 MPD tests),
poc, schema (247 of 247 in both editions), mcp, part12_catalogue and part13_inventory.

Two problems in an earlier run were fixed:

- Schema expectations for the two new examples were missing. They were added as valid.
- The mcp gate failed once with a Windows file lock while copying an image during the
  build (WinError 32). The rerun passed, and nothing was weakened.

## 4. Handoffs

**Profiles stream (owner of the Part 2 and Part 11 change histories).** Rows needed:

- Part 2: "Campaign 12: the Issue on `prft` media time and edit lists in `#producer-reference-time`
  is replaced by a note 'ISO verification pending (V-20)'; the referring Note says 'see the Note
  below'. No requirement changed." The Part 2 `#open-issues` row "Edit lists and producer reference
  time" still exists. If that clause is removed, the item is V-20.
- Part 11: "Campaign 12 (FR-01): P11-R016 applies to trick-mode Representations that are repackaged
  for the on-demand service; a trick-mode Representation whose live Segments are reused keeps the
  live addressing (Part 4 `#live-to-vod-offering`). P11-R016 becomes editor-resolved." Only the
  `#trick-mode-live-to-vod` clause was edited.

**Part 12 stream.**

- `specs/part12-conformance-reference-tools/01-conformance.inc.md` line 278 still says "Part 4 0.7"
  in prose ("today Part 2 0.5, Part 3 0.4 and Part 4 0.7"). It is not edited here, to avoid
  conflicts with other revision bumps.
- The generated part revision and editions rows now say Part 4 0.8.

**Coordinator.**

- Add V-20 to V-24 to the OPEN-QUESTIONS verification table.
- The Part 13 generated tables still describe the edit-list and live-to-VoD items as an "Issue" or
  "open Issue". Their wording comes from `docs/editor-candidate/feature-inventory-review.py`, which
  belongs to the Part 13 owner.
- The E1 MPEG package can cite V-20 (prft and edit lists), V-10 (flags and `application`) and V-22
  (the dynamic-to-static update).

## 5. Needs the editor

Nothing new changes normative meaning beyond the approved decisions. Two interim choices are marked:

- FR-01 scopes P4-R230 and P11-R016. Under the Part 12 class rule, both are now editor-resolved
  instead of agreed. Both classes are normative.
- The new validator check treats a Period whose start cannot be derived as "not shown to be
  continuous", so it warns. This is conservative, and it is only a warning.

Not done: none of the ISO checks, because the standards library is not accessible. Every claim
listed above stays unverified.
