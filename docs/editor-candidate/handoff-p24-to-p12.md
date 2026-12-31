# Handoff: Part 2/4 reconciliation to Part 12 (2026-12-24)

Branch `integration/work-p24` (Part 2 revision 0.4, Part 4 revision 0.6). This file supersedes
the affected rows of `handoff-p2-to-p12.md` and `handoff-p4-to-p12.md`; the rest of those files
stays valid. Rule-by-rule detail: `p2-p4-consistency.md`. Identifiers are never reused; a
retired identifier keeps its record with `status: retired` and the reason in
`docs/reconciliation/part0{2,4}/requirements.yaml`.

## Retired identifiers

| ID | Was | Now | Part 12 action |
|---|---|---|---|
| P4-R021 | clients may acquire Segments signalled as available | Part 2 `#segment-availability-general` (Timing Model 42) | cite Part 2 |
| P4-R022 | clients shall not acquire Segments not signalled as available | Part 2 `#segment-availability-general` (Timing Model 43) | cite Part 2 |
| P4-R023 | clients should retry; no assumption of availability | Part 2 `#segment-availability-general`, `#segment-loss-handling` (Timing Model 44) | cite Part 2 |
| P4-R084 | low-latency content should provide LeapSecondInformation | P4-R208 (shall, unless the presentation does not remain accessible across a possible leap second) | Part 12 row "Low-latency service description" cites P4-R084: replace by P4-R208 |
| P4-R098 | `@presentationTime` should be PTO | Part 2 P2-R181 | Part 12 row "Low-latency Adaptation Sets and producer reference time" cites P4-R094 to P4-R098: replace P4-R098 by P2-R181 |
| P4-R253 | ProducerReferenceTime `@id` unique | Part 2 P2-R178 | cite Part 2 |
| P4-R255 | mapping consistent with the Segments | Part 2 P2-R180 | the media check proposed in `handoff-p4-to-p12.md` for P4-R255 is a check of P2-R180 |
| P4-R256 | Adaptation Set and Representation mappings agree | Part 2 P2-R176 | cite Part 2 |
| P4-R257 | no timeline-shifting edit list with ProducerReferenceTime | Part 2 P2-R183 (open question D-T-05) | cite Part 2 |
| P4-R259 | `prft` media time non-negative, version 1 | Part 2 P2-R182 | cite Part 2 |

## Changed identifiers (same ID, new text)

| ID | New text in short | Part 12 action |
|---|---|---|
| P2-R169 | `@availabilityTimeOffset` and `@availabilityTimeComplete` shall have the same effective values for every Representation of an Adaptation Set (was: not on Representation level) | ERROR only for differing values |
| P4-R016 | `MPD@publishTime` shall be present (update rule referenced in Part 2 `#mpd-updates`) | unchanged check |
| P4-R020 | `MPD@timeShiftBufferDepth` same effective value for every Representation (the availability attributes moved to P2-R169, P2-R206) | Part 12 row "Availability time offset and completeness in low-latency services" cites P4-R020 and says the rules are "not settled": they are settled now (P2-R169, P2-R206, P2-R171..R174, P4-R260..R262); the row can become a normative check |
| P4-R068 | client synchronizes per Part 2 (shall, dynamic); should for static with `MPD@availabilityStartTime` | client check text |
| P4-R094 | at least one ProducerReferenceTime, placed per Part 2 P2-R175 | unchanged check |
| P4-R208 | LeapSecondInformation shall be present unless the presentation does not remain accessible across a possible leap second (Timing Model) | WARNING from an MPD (the exception depends on the intent of the service) |
| P4-R254 | `@wallClockTime` should be UTC (`Z`); the format rule is Part 2 P2-R179 | format check cites P2-R179 |
| P4-R258 | `@inband` true implies `prft` boxes with the corresponding flags; "same mapping" is Part 2 P2-R180 | media check |
| P4-R260, P4-R261 | wording links the Part 2 definitions | unchanged checks |

