# Editor's candidate for Parts 2, 3, 4 and 12: editor directions and working rules

Branch `integration/editor-candidate-p2-p3-p4-p12`. It integrates the draft pull requests #125 (Part 2), #127 (Part 4), #128 (Part 3) and #129 (Part 12) on top of `tstockhammer-rag-workflow` 87e50e9.

The IOPv5 editor gave these directions on 2026-12-24. They replace the earlier "proposal, needs WG agreement" handling of the same topics. They are implemented in the Bikeshed sources and are not kept as alternative proposals.

Not changed by this branch:
- the published parts;
- the publication candidate tag `publication-candidate-3cbcab9`;
- the published DASH-IF Timing Model and its addresses;
- any deployment.

## 1. Status vocabulary (used in the text, the inventories and Part 12)

Every requirement sentence and every conformance check carries one of these statuses.

| Status | Meaning |
|---|---|
| `agreed` | Taken unchanged in substance from an agreed or published source: ISO/IEC 23009-1, CMAF, DASH-IF IOP v4.3, the DASH-IF Timing Model, the pre-published DASH-IF "Conversion of Live Services to VoD", or CR Low-latency Modes r8 (source status documented, see 2.G). The source is recorded |
| `editor-resolved` | New or changed text that implements an editor direction below. The direction ID (A–H) and the earlier register ID (e.g. D-P2-03) are recorded |
| `open` | A technical question that the applicable specifications, existing DASH-IF documents and implementation evidence cannot settle. It is stated in plain technical language. Keep these few |

Conformance checks (Part 12) are additionally either **normative** (they test an `agreed` or `editor-resolved` requirement) or **experimental** (exploratory, or testing an `open` item). Experimental checks never produce a conformance failure.

## 2. Directions

### A. Common principles and CMAF mapping (Part 2; Part 13)
- **CMAF assumed, not universally mandatory.** CMAF is the assumed media format. Each exception is listed explicitly where it applies.
- **Container compliance.** CMAF container compliance is generally sufficient. Media-specific constraints and explicitly identified media profile requirements still apply.
- **Part 13 review.** Review the feature inventory comprehensively and reconcile supported features, constraints, exceptions and coverage across the twelve parts.
- **Timing Model into Part 2.** Part 2 becomes the authoritative common technical reference. Genuinely live-specific provisions go to Part 4, with cross-references.
- **Timing Model migration.** Show complete migration coverage (every Timing Model statement has a home, or a recorded reason why not). Prepare, but do not carry out, the deprecation of the separate Timing Model. Its publication and addresses stay as they are.

### B. Segment addressing (Parts 2, 3, 4)
Implement the earlier recommendations (discussion package cluster D, D-P2-03/07, P3, P4). Cover the following consistently, with Part 2 as the home and Parts 3 and 4 stating only differences:
- explicit, simple and indexed addressing;
- SegmentList and SegmentTimeline;
- template variables;
- segment durations;
- inheritance.

### C. Timing, gaps and Period boundaries
- **Gaps.** Explicitly signalled gaps are permitted. A stricter gap-free interoperability profile is defined. Existing profile identifiers are evaluated before a new one is proposed.
- **Missing media.** Missing media and timeline advancement are handled by client behaviour.
- **Period connectivity and continuity.** Use the existing MPD signalling mechanisms.
- **Decoding dependencies.** No decoding-dependency restrictions beyond the established signalling and decoding model. Verify the precise requirements in the existing documents.
- **Random access and Period splitting.** Derive these constraints from the agreed documents; no blanket restriction.
- **Conversion of Live Services to VoD.** Incorporate the pre-published DASH-IF feature from its authoritative source: Dash-Industry-Forum/DASH-IF-IOP `specs/live2vod/` at 5618939. A copy with SHA-256 is in the owner's assets, `public-sources/live2vod-5618939`. Reconcile it with Parts 2, 3 and 4.

### D. Low-latency availability
Harmonize `@availabilityTimeOffset`, `@availabilityTimeComplete`, inheritance, effective values, and chunked versus complete-segment availability, on the MPEG-DASH semantics. Part 2 holds the general semantics, and Part 4 only the low-latency use. No contradiction between Parts 2 and 4 remains.

*Revision recorded 2026-12-26 (ED-12 supplement D5, explicit editor direction):* availability time offsets are additive, not overwritten. This supersedes the implementation of this direction for issue #41 (option iii, "one `@availabilityTimeOffset` per path", P2-R171). The direction itself is unchanged; see `part02-resolution-log.md` and `c12/final-d5-report.md`.

### E. Clock synchronization and latency
One consistent timing model for:
- clock synchronization;
- ProducerReferenceTime and `prft`;
- timescales and presentationTimeOffset;
- edit lists;
- latency calculations.

Inconsistencies are resolved from normative sources and implementation evidence. Equivalent signalling arrangements are supported where justified (e.g. ProducerReferenceTime on the AdaptationSet, or on each Representation with the same mapping). The evidence is in Campaign 8 timing decisions D-T-01 … D-T-07.

### F. On-demand services (Part 3)
- **Earlier recommendations.** Implement the Part 3 recommendations, preserving existing interoperability where feasible.
- **Mixed-profile signalling.** Use schema-valid mechanisms. `Period@profiles` does not exist in any schema edition.
- **Reconciliation with Part 2.** Indexed addressing, static MPD constraints, presentation duration and live-to-on-demand conversion are reconciled with Part 2.

### G. Live and low-latency services (Part 4)
- **Restoration.** Restore and reconcile the existing material.
- **r8 as the starting point.** CR Low-latency Modes r8 is the technical starting point. Its source status is documented: approving body and IPR review not recorded. Its contradictions are resolved consistently.
- **r9.** r9 draft proposals are not promoted automatically to requirements.
- **Coverage to complete:**
  - MPD updates;
  - robustness and failure handling;
  - end of live;
  - service descriptions;
  - low-latency client behaviour.

### H. Conformance (Part 12)
- Part 12 is a validator-independent framework.
- It keeps stable requirement identifiers, shared test vectors, executable checks, specification editions, and traceability to the DASH-IF Conformance Software and to dashcheck.
- Agreed requirements, editor-resolved changes and experimental checks are kept apart.

## 3. Working rules for this branch
- **Requirement IDs.** Identifiers in `docs/reconciliation/partNN/requirements.yaml` stay stable: never reuse or renumber one. Retired sentences keep their ID with a retired state.
- **Gates.** Every commit keeps these green:
  - `publication/tools/build_all.py --die-on warning` (also with `--template`);
  - `check_links.py`;
  - `requirements_inventory.py all check`;
  - `tests/run_mpd_tests.py`;
  - `tests/test_mpd_schema.py --edition all`;
  - `tests/test_conformance_poc.py`;
  - `tests/test_mcp_server.py`.
- **Validators and examples.** Validators (`tools/validation/`) and positive/negative examples follow the text. Each new rule gets a positive and a negative example. Examples are schema-valid unless they break the schema on purpose; schema validity is not IOP conformance.
- **ISO/IEC text.** No licensed ISO/IEC text is copied. Clause numbers of ISO/IEC 23009-1 that could not be checked are marked as unchecked.
- **Generated files.** `rag/reports/` is generated and never edited by hand.
- **No overreach.** Nothing is deployed or released, and no published version is changed.
