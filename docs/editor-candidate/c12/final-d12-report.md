# Campaign 12 final decisions: stream d12 report (D1 and D2)

Branch `campaign12/final-d12`, based on `04fab03` (merge of PR #131). Commits are local only: nothing
was pushed, filed or deployed. The editor's decisions D1 and D2 (supplement to editor decision ED-12,
2026-12-26) are implemented as given. ISO library access was not available. It was not attempted, and
no ISO claim is presented as verified.

## Commits

| SHA | Content |
|---|---|
| `be06801` | D1 and D2 in Part 3 (0.6), Part 11 (0.4) and Part 12 (0.13), the Part 3 validator, examples, expectations, the requirement inventory, the Part 12 catalogue, OPEN-QUESTIONS (V-50) and the Part 3 resolution log |
| (this commit) | This report |

## D1: audio presence requirements

- **Part 3 `#ondemand-presence-rules`.** A media-specific part "specifies otherwise" also by an explicit
  optional status or by a cardinality that permits absence. Part 8's provisions take precedence, and the
  text lists the three Part 8 exceptions:
  - `@lang` for an Adaptation Set referenced by a Preselection;
  - `@audioSamplingRate` "O";
  - AudioChannelConfiguration "0..N".

  Where either item is present, the Part 8 value and scheme rules apply. The editor's note and the
  interim treatment of revision 0.5 (review fixes F-2) are removed. A new note says that an IOP v5 check
  does not report the absence of these items, and that the Conformance Software and dashcheck still can.
- **Requirements.** P3-R042 is unchanged in wording and fingerprint, so its statement revision is
  unchanged. Its annotation now records D1.
- **Validator** `validate_part3_on_demand_mpd.py`. `presence_rule_gaps` no longer checks
  `@audioSamplingRate` or AudioChannelConfiguration. The code `P3_ONDEMAND_PRESENCE_RULES_PART8`
  (WARNING) is withdrawn, and its row is removed from `code-links.csv`.
- **Examples.** `per-rule/ondemand-presence-part8.mpd` is now positive (`{}`). Its comment is rewritten,
  and the comment of `valid-on-demand-thumbnails.mpd` is updated.
- **Part 12.**
  - P12-3-MPD-24 now maps only `P3_ONDEMAND_PRESENCE_RULES`. Its class (editor-resolved) and revision (3)
    are unchanged.
  - Its mapping note records the expected tool divergence: Schematron RD5.x (schematron.sch 420-426, from
    code reading) and dashcheck report these two items under the `http://dashif.org/guidelines/dash`
    prefix gate.
  - This is a candidate upstream issue. It has not been filed, and it has not been run against the
    external validators in this stream.

## D2: thumbnail profile signalling

- **Part 3 `#ondemand-thumbnails`.**
  - The addressing exception P3-R043 is unchanged (`may`).
  - The statements that the Thumbnail Tile Adaptation Set "does not claim" the on-demand profiles, and that
    it leaves the claim "only through its own `@profiles`", are removed.
  - A new paragraph separates the addressing exception from profile signalling. Using a SegmentTemplate
    does not require `isoff-live:2011` or any other identifier, Part 3 sets no requirement on the
    `@profiles` of a Thumbnail Tile Adaptation Set (on-demand and mixed content alike), and DASH-IF
    defines no thumbnail profile identifier.
  - A note "ISO verification pending (V-50)" follows P3-R043. It is attached to P3-R043, which is a
    permission, so the statement class is unchanged.
- **Part 3 `#mixed-on-demand`.** The introduction states that the profile signalling rules (P3-R028,
  P3-R041, P3-R036) do not apply to a Thumbnail Tile Adaptation Set. Before this change, the same section
  required a live-profile identifier on it.
- **Part 11 `#thumbnail-tile-signalling`.** The note now says that Part 11 sets no profile signalling
  requirement, that no identifier is required because a SegmentTemplate is used, that there is no DASH-IF
  thumbnail identifier, and that the question is V-50. No requirement changed.
- **Validator.**
  - `P3_ONDEMAND_THUMBNAIL_PROFILES` (ERROR) is removed.
  - In mixed content, Thumbnail Tile Adaptation Sets are skipped by `P3_MIXED_PROFILE_MISSING`,
    `P3_MIXED_PROFILE_MISMATCH`, `P3_MIXED_IDENTIFIER_MISSING` and `P3_MIXED_PROFILE_NOT_IN_MPD`, as well as
    by the same-structure rule (as before).
  - Their own `@profiles` no longer triggers `P3_ONDEMAND_PROFILE_NOT_IN_MPD`.
  - Before this change, `P3_MIXED_PROFILE_MISSING` was an editor-resolved hard error. It failed thumbnail
    content in mixed MPDs because a SegmentTemplate was used.