## New identifiers

| ID | Rule | Check |
|---|---|---|
| P2-R206 | availability attributes should be on the Adaptation Set level or above | `P2_AVAILABILITY_REPRESENTATION_LEVEL` (WARNING), `P4_AVAILABILITY_ON_REPRESENTATION` (WARNING) |
| P2-R207 | clients react to HTTP status codes as specified in RFC 9110 | client check |
| P2-R208 | clients follow redirections | client check |
| P4-R269 | clients process LeapSecondInformation | client check |

## Validator codes

| Code | Severity before / now | Basis now |
|---|---|---|
| `P2_AVAILABILITY_WINDOW_DIFFERS` | new / ERROR | P2-R169 |
| `P2_AVAILABILITY_REPRESENTATION_LEVEL` | ERROR / WARNING | P2-R206 (was P2-R169) |
| `P2_PRFT_MAPPING_DIFFERS` | WARNING, 1 ms / WARNING, 2 ms | P2-R175, P2-R176 |
| `P2_DYNAMIC_TIMESHIFT_DELAY_CONFLICT` | WARNING / ERROR | Part 4 P4-R182 (Part 2 states no rule) |
| `P4_AVAILABILITY_WINDOW_DIFFERS` | ERROR / ERROR | Part 2 P2-R169 (was P4-R020) |
| `P4_AVAILABILITY_ON_REPRESENTATION` | WARNING / WARNING | Part 2 P2-R206 (was P4-R020) |
| `P4_LL_PRFT_MAPPING_DIFFERS` | ERROR / WARNING | P4-R094 (placement per P2-R175) |
| `P4_LL_PRFT_MAPPING_CONFLICT` | ERROR / WARNING | Part 2 P2-R176 (was P4-R256) |
| `P4_LL_PRFT_ID_NOT_UNIQUE` | ERROR / ERROR | Part 2 P2-R178 (was P4-R253) |
| `P4_LL_PRFT_WALL_CLOCK_TIME_FORMAT` | ERROR / ERROR | Part 2 P2-R179 (was P4-R254) |
| `P4_LL_PRFT_PRESENTATION_TIME` | WARNING / WARNING | Part 2 P2-R181 (was P4-R098) |
| `P4_LL_LEAP_SECOND_INFORMATION_MISSING` | WARNING / WARNING | P4-R208 (was P4-R084); low-latency MPDs only, as before |
| `P4_UTC_TIMING_SCHEME_NOT_PERMITTED` | new / ERROR | P4-R063 (Part 2 list; `http-ntp` in low-latency services) |
| `P4_LL_UTC_TIMING_SCHEME` | new / ERROR | P4-R083 (`http-xsdate`, `http-iso`, `http-ntp`) |

Both validators now give the same verdict (accept, warn or reject) on every shared rule; the
cross-validator entries in `tests/mpd-expectations.yaml` record it. The ProducerReferenceTime
mapping tolerance (2 ms) is a working value of D-T-03 in both validators; Part 2 compares
within the duration of one sample, which an MPD-only check cannot evaluate, so differences are
warnings until the tolerance is agreed. Both validators treat a service as low-latency for the
`http-ntp` permission when it signals the low-latency profile or a ServiceDescription with a
Latency element.

## Notes for Part 12 checks

- `P12-2-MPD-22`: Part 4 P4-R101 reads `$Number$` **or** `$Time$` (unchanged since 0.5). Part 2
  adds no rule on combining the two identifiers; whether ISO/IEC 23009-1 permits both in one
  template is an open question (Part 2 `#template-variables` Issue). A check should not reject
  a template with both until it is answered, and may warn.
- The extension of the LeapSecondInformation check to all live MPDs (P4-R208 applies to every
  dynamic presentation) is a Part 12 decision; the Part 4 validator checks low-latency MPDs only.
- The time shift buffer rule of P4-R020 is not checked: Part 4 uses only
  `MPD@timeShiftBufferDepth`.
