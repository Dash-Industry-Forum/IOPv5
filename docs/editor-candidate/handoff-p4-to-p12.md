# Handoff: Part 4 to Part 12 and Part 1 (editor's candidate 0.5, 2026-12-24)

Part 12 sources are not edited by the Part 4 work. The following changes of the Part 4
inventory (`docs/reconciliation/part04/requirements.yaml`) affect Part 12
(`docs/reconciliation/part12/check-catalogue.csv`, `specs/part12-*/01-conformance.inc.md`).

## Retired identifiers

| ID | Reason | Part 12 action |
|---|---|---|
| P4-R004 | duplicate of Part 2 `#first-last-period-timing` | map the check to the Part 2 identifier |
| P4-R005 | duplicate of Part 2 `#first-last-period-timing` | as above |
| P4-R034 | duplicate of Part 2 `#mpd-updates` | as above |
| P4-R064 | UTCTiming is mandatory, so the rule for MPDs without it cannot apply | remove |

## Changed obligation or wording

| ID | Change | Part 12 action |
|---|---|---|
| P4-R063 | UTCTiming "should" to "shall" with the Part 2 scheme list | normative check, ERROR |
| P4-R066 | no system-clock default; report to the application | client check text |
| P4-R098 | `@presentationTime` = PTO is a "should"; consistency rule P4-R255 | WARNING; add a media check for P4-R255 |
| P4-R101 | `$Number$` **or** `$Time$` with SegmentTimeline | update `P12-2-MPD-22`, which follows the r8 "and" wording |
| P4-R094 | ProducerReferenceTime on the Adaptation Set or on every Representation | accept Representation level (dashcheck rejects it today) |
| P4-R020 | same effective availability values for all Representations; Adaptation Set level "should" | ERROR for differing values, WARNING for Representation level |

## New checks in `validate_part4_live_mpd.py`

Normative (agreed or editor-resolved sentence, keyword severity): P4_AVAILABILITY_WINDOW_DIFFERS,
P4_AVAILABILITY_ON_REPRESENTATION, P4_SUGGESTED_PRESENTATION_DELAY_TOO_LARGE,
P4_ADAPTATION_SET_ID_MISSING, P4_LL_SERVICE_DESCRIPTION_ON_PERIOD,
P4_LL_SERVICE_DESCRIPTION_ID_MISSING, P4_LL_LATENCY_REFERENCE_UNKNOWN,
P4_LL_PRFT_NOT_ON_EVERY_REPRESENTATION, P4_LL_PRFT_MAPPING_DIFFERS, P4_LL_PRFT_MAPPING_CONFLICT,
P4_LL_PRFT_ID_NOT_UNIQUE, P4_LL_PRFT_WALL_CLOCK_TIME_FORMAT, P4_LL_CHUNKED_ATO_INVALID,
P4_LL_CHUNKED_ATC_NOT_FALSE, P4_LL_AVAILABILITY_NOT_ON_ADAPTATION_SET. Each has a per-rule
example except P4_LL_SERVICE_DESCRIPTION_ID_MISSING: an MPD without `ServiceDescription@id` is
schema-invalid under the 6th edition schema, so no schema-valid vector exists.

Experimental parts: the mapping comparisons (MAPPING_DIFFERS, MAPPING_CONFLICT) use a tolerance
of 2 ms, the working value of decision D-T-03, which is not a Part 4 requirement; and the
effective `@availabilityTimeOffset` uses the Timing Model reading (sum over BaseURL levels) until
Part 2 states the rule (handoff-p4-to-p2.md H-1).

## Validator comparison inputs

- ServiceDescription placement (P4-R249): the Conformance Software reads only Period level
  (defect #781), dashcheck only MPD level. Both readings are now conforming; both tools need to
  read both levels.
- Representation-level ProducerReferenceTime: conforming (P4-R094); dashcheck rejects it.

## Part 1

The low-latency profile identifier `http://www.dashif.org/guidelines/low-latency-live-v5` comes
from r8 9.X.4.1. Its registration status in the DASH-IF identifier registry and its host name
(`www.dashif.org`, unlike other DASH-IF identifiers) could not be confirmed from the available
sources. It is kept unchanged; Part 1 (identifier list) needs to confirm and register it.
