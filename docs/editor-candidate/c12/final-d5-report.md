# Campaign 12 final, stream d5: availability time offsets are additive (ED-12 supplement D5)

Branch `campaign12/final-d5`, starting at `04fab03`. All commits are local only. Nothing was
pushed, filed or commented.

## Editor direction

ED-12 supplement D5 (2026-12-26): "Availability time offsets can be additive, not
overwritten." This supersedes option iii of direction D as recorded in resolution-log row #41.
The history is kept: row #41 is marked superseded and is not deleted, a new ED-12 D5 row is
added, and EDITOR-DIRECTIONS.md has a revision note under direction D.

## Changes

| Commit | Content |
|---|---|
| `b4143d1` | Shared module `tools/validation/availability_offset.py` (delivery paths, effective offset, effective completeness, candidate readings, adjusted availability start, availability window, earliest request time). Parts 2 and 4 validators rewritten to use it. Part 2 #availability-time-offset rewritten: the additive statement, the delivery path, the effective availability time offset and completeness, `INF` and 0, new P2-R217, notes V-55..V-59. P2-R171 retired. Part 4 P4-R262 rebound (one element per delivery path only for `@availabilityTimeComplete`). Part 4 notes on the additive low-latency bound, the availability window and the live-to-VoD transition. Part 12 text and catalogue. Vectors, expectations and unit tests. OPEN-QUESTIONS V-40 superseded and V-55..V-59 added. Feature-inventory consequences regenerated. CI step runs the unit tests. Part 4 `timestamp()` fraction parser bug fixed. |
| `db0534c` | Independent-review findings. Masking removed: a settled failure on any path is an error. V-56 candidates are now all 8 combinations. New vector `ato-c3-path-inf-complete-false`. Part 2 ISO reading marked pending. Equal BaseURL values on one path are added. `//` is treated as absolute. Completeness wording fixed. Part 4 client note. Live-to-VoD note reworded. Part 12 now states the scope of the candidate readings. |
| (this report) | `docs/editor-candidate/c12/final-d5-report.md` |

Specification revisions: Part 2 0.7, Part 4 0.9, Part 12 0.13. Each has a change-history row.
Part 13 tables are regenerated, but Part 13 has no revision bump.

## Working reading (implemented; ISO verification pending)

- The effective offset of a delivery path is the sum of two contributions:
  - the segment-information contribution, taken from the lowest level that gives it (inherited, counted once);
  - the values on the BaseURL elements of the path, from the lowest level up to and including the first absolute URL.
- `INF` absorbs any finite value. An explicit 0 on segment information replaces the inherited value. 0 on a BaseURL adds nothing.
- Effective completeness comes from the lowest-level element that gives it, among the elements processed in determining the URL. Segment information comes before the BaseURL of the same level. The default is `true`.
- A finding is "settled", and reported under its normative code, only if it holds under all 8 V-56 candidate combinations. Otherwise it is reported as a `*_AVAILABILITY_TIME_OFFSET_READING` warning.
- V-55 holds in every candidate. V-57 and V-58 follow the working reading only.

## Identifiers

- Added: P2-R217 (client: use the effective offset of the delivery path used). Part 12 statement P12-2-CLI-29 is new, held experimental through ISO pending V-55..V-59.
- Retired: P2-R171 (at most one `@availabilityTimeOffset` per path). Part 12 statement P12-2-MPD-59 is retired, and its class field changed from experimental to editor-resolved.
- Changed: P4-R262 (rebound). P12-4-MPD-81 moves to revision 3 with no class change.
- Annotations were appended for P2-R171, P2-R217, P4-R260 and P4-R262.
- `P2_AVAILABILITY_TIME_OFFSET_MULTIPLE` no longer fails content. It is now an INFO observation with no requirement (code-links `none`, informative).
- New codes `P2_AVAILABILITY_TIME_OFFSET_READING` and `P4_AVAILABILITY_TIME_OFFSET_READING` are linked to P12-2-CLI-29. This mapping is deliberate: the reading of the client calculation (P2-R217) is the open point.
- OPEN-QUESTIONS.md: V-40 superseded. V-55..V-59 added, each with the question and the consequence of each answer.

## Vectors (per-rule examples; all schema-valid)

