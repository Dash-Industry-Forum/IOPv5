# Campaign 12: profiles stream report

Stream "profiles" of IOPv5 Campaign 12 (on-demand and profile topics, Part 11 additional
technologies). Branch `campaign12/profiles`, based on the integration head `ca01af5`. Work and
commits are local only; nothing was pushed and GitHub was not touched.

Authority: the editor's Campaign 12 instruction (blocks A to E), with the decision document
`docs/editor-candidate/c11/EDITOR-DECISIONS-FINAL.md` (Q1 to Q10, 2.1 to 2.38, FR-01 to FR-05,
R-1) as the detailed evidence. No settled decision was reopened. The standards library is not
accessible to the project, so every ISO claim touched here stays unverified and carries the
convention of qualification B1-2 (`Note: ISO verification pending (V-NN): ...`).

## 1. Commits

| Commit | Content |
|---|---|
| 6f8c29d | Parts 2, 3 and 11: Campaign 12 editor decisions (Q1, 2.1 to 2.3, 2.6, 2.7, 2.32, FR-04, Q4 notes), validators, examples, inventories, Part 12 catalogue and Part 13 inventory regenerated |
| (this commit) | This report |

## 2. Decision items

| Item | Status | What changed |
|---|---|---|
| **Q1** (block A) | Implemented | P3 `#ondemand-profile`: the identifier keeps its IOP v4.3 meaning, wording of alternative B; explicit statement that IOP v5 defines no new profile and removes no constraint. New list item P3-R042 (shall, editor-resolved): the IOP v4.3 3.2.4 presence rules, unless a media-specific part specifies otherwise. New subclause `#ondemand-presence-rules` (4.7.2) restating the 3.2.4 rules and naming the only differing media-part rule (Part 8: `@lang` optional for Adaptation Sets referenced by a Preselection). Validator code P3_ONDEMAND_PRESENCE_RULES (error), with the Preselection exception. Part 12: new P12-3-MPD-24 (editor-resolved, error), mapped to the Conformance Software Schematron RD3.0 to RD3.5 and RD5.0 to RD5.3 (`schematron.sch` 386 to 396, 420 to 426; coverage partial) and to the dashcheck prefix gate, with the note that the 252 campaign 9 findings map to it. 18 Part 3 examples completed with `@maxWidth`, `@maxHeight`, `@maxFrameRate`, `@par`, `@frameRate`, `@sar`; new examples `per-rule/ondemand-presence-rules.mpd` (negative) and `per-rule/ondemand-presence-preselection.mpd` (positive). Part 13 record `profile-dashif-ondemand` updated |
| **Q1 consistency** | Checked | See section 3 |
| **2.1, B1** (Part 11 confirmations) | Implemented | Thumbnail descriptor (P11-R019), no Initialization Segment (P11-R023), tile timing (P11-R026), CMCD (P11-R030), Content Steering (P11-R031, R032), URL parameters (P11-R033): the agreement text of the Part 11 `ed` source class now records the editor's confirmation (`tools/reconciliation/inventory-parts.yaml`); class unchanged (editor-resolved, normative in Part 12). Recorded in `part11-resolution-log.md` |
| **2.2, B1** (MPD Patch by reference) | Implemented | P11 `#mpd-patch`: Issue replaced by a Note (by reference only; the DASH-IF draft provisions are not part of this edition); explicit sentence that not profiling MPD Patch is not a prohibition (B1-1). P11-R029 stays open, P12-11-MAN-07 experimental |
| **2.3** (thumbnail `@timescale`, `@codecs`) | Implemented | P2 `#cmaf-exceptions` item 4 (P2-R216): absence "from all levels of the segment information"; an inherited `@timescale` still applies and absence at a lower level does not override it; the CMAF track constraints (sample timeline, Initialization Segment, brands, codec and media profile signalling) do not apply to image Segments. Matching Note in P11 `#thumbnail-tile-signalling`. P12-2-MPD-91 revision 2 (editorial revision basis). The Part 2 validator already reads the inherited `@timescale`; no code change |
| **2.6** (`@duration` with SegmentTimeline) | Implemented, conservative | The merged recommendation had raised P2-R212 to "shall not" with an error. The instruction makes a shall-not rule and an error depend on Q4, and V-08 is unverified, so P2-R212 is "should not" again, with the note "ISO verification pending (V-08)", which states that a stronger rule without an ISO prohibition would be an additional IOP constraint needing an editor decision. P2_TIMELINE_WITH_DURATION is a warning again; P12-2-MPD-86 revision 3, class experimental by `class_override` (source agreement unchanged: Timing Model, agreed) |
| **2.7** (mixed signalling, V-09) | Implemented | P3-R041 unchanged; notes "ISO verification pending (V-09)" after it and after P3-R036 (the "not checked" remark replaced). Consistent with Q1: the on-demand Periods of mixed content conform to the DASH-IF On-Demand Profile and so to P3-R042 |
| **FR-04** (thumbnail addressing) | Implemented, normative | New subclause P3 `#ondemand-thumbnails` (4.7.3) with P3-R043 (may, editor-resolved): a Thumbnail Tile Adaptation Set in DASH-IF On-Demand Profile content, or in an on-demand Period of mixed content, may use the Part 11 addressing; it is excluded from the profile's Segment structure, Segment Index and MPD information constraints and from the same-structure rule of mixed Periods. The exception does not depend on the `@profiles` semantics (V-09). Validator: such Adaptation Sets are excluded from the on-demand checks and the mixed same-structure check. New example `valid-on-demand-thumbnails.mpd` (accepted by the Part 2, 3 and 11 validators). Part 12: new P12-3-MPD-25 (permission). Cross-reference Note in P11 `#thumbnail-tile-signalling` |
| **Q4 items 1 to 3 and 7** | Pending notes added | V-08: P2-R211 (Issue replaced by the note), P2-R212. V-09: P2-R215, P3-R041, P3-R036. V-01: P2-R111 and P2-R112 (one note after the static-services list), P2-R189, P2-R191, P2-R197, and the P3 clause numbers of the profile. No strength raised; source-agreement status unchanged |
| **2.32, B1** (drafting clauses) | Implemented | "Open Issues and Work Items" removed from Parts 2, 3 and 11. Every row kept in `OPEN-QUESTIONS.md` (mapping paragraph in its introduction; OQ-01, OQ-02, OQ-04, OQ-15, OQ-16, OQ-17, V-01, V-13, V-14); the Part 11 row "Conformance mapping" closed (P12-11-* exist since Part 12 0.10). The link to the removed clause in the Part 2 0.3 change-history row is replaced by plain text; the Part 13 review script no longer names `P3#open-issues` |
| **2.35** (revision bumps) | Implemented | Part 2 0.5 to 0.6, Part 3 0.4 to 0.5, Part 11 0.2 to 0.3, date 2026-12-25; one "Campaign 12: editor decisions implemented" row each. The "(campaign 11)" rows are kept |
| Other 2.x on Parts 2, 3, 11 | Checked | 2.4 and 2.5 (confirmations), 2.18 to 2.21 (Part 13), 2.22 (deferral, OQ-22) need no text change. 2.11 to 2.15 are Part 4; 2.16 and 2.17 are Part 12 |

