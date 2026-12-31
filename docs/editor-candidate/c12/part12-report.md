# Campaign 12: part12 stream report (conformance framework)

Branch `campaign12/part12`, based on `ca01af5`. Commits (oldest first):

| Commit | Item |
|---|---|
| `43489a8` | FR-03: the Part 12 class follows the requirement status of the part |
| `9b8946c` | B1-2: requirements awaiting ISO verification are flagged in Part 12 |
| `4b38929` | Q3 (integration side): timed metadata `@contentType` `application` |
| `ae23a26` | Part 12 0.12 and Part 13 0.5: Campaign 12 change-history rows |
| (this report) | report |

No push, no GitHub write, no upstream comment. Part 10 (published reproduction) is not changed.

## 1. FR-03: class follows the requirement status

**Cause.** `classify()` read only the `agreement` field, which names the source and its agreement. Part 4 and
Part 11 record the status of the requirement in the part (agreed, editor-resolved, open) in `disposition`.

**Fix** (`tools/conformance/part12_catalogue.py`):

- `classify()` returns editor-resolved when `disposition` is `editor-resolved`.
- `direction_of()` reads the direction from `depends_on` (`dir-A` to `dir-H`, plus register IDs), but only when the
  source, the rationale and the history name no direction. The direction of every other statement stays as it was.
- A class change of an active statement is a new statement revision. The earlier `revision_note` is kept and the new
  note is appended (`rev N: class agreed -> editor-resolved: ...`).

**Result.** 20 statements of 19 Part 4 requirements changed from agreed to editor-resolved, each with its direction:

- P12-4-MPD-16, -27, -45, -68, -70, -79, -80
- P12-4-SEG-04 to -06
- P12-4-CLI-34, -42, -61, -68, -75
- P12-4-XV-35
- P12-4-MAN-48, -51, -59, -60

Statement IDs and the ledger are unchanged. P4-R012 was already held experimental by its `class_override`. Six
retired statements of editor-resolved Part 4 requirements change only the class they record, with no revision.

The rule is generic, so it also covers the statements added on integration after `ca01af5`. I simulated this on the
integration head `3a15242` by copying in my tool and running sync, generate and check: 0 problems.