| Case | Vectors |
|---|---|
| 1 single offset | `ato-c1-single-offset` |
| 2 additive | `ato-c2-additive`, `ato-c2-ll-additive` (P4); unit test for repeated BaseURL values (1+1=2) |
| 3 alternative paths | `ato-c3-alternative-paths`, `ato-c3-path-inf-complete-false` |
| 4 inheritance, no double counting | `ato-c4-inheritance-repeated` |
| 5 zero and `INF` | `ato-c5-zero-override` (READING warning), `ato-c5-inf` (error: forbidden ATC) |
| 6 zero BaseURL, window, LL bound | `ato-c6-zero-baseurl-additive`, `ato-c6-window-same-additive`, `ato-c6-ll-additive-exceeds` (P4 error: 1.5+0.75=2.25 s, not below 2 s) |
| 7 live edge | `ato-c7-live-edge-additive` (passes when summed, fails when overwritten), `ato-c7-live-edge-reading` (P4 READING warning) |

The existing `availability-time-offset-multiple-levels` vector is now expected to give no
finding. There are 24 unit tests in `tests/test_availability_offset.py`. The MPD tests pass
331/331.

## External validators (outputs in `_assets/iopv5/campaign12/part12-validation/d5-ato/`)

**dashcheck**

- Local binary `3904445`, run offline in a container on 15 vectors. `ato-c3-path-inf-complete-false` was added later and not run.
- It overwrites: the BaseURL value of the lowest non-zero level wins. It reads only the first BaseURL of each level and adds the merged SegmentTemplate value. It treats an explicit 0 as absent and ignores SegmentBase and SegmentList.
- It uses the offset only to detect chunked delivery (`ato-c5-inf` gets MPD-LL-CHUNKED). It reports no bound, live-edge or completeness findings on these vectors.
- Upstream PR #28 (merged 2026-12-25, not run locally) sums the BaseURL levels. Its completeness rule differs from V-58: `false` on any BaseURL level wins, and the template takes precedence.

**DASH-IF Conformance Software**

- Version `59d220b`, image built for the run and then removed. Modules: IOP MPD and Low Latency MPD.
- No MPD check reads `@availabilityTimeOffset` at all (ignore).
- The only check that reads it is in the low-latency segment module (`ChunkedAdaptation.php`). It tests presence only, on Representation, AdaptationSet, Period and MPD, not on SegmentTemplate or BaseURL.

Candidate defect drafts (not filed):

