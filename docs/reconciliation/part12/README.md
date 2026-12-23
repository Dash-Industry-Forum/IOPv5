# Part 12 check catalogue (draft)

`check-catalogue.csv` lists the 304 candidate checks of Parts 2, 3 and 4. There is one row per
requirement sentence.

**Status: editors' working data, not agreed.**
- The requirement IDs come from the draft inventories: Part 2 in PR #125, Part 3 in PR #128 and
  Part 4 in PR #127. None of them is merged or agreed.
- `agreement_status` gives the status of the source rule: `agreed-published`, `agreed-cr` (CR r8; kept
  separate until its approval question W0 is settled), `proposed`, or `provisional/...`, which
  depends on an open decision.
- Statement IDs (`proposed_statement_id`) are proposals. The on-demand statements of
  `tools/conformance/statements.yaml` use the same IDs.

| Column | Content |
|---|---|
| `proposed_statement_id` | `P12-<part>-<class>-<nn>`; class MPD, SEG (segment), XV (cross-validation), UPD (MPD updates), CLI (client), MAN (manual) |
| `part`, `requirement_id` | IOP v5 part and requirement ID |
| `iopv5_clause`, `iopv5_anchor` | clause number and anchor of the sentence in the part's draft |
| `iopv5_source` | source of the rule (IOP v4.3 clause, CR r8 item, Timing Model row, draft) |
| `check_class` | mpd, segment, cross, client, manual |
| `agreement_status` | see above |
| `validator_code` | finding code of the IOP v5 repository validator, if implemented |
| `coverage` | DASH-IF Conformance Software coverage: covered, partial, missing, out-of-scope |
| `conf_module`, `conf_file_line`, `conf_statement`, `conf_spec_version_section` | matching Conformance Software test case at commit 59d220bc660767cedf9825036546d2643bc86e2e |
| `mapping_note` | gating, defects (issues 786, 787 and 788 of the Conformance Software), caveats |
| `proposed_part12_row` | row of the earlier candidate check list |

Coverage summary:

| Part | covered | partial | missing | out-of-scope |
|---|---|---|---|---|
| 2 | 3 | 36 | 40 | 27 |
| 3 | 3 | 12 | 8 | 6 |
| 4 | 25 | 20 | 44 | 80 |

The mapping was made by reading the Conformance Software source. Three defects were confirmed by
running it (issues 786, 787, 788). A "covered" judgement from source reading can still fail in
practice. For example, the IOP on-demand Segment checks (P3-R016, P3-R018) found no Segments for a
SegmentBase Representation in a single command-line run: the command-line tool analyses Segments only
after a queue worker has downloaded them, so a Segment check needs a second run.

Coverage by agreement status, and executed checks as opposed to candidate mappings, are tabulated in
the Part 12 text (PC-P12-03). A check counts as executed only when it ran on a test vector (validator
result other than SKIP, a repository validator finding produced by a negative example, or the proof of
concept); executed does not imply that the validator's result was correct.
