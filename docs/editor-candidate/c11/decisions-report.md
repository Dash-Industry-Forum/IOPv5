# Campaign 11 stream "decisions": report

Branches `campaign11/decisions` (from the integration head c76865f) and
`campaign11/recommendations` (from `campaign11/decisions` d672e08). Both are local; nothing is
pushed, merged, deployed or filed.

## 1. Result

The 55 Campaign 10 decisions of [`../c10/EDITOR-DECISIONS.md`](../c10/EDITOR-DECISIONS.md) are
sorted in [`EDITOR-REVIEW-PACKAGE.md`](EDITOR-REVIEW-PACKAGE.md):

| Category | Count | Where |
|---|---|---|
| 1. Routine editorial and tool corrections, no normative change | 4 (T-28, R-07, R-01 corrections, R-02 files) | Package section 1 |
| 2. Evidence-supported recommendations, one en-bloc acceptance | 38 (items 2.1 to 2.38) | Package section 2; implemented on `campaign11/recommendations` |
| 3. Questions for the editor | 13 decisions in 10 questions (Q1 to Q10) | Package section 3 |

Four decisions are split and counted under their main category (R-01, R-02, T-11, T-17); the
mapping table (package section 4) lists all 55. Directions A to H, OPEN-QUESTIONS section 4, the
decision register and the decisions of 2026-12-25 (base address `https://dashif.org/IOPv5/`,
independent versioning of each part) are not reopened.

## 2. Commits

### `campaign11/decisions`

| Commit | Item | Change |
|---|---|---|
| d4b2b7a | 1.2 (R-07) | `publication/tools/release_dry_run.py` checks the home-page row of each unreleased draft (row present, no version string, no link); test class `DryRunHomePage` in `tests/test_release_gate.py` (4 cases) |
| f33e194 | 1.1 (T-28) | Part 4 `#live-to-vod-offering`: sentence on the `Period@start` values (no keyword; inventory unchanged at 254 sentences); change-history row 0.7.1 |
| d672e08 | package | `EDITOR-REVIEW-PACKAGE.md` |
| cc060f6 | package update | Q3 (ENH-P10-1 options A, B, C; recommendation A as a separate technical erratum), Q9 and 1.3 (five candidates, 105 rows, branch heads, E-P5-1, E-P7-d1.9/10, ENH-P5-11), item 2.7 (P3-R041, P12-3-MPD-23 as implemented); `recommendations-commits.md` |
| be8c1f6 | publication fold-in | P-06, P-07 to category 2 (2.37, 2.38: the published-wording defaults that the publication stream implemented); former Q6 removed and the questions renumbered; P-02, P-04, P-08 point to `campaign11/publication` d9d572b; section 2.4 lists the publication handoffs |
| (next commit) | report | This report |

Category 1 items in the published Parts 1, 5, 6, 7 and 10 (1.3, 1.4) are not edited here; they
are in the five errata candidates of the errata stream.

### `campaign11/recommendations`

One commit per recommendation; the list with the requirement and statement IDs is in
[`recommendations-commits.md`](recommendations-commits.md). New requirements: P2-R216, P3-R041,
P4-R276 to P4-R282. New Part 12 statements (ledger): P12-2-MPD-91, P12-3-MPD-23, P12-4-MPD-86,
P12-4-MPD-87, P12-4-CLI-76 to P12-4-CLI-79, P12-4-XV-48; P12-2-MPD-86 at revision 2. New validator
codes: `P3_MIXED_IDENTIFIER_MISSING` (error), `P4_FIRST_PERIOD_START_MISSING` (error),
`P4_LL_SERVICE_DESCRIPTION_AMBIGUOUS` (warning); `P2_TIMELINE_WITH_DURATION` raised to error. New
per-rule examples: Part 3 `mixed-identifier-missing.mpd`, Part 4 `first-period-start-missing.mpd`
and `ll-service-description-ambiguous.mpd`, each with MPD and schema expectations.

## 3. Gates

`gates.sh` (15 gates: workflows, release_gate, restore, links, inventory_check, inventory_tests,
part02_inventory, build, build_template, mpd, poc, schema, mcp, part12_catalogue, part13_inventory).

| Branch and head | Result |
|---|---|
| `campaign11/decisions` c76865f (before the stream) | 15 of 15 rc=0 |
| `campaign11/recommendations` 41c542b | 15 of 15 rc=0 |
| `campaign11/decisions` cc060f6 (package update) | 15 of 15 rc=0 |
| `campaign11/decisions` be8c1f6 and this report (documentation only) | in the hand-back |

Two earlier runs on `campaign11/recommendations` failed and were fixed at the cause, not by
changing a gate: the schema gate found the non-integer `ServiceDescription@id` "sd-second" in the
new OQ-08 example (fixed in 6aa3268), and the Part 12 check then found `vectors.csv` stale (regenerated
with the tool in 41c542b). MPD tests 293 of 293 as expected; schema tests 245 of 245 in both
editions; Part 12 check 0 problems; inventories 154 / 27 / 261 / 33 sentences, 0 problems.

## 4. Handoffs

- Coordinator: OPEN-QUESTIONS section 6 (E-P10-1, E-P5-9) is not edited on either branch, as
  agreed. `campaign11/recommendations` adds a "Campaign 11" line under each affected question in
  sections 1 to 3 and extends V-01 in section 5; expect a trivial merge next to the coordinator's
  section 6 edits.
- Coordinator: merge `campaign11/recommendations` only after the editor's en-bloc acceptance
  (package section 2.3); merging closes OQ-03, OQ-05, OQ-07 (apart from `application`), OQ-08
  items 1 and 2, OQ-09 to OQ-14, OQ-18 (policy) and OQ-21.
- Publication stream: items 2.29 (P-02), 2.30 (P-04), 2.31 (P-08), 2.37 (P-06) and 2.38 (P-07) are
  implemented on `campaign11/publication` (d9d572b, merged into integration as 5596cff); nothing is
  implemented for them here. P-03 is Q5, P-11 and architecture decisions 3 and 4 are Q6.
- Owners named in package section 2.4: Part 1 Annex Z.3 (WG agreement); `!Biblio` links of Parts
  4, 6, 7, 9 to `/IOPv5/part-N/` after the first release; `rag/` paths in Parts 4, 12, 13 (PR-08);
  DASH-IF confirmation of the Mermaid bundled-library licences and of 2.37/2.38; visual check of
  the Part 10 cover (no designation).
- Errata stream: Q3 now recommends option A of ENH-P10-1 as a technical erratum separate from the
  editorial Part 10 candidate; Q9 recommends ENH-P5-11 ("O") for the next version of Part 5, not
  as an erratum; the E-P1-5 wording of `enhancements-part01.md` is to be aligned with
  OPEN-QUESTIONS section 6.

## 5. Open items

- Category 3 questions Q1 to Q10 await the editor. OQ-06 (Q1) and OQ-08 item 3 (Q2) are not
  implemented.
- The commit subject of 7bac821 (OQ-11) describes the change wrongly ("single latency target
  across Periods"); history is not rewritten, and `recommendations-commits.md` gives the correct
  description (the client limit on the availability time offset per Segment).
- The OQ-08 level statement cites the ISO/IEC 23009-1 precedence with "clause to be verified"; it
  belongs to the licensed-text checks of Q4.
- The new editor-resolved recommendations stay `experimental` in Part 12 until a test or
  conformance evidence exists.
- No shared assets were created. Disk: 32 GiB free on C: during the run (the desktop disk-space
  warning file exists from earlier; no large data was created).