1. dashcheck `3904445` overwrites BaseURL levels (fixed by #28).
2. dashcheck treats an explicit 0 as absent.
3. dashcheck reads only the first BaseURL.
4. Conformance Software reads ATO from the wrong elements and only checks presence.

## Gates

All 15 CI-equivalent gates have rc=0 on `db0534c`. Outdir: scratchpad `c12/final-d5-gates`.

## Handoffs to the coordinator

- Editor decision register and checkpoint: record D5 as implemented on this branch.
- Part 13 has no revision bump.
- `code-links.csv` and the Part 12 0.13 bump can conflict with stream d12. Merge by appending rows and renumbering the change-history row.
- The Part 4 `timestamp()` fix changes behaviour for fractional seconds with a time-zone suffix. No existing vector changed result.

## Open items

- ISO verification V-55..V-59 (ISO/IEC 23009-1, 5th and 6th editions; clause 5.3.9.5.3, number unchecked) is blocked: there is no standards-library access. The exact ISO combination rule is not verified.
- V-57 (`INF` absorbing) and V-58 (applicable completeness) are not part of the candidate evaluation.
- dashcheck has not been run on `ato-c3-path-inf-complete-false`.

## Review fixes (coordinator review of the merged D5 work)

The fixes are in one commit on `campaign12/final-d5`, on top of `1bcab32`. `campaign12/final-decisions` was not merged into this branch.

1. **Candidate readings now cover V-57 and V-58.**
   - `availability_offset.py` evaluates every combination of six answers, 96 candidate readings in all:
     - V-56 (a), (b), (c);
     - V-57 (a): `INF` absorbs, or the finite values apply (`INF_FINITE`);
     - V-57 (b): an explicit 0 replaces, or is treated as absent (`ZERO_ABSENT`, as dashcheck);
     - V-58: lowest element that gives it; the element that gives the offset (`ATC_OFFSET_ELEMENT`); or segment information first, else `false` on any BaseURL of the path wins (`ATC_ANY_FALSE`, as dashcheck PR #28).
   - `DeliveryPath` now holds completeness per reading (`completes`, `candidate_values()`).
   - A finding that does not hold under every candidate is the `*_AVAILABILITY_TIME_OFFSET_READING` warning. This applies to P2-R173, P2-R169, P4-R260, the P4 live edge and P4 window checks, and now also P4-R261 (`P4_LL_CHUNKED_ATC_NOT_FALSE`).
   - The Part 12 01-conformance paragraph and the OPEN-QUESTIONS V-57/V-58 rows are updated to match.
2. **ISO-pending notes on the dependent requirements (B1-2).**
   - New notes, each in its own paragraph:
     - P2-R169 and P2-R173: V-55, V-56, V-57, V-58;
     - P4-R175 and P4-R260: V-55, V-56, V-57;
     - P4-R261: V-58.
   - After sync, these statements changed class from editor-resolved to experimental, and their `iso_verification` column now reads pending V-55..V-58 or V-55..V-57:
     - P12-2-MPD-57 (P2-R169, rev 4);
     - P12-2-MPD-61 (P2-R173, rev 2);
     - P12-4-XV-27 (P4-R175, rev 3).
   - P12-4-MPD-79 (P4-R260) and P12-4-MPD-80 (P4-R261) keep the class editor-resolved. Their `iso_verification` column is now filled (pending). B1-2 keeps the class of a requirement whose source is an agreed DASH-IF document. Here that source is CR r8, Low-latency Modes, LL080 and LL085: the bound and the `false` rule apply as DASH-IF text whatever the ISO answer. Their findings that rest on V-56..V-58 are reading warnings in the validator. A settled finding rests only on V-55, which is the editor's direction D5.
3. **`differs()` compares per delivery path.**
   - Each path is keyed by its chosen BaseURL elements at and above the Adaptation Set level (`DeliveryPath.key`, `keyed_values()`). Representations are compared key by key.
   - Unit test `PerPathComparison.test_swapped_values_differ` covers swapped values. Such a swap cannot arise from an MPD under the working reading, because per-Representation contributions are common to all upper paths.
   - New vector `ato-c3-per-path-differs` (case 3). Both Representations have the set {1 s, 2 s}, but on the b.example.com path v2 can also get 1 s through an absolute Representation BaseURL. Results: P2 error `P2_AVAILABILITY_WINDOW_DIFFERS` plus warning `P2_AVAILABILITY_REPRESENTATION_LEVEL`; P4 error `P4_AVAILABILITY_WINDOW_DIFFERS`. The old set comparison gave no finding.
   - The same keying is applied to `time_shift_buffers()` (P4-R020). It compared the number of paths and gave a spurious `P4_TIME_SHIFT_BUFFER_DIFFERS` on this vector. No existing vector changed.
   - The P2 message now lists the values per Representation and per path.
4. **SegmentList is named.** Part 2 now says the attribute can be given on the segment information (SegmentBase, SegmentList, SegmentTemplate) and on BaseURL, and names SegmentList in the inheritance bullet. P2-R170 still names SegmentTemplate, SegmentBase and BaseURL; it was left unchanged, because changing it would need a rebind.
5. **The `P2_AVAILABILITY_TIME_OFFSET_MULTIPLE` INFO message** counts only non-zero values ("several non-zero values ... on N of M delivery path(s)") and lists every such path.
6. **Part 4 wording.** In 00-live-services (live edge, live timing model, Representation information), "the effective `@availabilityTimeOffset`" now reads "the effective `@availabilityTimeOffset` of the delivery path used".
7. **dashcheck (3904445, same setup) on the two vectors.** Outputs are in `d5-ato/dashcheck/` and `vectors.sha256` is updated.
   - `ato-c3-path-inf-complete-false`: no finding on availability time offset or completeness, only LL profile and environment findings. It ignores the INF alternative path (first BaseURL only).
   - `ato-c3-per-path-differs`: no availability-consistency check. Only the first BaseURL (a.example.com) is used, so the second path is ignored.

Changed vector expectation: `ato-c3-path-inf-complete-false` now gives the warnings `P2_AVAILABILITY_TIME_OFFSET_READING` and `P2_AVAILABILITY_REPRESENTATION_LEVEL`, and no longer the error `P2_FORBIDDEN_AVAILABILITY_TIME_COMPLETE`. Under V-57 (b) the regular path has 1.5 s; under V-58 (offset element) both paths are complete. The settled INF case remains in `ato-c5-inf` (error).

Change-history rows Part 2 0.7, Part 4 0.9 and Part 12 0.13 are extended; there is no new revision. Unit tests: 31 OK. MPD tests: 333/333. Requirement inventory, Part 12 check and feature-inventory check: 0 problems. All 15 gates: rc=0 on the head of this commit.