V-numbers: V-01, V-08 and V-09 reused; **V-14 is new** (ISO/IEC 23009-1 definition of MPD
anchors: reference point of `#t=` for a dynamic MPD with `Period@start` and in a gap between
Periods; Part 11 `#mpd-anchors`; added to `OPEN-QUESTIONS.md` section 5). V-15 to V-19 unused.

## 3. Q1 consistency with Parts 3, 7, 8, 9 and 11

Parts 7 to 9 are published reproductions and were not edited.

| Part | Finding |
|---|---|
| 3 | Consistent after this change: Q1 sentence, P3-R042, the mixed note, FR-04 exception |
| 7 | No conflict. Table 1 (`#content-requirements`) does not list `@maxWidth`, `@maxHeight`, `@maxFrameRate`, `@par`, `@sar` or `@scanType`; it neither requires nor relaxes them. The LCEVC rules on `@width`, `@height` and `@sar` of enhancement Representations are compatible |
| 8 | One explicit difference: Table 4-3 (`#audio-constraints`) makes `@lang` optional for Adaptation Sets referenced by Preselections; Part 3 applies it as "specifies otherwise". `@audioSamplingRate` is "O" and AudioChannelConfiguration "0..N" there: read as general statuses, not as a different rule (see "Needs the editor") |
| 9 | No conflict: IOP v4.3 3.2.4 has no rule for text Adaptation Sets |
| 11 | No conflict: 3.2.4 does not cover image Adaptation Sets; trick-mode Adaptation Sets are video Adaptation Sets and meet 3.2.4 when the content signals the identifier (the Part 11 trick-mode example signals `isoff-on-demand` only). Thumbnail addressing is covered by FR-04 |

## 4. Gates

The 15 CI-equivalent gates (mirror of `.github/workflows/build.yml`), run on the final content of this branch (6f8c29d plus this report; the change-history text added for the live stream afterwards is outside the requirement inventories): all rc=0 (workflows, release_gate, restore, links, inventory_check, inventory_tests, part02_inventory, build, build_template, mpd, poc, schema, mcp, part12_catalogue, part13_inventory).

