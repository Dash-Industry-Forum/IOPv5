# Part 12 review fixes (revision 0.9)

Review: `_assets/iopv5/campaign9/review/REVIEW-P12.md` (written against 758338b), verified on 38b1ca2 and fixed
on branch `integration/fix-p12`. One line per finding: verdict, then fix or reason. Hand-offs to other parts:
`handoff-fix12.md`.

| Finding | Verdict | Fix or reason |
|---|---|---|
| R12-01 | confirmed | Append-only `id-ledger.csv` written by `sync`; `check` fails on a deleted, repointed, kind-changed or reactivated ID; tests in `tests/test_conformance_poc.py` (Ledger) |
| R12-02 | confirmed | P12-3-SEG-02 to -05 stay retired (into P12-2-SEG-06); P3-R031 is tested by the new P12-3-SEG-10 to -13; the rule "a retired statement stays retired" is in `#statement-model` |
| R12-03 | confirmed | Coordinator decision Q6: 22 requirements changed in substance by an editor direction are editor-resolved, through the inventory annotations (P2-R012, R017, R106, R159; P3-R016, R017, R020, R021; P4-R017, R020, R035, R063, R066, R068, R079, R094, R101, R102, R175, R219, R240, R262); the other agreed statements above revision 1 record `revision_basis` (editorial or source), enforced by `check` |
| R12-04 | confirmed | Severity per check (`checks.csv`, `check_severity`; P2_S_R_NEGATIVE_NOT_LAST error); shall/should mixes split (P12-2-MPD-90, P12-4-MPD-84, -85, P12-4-SEG-09, P12-4-CLI-74, -75; `severity_keywords`) |
| R12-05 | confirmed | One rule: an approximate method gives warn, never fail (text, mapping table, `part12_outcomes.py`); column renamed `approximate_codes`; P4_LL_LEAP_SECOND_INFORMATION_MISSING added |
| R12-06 | confirmed | Part 5 and Part 9 validator codes linked to the experimental P12-5/P12-9 statements (outcome observation); `map_findings.py` maps findings, the validators are unchanged (Q9) |
| R12-07 | confirmed | PoC gates P12-3 statements on on-demand profile identifiers (not-applicable otherwise); vector `cmaf-profile-reference-id-differs` |
| R12-08 | confirmed | PoC: not-run for unavailable Segments, inconclusive for unreadable index, a result for every statement on every path; vectors `segment-missing`, `sidx-truncated` |
| R12-09 | confirmed | Catalogue revision defined (Part 12 revision plus SHA-256 of the catalogue); PoC and `map_findings.py` reports carry input SHA-256, editions, summary per class, editor-resolved failures; example regenerated |
| R12-10 | confirmed | Verdict `incomplete` when an applicable normative statement is not-run or inconclusive or none was decided; the report lists them (`not_covered_by_verdict`) |
| R12-11 | confirmed | Mapping full, part or related per check; part gives inconclusive without a finding, related gives inconclusive; mapping table rewritten |
| R12-12 | confirmed | Import expands `, -nn` and `..` forms (`campaign8-p12-ids.csv`); campaign 8 snapshot itself unchanged |
| R12-13 | confirmed | Positive links for repo (accepted counterpart, full mapping), poc (actual run) and campaign vectors; no negative link to permission or info statements; retired links forwarded |
| R12-14 | confirmed | Every code of every validator linked or explicitly unlinked with a reason (`code-links.csv`); `check` fails on an unlinked code |
| R12-15 | confirmed | P4 PRFT codes linked to P12-2-MPD-64/66/67/68; WALL_CLOCK_TIME_FORMAT unlinked from P12-4-MPD-77; approximate-code bases corrected (P4_LL_PRFT_MAPPING_DIFFERS: P4-R094) |
| R12-16 | confirmed | The 27 informative Part 4 sentences are experimental (`class_override`); removing the markup handed to Part 4 |
| R12-17 | confirmed | Q5: D-T-05 open everywhere; P12-4-XV-42 experimental; nothing claims it resolved |
| R12-18 | confirmed | IOP v5 rows of `editions.csv` generated from the `.bs` revisions and checked; text table updated; `editions` column per statement in the crosswalk |
| R12-19 | confirmed | Campaign evidence counts only for a statement whose revision is unchanged since the campaign's commit; otherwise "not assessed at the current revision" |
| R12-20 | confirmed | Vectors written with LF; one hash basis (LF) for all sets, served hash and line endings kept; c8 PoC vectors point to the poc vector (`same_content_as`) |
| R12-21 | confirmed | `campaigns.csv` records the SHA-256 of each snapshot, verified by `check`; `--commit` mandatory for `import-campaign` |
| R12-22 | confirmed | `feature_ids` and owning-part anchors for the 24 statements of Parts 5, 7, 8 and 9; Part 13 regenerated |
| R12-23 | confirmed | "should" removed from the third authoring bullet; how a client statement is decided is stated |
| R12-24 | confirmed | README counts removed (counts are in Annex A only) |
| R12-25 | confirmed | No truncation in `crosswalk.csv`; legend lists severity info and mapping "informative only" |
| R-4 (campaign 9) | confirmed | Each campaign imports to its own folder with its own vector prefix and given `--commit`; campaign 9 imported to `campaign9/`; campaign 8 re-import byte-identical |

## Review questions (section 4)

| Question | Status |
|---|---|
| 1 CMAF edition | open: needs the licensed text |
| 2 ISO/IEC 23009-1 6th edition year and schema tags | open: needs an online check of the published edition |
| 3 Period@profiles in the schemas | open: needs the pinned XSDs (not checked here) |
| 4 Agreed without checking the ISO text | open: WG policy |
| 5 D-T-05 | answered by the coordinator (Q5): open |
| 6 Revision 2 editorial or substantive | answered by the coordinator (Q6); applied per row (R12-03) |
| 7 IOP v4.3 3.10.3.4.2 sidx fields | open: needs the v4.3 text; the PoC checks four field values |
| 8 Campaign 8 evidence inconsistent | open: campaign owner |
| 9 Class-aware validators | answered by the coordinator (Q9): Part 12 maps |
</content>
</invoke>
