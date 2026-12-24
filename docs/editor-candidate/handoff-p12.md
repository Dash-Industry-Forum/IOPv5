# Handoff: Part 12 to the other parts (editor's candidate 0.8, 2026-12-24)

Branch `integration/work-p12`. Part 12 now derives its statements from the requirement
inventories; any change to `docs/reconciliation/partNN/requirements.yaml` is picked up with

    python tools/conformance/part12_catalogue.py sync      # new/changed/retired statements
    python tools/conformance/part12_catalogue.py generate  # crosswalk, vectors, Annex A
    python tools/conformance/part12_catalogue.py check     # gate (also run by the tests)

New requirement IDs get the next free statement ID; a changed requirement text bumps the
statement revision; a retired requirement retires its statement (add `replaced_by` in the
catalogue when the content moved).

## Part 13

- The catalogue changed (177 new statements, 24 retired, new columns). `feature-inventory-review.py --check`
  reports `feature-inventory-review.csv` and `specs/part13-feature-inventory/02-inventory-tables.inc.md`
  out of date: regenerate them on the Part 13 branch. The columns it reads are unchanged
  (`proposed_statement_id`, `requirement_id`, `coverage`, `agreement_status`, `validator_code`);
  `agreement_status` now holds the class (agreed / editor-resolved / experimental). Retired rows have
  `statement_state` = retired and should be skipped.
- `docs/reconciliation/part12/feature-coverage.csv` gives the per-feature statements directly.
- Without a statement: `ll-multicast`, `fast-switching` (Part 4 has no requirements yet).

## Part 2 and Part 4

- PRFT mapping tolerance: the Part 2 validator uses 1 ms, Part 4 2 ms (D-T-03 working value) and
  P2-R180 says one sample. Part 12 keeps the mapping checks experimental until one value is agreed.
- P2-R171 now limits `@availabilityTimeOffset` to at most one level; `P4_LL_CHUNKED_ATO_INVALID`
  still sums over BaseURL levels (handoff-p4-to-p2 H-1). With P2-R171 the sum and a single value
  agree on conforming content; once Part 4 cites P2-R171 the code can leave `EXPERIMENTAL_CODES`.

## Part 1

- Part 1's reference to "Part 12 clause 4" (Conformance Interpretations) is correct again.
- The low-latency identifier `http://www.dashif.org/guidelines/low-latency-live-v5` still needs
  confirmation and registration (from handoff-p4-to-p12).

## Parts 5, 7, 8, 9

- They have no requirement inventories. Part 12 has feature-level experimental statements
  (P12-5-*, P12-7-*, P12-8-*, P12-9-*). When a part adds `requirements.yaml`, run `sync`; the
  statements are then bound to requirements and classed.

## Tool owners (needs owner approval before filing)

- Still to assess: 112 active statements are "not assessed" (added after campaign 8) and 35 are at
  revision 2 or higher with campaign 8 data from revision 1. A campaign 9 run of both tools
  against the vectors in `vectors.csv` would close this.
- Known Conformance Software deviation not yet filed: `MixedOnDemand.php` and the schematron
  Period rule test `Period@profiles` instead of Adaptation Set/Representation `@profiles`
  (P3-R028; handoff-p3-to-p12 section 5). The `OnDemand.php` (`SegmentTemplate@indexRange`) and
  `Live.php` (misspelled identifiers) deviations are #787 and #786. Filed issues and their state:
  `docs/reconciliation/part12/upstream-issues.csv`.
- dashcheck rejects Representation-level ProducerReferenceTime (conforming per P4-R094) and reads
  ServiceDescription only at MPD level; the Conformance Software only at Period level (#781).
- `tests/executable-examples.yaml` was not changed.