Other checks: requirement inventories 0 problems (Part 2: 154, Part 3: 29, Part 4: 261, Part 11: 33
sentences); MPD tests 298 of 298; Part 12 catalogue check 0 problems; Part 13 review `--check`
clean. Builds of Parts 2, 3 and 11 (template) without warnings.

## 5. Handoffs

**To the part12 stream (Part 12 change history; I did not edit it):**

1. Row text for the next Part 12 revision: "New statements P12-3-MPD-24 (IOP v4.3 3.2.4 presence
   rules of the DASH-IF On-Demand Profile, editor decision Q1; editor-resolved, error; mapped to
   the Conformance Software Schematron RD3.0 to RD3.5 and RD5.0 to RD5.3) and P12-3-MPD-25
   (Thumbnail Tile Adaptation Sets in on-demand content, FR-04; permission). P12-2-MPD-86 at
   revision 3: experimental by class override until ISO verification V-08 (recommendation 2.6
   as refined by block B2). P12-2-MPD-91 at revision 2 (editorial)."
2. The `part_revision` column now reads Part 2 0.6, Part 3 0.5, Part 11 0.3 (regenerated).
3. The Part 12 prose does not state P12-2-MPD-86 as normative anywhere I found; please check the
   counts in `#conformance-check-classes` after the merge (regenerated Annex A is current).

**To the Part 13 owner:** `02-inventory-tables.inc.md` and `04-coverage-matrix.inc.md` were
regenerated (records `profile-dashif-ondemand` and `thumbnails` name the new Part 3 subclauses).
A Part 13 change-history row may be wanted: "Records `profile-dashif-ondemand` and `thumbnails`:
the Part 3 subclauses on the IOP v4.3 3.2.4 presence rules and on thumbnails (Campaign 12)".

**To the stream for Q3 (timed metadata `@contentType`):** the Issue in P11
`#specific-metadata-tracks` was left in place for that change. If that stream edits Part 11,
it should give me (or the coordinator) its change-history text for the Part 11 0.3 row.

**Live stream (merged as 587f7af):** its Part 2 change (the `prft` edit-list Issue replaced by
"Note: ISO verification pending (V-20)") is named in the Part 2 0.6 row; the removed Part 2
Open Issues row on edit lists is OQ-01 (V-20). Its Part 11 change (FR-01: P11-R016 covers only
repackaged trick-mode Representations, editor-resolved) is named in the Part 11 0.3 row. The
Issue box itself is not edited on this branch; expect the coordinator's merge to take the live
version of `#producer-reference-time` and `#trick-mode-live-to-vod`.

**FR-01:** not done here (live stream); P11-R016 is unchanged on this branch.

**To the coordinator:** `OPEN-QUESTIONS.md` has "Campaign 12 (profiles stream)" lines in OQ-02,
OQ-03, OQ-04, OQ-05, OQ-06, OQ-15, OQ-16, OQ-21, a new V-14 row (added before the coordinator said it adds new V rows centrally; keep or replace it at the merge) and an updated V-01 "Where"
column; the summary rows of OQ-03, OQ-05, OQ-06 and OQ-21 are updated. `tests/mpd-expectations.yaml` changes the expectation of
`per-rule/timeline-with-duration.mpd` from error to warning.

## 6. Needs the editor

1. **Part 8 optional statuses (Q1, "specifies otherwise").** Interim (most conservative, matches
   both validators and loses no rule): only an explicit different rule counts; the "O" of
   `@audioSamplingRate` and the "0..N" of AudioChannelConfiguration in Part 8 Table 4-3 are
   general statuses, so the 3.2.4 rules still apply to on-demand content. Marked in a Note in
   P3 `#ondemand-presence-rules`. If the editor reads them as "otherwise", delete the two audio
   Representation items and the Note sentence.
2. **2.6 strength.** The merged recommendation (shall not, error) was returned to "should not"
   and an experimental warning, as the block B2 direction and qualification B1-2 require while
   V-08 is unverified. If the editor intends the Timing Model rule as a deliberate additional
   IOP constraint independent of ISO, P2-R212 can be "shall not" again with the sentence "This
   is an additional IOP constraint".
3. **Mixed content and 3.2.4.** Q1 covers `dash-if-ondemand`. The validators also apply 3.2.4 to
   `dash-if-mixed` (prefix match). Interim: 3.2.4 applies to the on-demand Periods of mixed
   content (they conform to the DASH-IF On-Demand Profile), not to its live Periods. No text was
   added for live Periods.

## 7. Open items

- V-01, V-08, V-09 and V-14 remain unverified (no standards-library access).
- A Thumbnail Tile Adaptation Set in mixed on-demand content still has to signal a live-profile
  identifier under P3-R028 (images are not ISO BMFF Segments); unchanged, worth a WG comment.