- P12-3-MPD-24 and -25 are editor-resolved through their `agreement` field. FR-03 does not change them.
- P4-R230 and P11-R016 (the live stream's FR-01 change) stay editor-resolved.
- P12-3-MPD-24 becomes experimental because of B1-2 (section 2), not because of FR-03.

## 2. B1-2: requirements awaiting ISO verification

**Detection.** The tool reads the notes that start exactly `Note: ISO verification pending (V-NN)` in the sources of
Parts 2, 3, 4 and 11, using the same text-block reader as the requirement inventories. Each note is matched to a
requirement by its position in the same clause:

1. **Paragraph.** The note belongs to the requirement sentences of the nearest preceding paragraph that holds a
   requirement.
2. **List item.** If that text is a list item, the note belongs only to the last requirement sentence of the item.
   A list item can hold nested items and paragraphs, and a note at its end follows its last requirement.
3. **What is passed over.** Other notes, and paragraphs without a keyword (for example an explanation of the rule just
   stated).
4. **What stops the search.** A heading, or a list item without a requirement.

The tool records the results in:

- the new column `iso_verification` in the catalogue and the crosswalk;
- the new column ISO and a count in Annex A;
- the new generated file `docs/reconciliation/part12/iso-pending.csv`. It lists every note with its line, its
  requirements, their statements, those held experimental, and the notes that follow no requirement.

**Class rule** (Part 12 `#iso-verification-pending`). A statement of a requirement that carries such a note is
experimental, with the reason, when both of the following hold:

- **It could fail.** Its severity is error, or a code linked to it in `code-links.csv` has check severity error.
- **It rests on the ISO claim alone.** The requirement has no agreed DASH-IF source of its own (`tm`, `v43`, `r8`,
  `l2v`): it restates ISO/IEC 23009-1, or it is an editor resolution or an interim rule.

A statement whose requirement has an agreed DASH-IF source keeps its class. That requirement applies as DASH-IF text
whatever the ISO answer, as the Part 4 V-23 note states for P4-R276. Warnings, permissions and informative statements
keep their class, because they cannot fail. When the note is removed, the statement returns to its class in a new
revision.

My base has no notes, so nothing changes on this branch. Simulated on integration `3a15242`:

- The tool finds 20 notes. 17 of them match a requirement; V-10, V-11 and V-14 follow no requirement sentence.
- 7 statements are held experimental:
  - P12-2-MPD-73 (P2-R189) and P12-2-MPD-75 (P2-R191): ISO restatements;
  - P12-3-MPD-15 (P3-R028) and P12-3-MPD-23 (P3-R041): V-09;
  - P12-3-MPD-24 (P3-R042): V-01;
  - P12-4-MPD-74 (P4-R251): V-24;
  - P12-4-XV-23 (P4-R102): V-20.
- P12-2-MPD-86 was already experimental through the profiles stream.

**Placement problems in the integration notes** (handoffs, section 7). These notes are matched to the wrong
requirement, or to too few:

- Part 3 V-01 (`01-on-demand.inc.md:267`, after the on-demand list) is about the clause numbers of P3-R030 and
  P3-R016, but it follows the last item, P3-R042. As placed, it holds P12-3-MPD-24 experimental.
- Part 4 V-20 (`02-low-latency.inc.md:303`) is about `prft` and edit lists, but it follows the Segment-duration
  paragraph P4-R102. As placed, it holds P12-4-XV-23 experimental.
- Part 2 V-01 (`01-core-cmaf.inc.md:1832`) says "the first two items" (P2-R111 and P2-R112), but it follows the list,
  so only P2-R114 is matched.
- Part 4 V-22 (`00-live-services.inc.md:1133`) matches P4-R242 only, not P4-R241.

A note that is meant for an item of a list must be indented under that item.

## 3. 2.17: identifier audit

**Scope.** I checked every P12 ID in five records against the append-only ledger (`id-ledger.csv`) and the catalogue
(`check-catalogue.csv`):

- `RECOMMENDATIONS-TABLE.md`
- `EDITOR-DECISIONS-FINAL.md`
- `recommendations-commits.md`
- `recommendations-port-report.md`
- `decisions-report.md`

**Findings.**

- **P12-4-MPD-86 is not used twice.** P12-2-MPD-86 (P2-R212, decision 2.6, `P2_TIMELINE_WITH_DURATION`) and
  P12-4-MPD-86 (P4-R276, decision 2.13, `P4_FIRST_PERIOD_START_MISSING`) are two ledger entries with different part
  prefixes. Each has one requirement, kind and code. The apparent duplicate is the shared number 86 when the part
  prefix is dropped. Every record cites the full ID with the correct requirement.
- **No ID names two distinct requirements or kinds.** All five records cite their IDs consistently with the ledger.
  The only mismatches my script reported are range rows ("P12-4-CLI-76 to P12-4-CLI-79"), which are correct.
- **Ledger and catalogue are consistent.** Every ID appears once in the ledger. The catalogue rules R12-01 hold
  (0 problems).
- **Statements with more than one requirement.** Only P12-3-XV-01 (P3-R017 and P3-R021) has two, and the ledger
  registers both.
- **Requirements with more than one active statement.** These are splits per keyword (R12-04: P2-R136, P4-R107,
  P4-R110, P4-R117, P4-R142, P4-R143) or the four parts of P3-R031 (P12-3-SEG-10 to -13). They are distinct checks
  with distinct IDs.
- **One validator code linked to several statements.** This is true of 17 codes, for example
  `P2_GAP_FREE_VIOLATION` and `P4_LL_SERVICE_DESCRIPTION_MISSING`. It is a mapping-granularity point (one finding is
  reported on each statement), not an ambiguity of identifiers. I recorded it and changed nothing.
- **Count error in the records.** 2.17 reads "ten new Part 12 statements". The ledger has nine new IDs:
  - P12-2-MPD-91, P12-3-MPD-23;
  - P12-4-MPD-86, -87;
  - P12-4-CLI-76 to -79;
  - P12-4-XV-48.

  The tenth change is the revision of P12-2-MPD-86. I left the settled records unchanged; this is the correction.
- **Outdated record.** The records say "P12-2-MPD-86 normative (agreed, error)". On integration it is revision 3,
  experimental, because 2.6 returned to "should not" under V-08.

**Fixes.** No new ID was needed for the audit. This stream appends exactly one ID, P12-10-MPD-01, for Q3.

**Ledger at merge.** The coordinator asked how the ledger handles a collision. Since `ca01af5`, integration added
P12-3-MPD-24/-25, P12-4-MPD-88, P12-4-XV-49 and P12-4-CLI-80; this branch adds only P12-10-MPD-01, in a new prefix,
so nothing collides.

If two branches ever append the same number for different requirements, the row-by-row merge gives one ledger row
and two catalogue rows with different requirement sets. The check then fails with "requirement(s) ... not in its
ledger set; an ID is never repointed" or "kind ... differs from the ledger". The fix is to keep the ledger entry of
the branch merged first and give the other statement the next free number.

## 4. Q3 on the integration side

- **Part 11.** In `#specific-metadata-tracks` the Issue becomes a Note. It records:
  - decision Q3 (`application`), as an approved technical correction of Part 10;
  - that the published Part 10 5.0.0 says `meta` until the corrected edition is published;
  - that the Part 12 check is experimental until then.

  The Q3 row is removed from the Part 11 open-questions table, as on integration. No requirement sentence changes.
- **Part 12.**
  - New feature-level statement P12-10-MPD-01 (mpd), appended to the ledger.
  - It is experimental with the reason, and its severity is error. A finding on content that follows Part 10 5.0.0
    is therefore an observation, never a failure (the conservative interim class).
  - New edition IOP5-P10, with the revision taken from `part10-events.bs`.
  - New subclause `#tools-part10-timed-metadata-conformance`, and the vector description is updated.
  - No repository validator checks Part 10. The Conformance Software and dashcheck reject `meta` through their
    schema check, which is a schema finding and not the statement.
- **Development material.** In the media vector table:
  - `meta-urim` (the published signalling, `meta`) is the negative vector of P12-10-MPD-01;
  - `meta-urim-application` is its positive vector.

  I regenerated the repository index from the unchanged MPDs; the hashes are unchanged and no media were rebuilt. The
  vector test no longer exempts the metadata vectors, and the tools README is updated. No repository example MPD or
  expectation file uses a timed metadata Adaptation Set, so `tests/mpd-expectations.yaml` is unchanged.
- **Part 13 sources** (`feature-inventory-review.py`, new Campaign 12 block, regenerated):
  - `content-type` and `timed-metadata` are resolved by Q3.
  - Six features now name the "ISO verification pending" note instead of an Issue (the coordinator handoff):
    - `producer-reference-time` and `edit-lists` (V-20);
    - `live-to-vod` (V-22);
    - `template-variables` and `explicit-addressing` (V-08);
    - `mpd-anchors` (V-14).

  These texts describe the integration head, which has the notes.

## 5. WP3: validator runs

The full evidence is in `_assets/iopv5/campaign12/part12-validation/` (outside the repository: `COMPARISON.md`,
`runs/`, `tools/`, `SHA256SUMS`). It covers:

- the repository snapshot `ca01af5`: 245 MPDs;
- the 52 real-media vectors of generator revision 3. These contain the 40 campaign 10 vectors; 20 of them differ from
  `campaign10/vectors` (revision 1/2), and the revision 3 set was run.

**Tools.**

- Conformance Software 59d220b. I built it locally as `iopv5-c12-conformance:59d220b`, image
  `sha256:21329ba8af79…`, 2.77 GB. The image, containers and networks were removed afterwards.
- dashcheck 3904445 (`vcs.modified=false`).

**Counts.**

- Repository validators: 293 runs, 0 differences from expectations.
- Schema test: 238 valid and 7 invalid in each edition.
- 33,680 pairs, 1,268 of them disagreeing; every disagreement has a cause.
- The media results are identical to campaign 11, row by row.

The 54 additional disagreeing pairs come from two sources:

- **21 pairs: a new Conformance defect candidate, C12-CS-1** (unfiled). Schematron `schematron.sch:404` and `:434`
  test the `@profiles` subset with a substring match. A conforming mixed example, whose Adaptation Sets now carry
  `<structure id>,dash-if-mixed` (P3-R041), therefore fails P12-2-MPD-89, P12-3-MPD-20 and P12-3-MPD-22.
- **33 pairs: the three new per-rule examples.**

Gaps for the changed requirements:

| Requirement / statement | Repository | Conformance | dashcheck | Gap |
|---|---|---|---|---|
| P2-R212 / P12-2-MPD-86 | detects | detects (R7.1, same element only) | detects | none for the defect; inheritance not applied by Conformance |
| P2-R216 / P12-2-MPD-91 (permission) | exemption works | no finding at MPD level; no report on th-* (C11-CS-1) | images exempt | no Conformance media evidence (BL-08) |
| P3-R041 / P12-3-MPD-23 | detects | missing | missing | false Conformance failures on the mixed examples (C12-CS-1) |
| P4-R258 / P12-4-XV-43 (prft flags 0/24) | by design | no `prft` parsing | no `prft` parsing | BL-09; no vector tests flags other than 0 |
| P4-R276 / P12-4-MPD-86 | detects (dynamic MPDs) | assertion commented out (sch:364) | missing | neither tool (see the note after the table) |
| P4-R279 / P12-4-MPD-87 | detects (warning) | missing | missing | neither tool |
| P4-R280 / P12-4-XV-48 | no code | missing | missing | no vector |
| P4-R277, R278, R281, R282 (client) | none | none | none | client tests only |
| On-demand (Q1) | detects every negative | partial (#789 on every od-*) | partial | od-sidx-refid, -timescale, -sap missed by both (BL-06, BL-12, BL-20) |
| Timed metadata `@contentType` (Q3) | none | rejects `meta`, accepts `application` | same | the approved value removes the conflict (BL-25) |

On P4-R276: the inventory text of the requirement has no condition, but the sentence is an item of the list for
dynamic presentations. So the validator's dynamic-only scope matches the clause.

Backlog items that test a changed requirement: BL-08, BL-09, BL-24 and BL-25.

- **BL-24.** The `@codecs`/`@timescale` part is resolved at `ca01af5`; the `@maxSegmentDuration` part remains.
- **The other backlog items** do not test a changed requirement and were not used.

No validator was changed. Q1, Q2 and the live and profile changes merged later are not in the run snapshot. Their
requirements are unchanged in substance for the validators, except the new P3-R042/R043 and P4-R283 to P4-R285,
which no external tool checks.

## 6. Revisions

| Part | Revision | Change history row |
|---|---|---|
| Part 12 | 0.12 (2026-12-26) | one Campaign 12 row |
| Part 13 | 0.5 (2026-12-26) | one Campaign 12 row |

The other change-history rows that this stream needs (I did not edit those parts):

- **Part 11:** "Campaign 12 (Q3): `#specific-metadata-tracks` Issue replaced by a Note recording `@contentType`
  `application` (approved technical correction of Part 10; published 5.0.0 says `meta` until corrected); Q3 row
  removed from the open questions."

  Add this to the Part 11 0.3 row of the profiles stream, or as its own item.

The Part 12 editions table no longer states the part revisions by hand. This removes the stale "Part 4 0.7" (the
live stream handoff); the generated `editions.csv` takes the revisions from the `.bs` files.

## 7. Handoffs

1. **Coordinator: merge.**
   - After merging, run `part12_catalogue.py sync`, then `generate`, then `feature-inventory-review.py`, repeated
     until stable.
   - The integration simulation gave 0 problems and the class changes of sections 1 and 2.
   - Expect the merge to conflict in the generated files; regenerate them rather than resolving them.
   - New column `iso_verification` and new file `iso-pending.csv`.
2. **Profiles stream (Part 3):** move the V-01 note (`01-on-demand.inc.md:267`) directly under the first two list
   items, as an indented note, so that it matches P3-R030 and P3-R016. As placed, it holds P12-3-MPD-24 (P3-R042)
   experimental.
3. **Profiles stream (Part 2):** add the V-01 note of `01-core-cmaf.inc.md:1832` under the items P2-R111 and P2-R112,
   as indented notes. As placed, only P2-R114 matches. P2-R111 and P2-R112 restate ISO/IEC 23009-1 and would then be
   held experimental, which is the effect B1-2 intends.
4. **Live stream (Part 4):**
   - Move the V-20 note at `02-low-latency.inc.md:303` to the `prft` requirement it concerns. As placed, it holds
     P12-4-XV-23 (P4-R102, Segment duration) experimental.
   - The V-22 note matches only P4-R242. If it is meant for P4-R241 as well, put the note under that item too.
5. **Part 11 owner:** the change-history text in section 6.
6. **Conformance Software coordination (#794), not filed:** draft C12-CS-1 (substring `@profiles` subset test,
   `schematron.sch:404` and `:434`) is in `part12-validation/COMPARISON.md`. File it only through the agreed thread.

## 8. Gates

All 15 gates rc=0 (workflows, release_gate, restore, links, inventory_check, inventory_tests, part02_inventory,
build, build_template, mpd, poc, schema, mcp, part12_catalogue, part13_inventory), outdir `scratchpad/c12/gates-part12`,
run on `ae23a26` and again on the report commit.

## 9. Open items and needs the editor

- **Needs the editor:** none that changes normative meaning. The B1-2 class rule is a tool rule within the
  qualification. It keeps a requirement with an agreed DASH-IF source normative while its note is pending, as the
  Part 4 V-23 interim treatment states. If the editor wants every noted requirement held experimental whatever its
  source, change `INDEPENDENT_SOURCES` to empty.
- **Positional matching is a limit.** A note at the wrong place changes the wrong statement. `iso-pending.csv`
  makes every match reviewable.
- **V-numbers used:** none (no new verification task; range V-30 to V-34 unused).