- **Vectors.**
  - `per-rule/ondemand-thumbnail-profiles.mpd` changed from negative to positive.
  - New positive `per-rule/mixed-thumbnail-profiles.mpd`: mixed content with a thumbnail Adaptation Set
    in a live-structure Period and in an on-demand Period, with no `@profiles`. It distinguishes the two
    readings: the 04fab03 validator gives two `P3_MIXED_PROFILE_MISSING` errors, and the new one accepts
    the file.
  - The new vector is registered for the Part 2, 3 and 11 validators and for the schema test.

## Requirement identifiers

| ID | Change |
|---|---|
| P3-R042 | Changed in annotation and rationale only (D1); text, fingerprint and tests (`P3_ONDEMAND_PRESENCE_RULES`) are as before, without `P3_ONDEMAND_PRESENCE_RULES_PART8` |
| P3-R043 | Kept; annotation records D2; now carries the note V-50 |
| P3-R045 | **Retired** (D2), with `retired_because`; identifier not reused |
| Added | none |

## Part 12

| Statement | Change |
|---|---|
| P12-3-MPD-24 | Validator code `P3_ONDEMAND_PRESENCE_RULES_PART8` removed; mapping note (D1, tool divergence); class editor-resolved, revision 3: **no class change** |
| P12-3-MPD-25 | `iso_verification` now "pending V-50"; mapping note (D2); class editor-resolved: **no class change** (permission) |
| P12-3-MPD-26 | **Retired** with P3-R045 (ledger: retired). The tool logged "class experimental -> editor-resolved" while retiring it; the statement is no longer active, and no active statement changed class |

`checks.csv` lost its two rows (`P3_ONDEMAND_PRESENCE_RULES_PART8` and `P3_ONDEMAND_THUMBNAIL_PROFILES`).
`iso-pending.csv` lost the V-09 row of P3-R045 and gained the V-50 row of P3-R043. The catalogue and
editions record Part 3 0.6 and Part 11 0.4. The Part 12 sync and generate cycle and the Part 13 review
script were run alternately until both were stable.

## ISO verification rows

| V | Added |
|---|---|
| V-50 | Profile inheritance, subset and conformance semantics of ISO/IEC 23009-1 for an Adaptation Set of image Segments with SegmentTemplate addressing. It covers the edition, questions (a)–(c) and the consequence of each answer (`OPEN-QUESTIONS.md` section 5) |
| V-51 to V-54 | Not used |

D1 needs no ISO verification: it rests on the published Part 8 and IOP v4.3 text.

## Gates

`gates.sh` on `be06801`, outdir `scratchpad/c12/final-d12-gates`: 15 of 15 rc=0:

- workflows, release_gate, restore, links;
- inventory_check, inventory_tests, part02_inventory;
- build (13 documents, strict) and build_template;
- mpd (309 of 309 as expected), poc, schema, mcp;
- part12_catalogue and part13_inventory.

This report adds only a Markdown file outside `specs/`.

## Handoffs

- **Coordinator, merge.**
  - Part 12 is bumped to 0.13 here, and d5 will probably bump it too. Resolve the `Revision:` line and
    keep both change-history rows (or merge them into one 0.13 row).
  - `check-catalogue.csv`, `crosswalk.csv`, `checks.csv`, `vectors.csv` and the Part 12 include are
    generated. After merging d5, rerun `part12_catalogue.py sync`, `generate` and `check` and the Part 13
    review script instead of merging those files by hand.
  - `OPEN-QUESTIONS.md`: V-50 is inserted after V-43, before V-35.
- **Closure documents** (decision register, RESUME-HERE, ISO task list): the coordinator records D1 as
  implemented, and D2 as implemented with V-50 pending.

## Open items

- V-50 is pending until the standards-library grant exists.
- External-validator divergence on `@audioSamplingRate` and AudioChannelConfiguration (Schematron RD5.x,
  dashcheck): this is a candidate upstream defect report, not filed. It was not re-run with the external
  validators in this stream.
- Historical reports (`profiles-report.md`, `review-fixes-report.md`, `MPEG-CLARIFICATION-PACKAGE.md`)
  still describe the earlier interim treatment. They were left unchanged as review history.
