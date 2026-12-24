# Part 12 conformance proof of concept

This folder is an isolated proof of concept for IOP v5 Part 12. It does not change or replace the
DASH-IF Conformance Software. It shows three things:

1. **Stable statement IDs.** `statements.yaml` gives each check an ID (`P12-<part>-<class>-<nn>`). Each
   ID is linked to IOPv5 requirement IDs, the source clause, the open decision and the agreement status.
2. **Agreement status in every result.** A check that is not agreed (proposed, provisional, a v4.3 rule
   not yet carried over, or a plausibility check) is reported as `draft-fail`, never as a conformance
   error. `agreed-cr` (CR r8) is kept separate from `agreed-published` until W0 is settled.
3. **Segment and cross checks for the on-demand profile.** These are checks that MPD-only validators
   cannot do: a single `sidx`, the `sidx` field values (IOP v4.3), whether the subsegments tile the
   Segment, whether `SegmentBase@indexRange` contains the `sidx`, and `Initialization@range`.

Usage:

    python tools/conformance/make_test_vectors.py OUTDIR          # synthetic positive and negative vectors
    python tools/conformance/check_ondemand_segments.py OUTDIR/valid.mpd --json report.json
    python tests/test_conformance_poc.py

The checker reads the Segment named by BaseURL from the local file system, relative to the MPD; it
makes no network access. It uses only the Python standard library and PyYAML. The synthetic vectors are
structurally valid but not playable. Real packager output (for example MP4Box `-profile onDemand`)
can be checked the same way.
