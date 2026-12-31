# Provenance and status of the reports in this folder

The reports here were written by tools or from tool output, mostly from extracted text of
the corpus. They are kept for provenance. They are not authoritative and not a source of
requirements: requirements in IOP v5 cite their sources directly.

Generated reports are not edited by hand (see `AGENTS.md`). Status notes and known errors
are recorded in this file instead. To change a report, fix its input or its tool and
generate it again.

## Change request "Low-latency Modes for DASH" r8 and r9

Status checked on 2026-12-23 against public sources:

- **r8** (Live TF, 2020-03-27) is public at <https://dashif.org/docs/CR-Low-Latency-Live-r8.pdf>.
  Its cover marks the status "Agreed", and DASH-IF lists it under "Agreed Additions for Next Version".
  It is an agreed change request, not a published guideline: no public record shows an IPR review,
  and none names the body that agreed it beyond the task force.
- **r9** ("Fast Tune-in and Switching") is not publicly available, and its status is unknown.
  Everything a report says about r9 describes draft material, not agreed text.

| Report | Status | Known errors |
|---|---|---|
| `reconcile-low-latency-r8-r9.md` | Not reliable | It says that r8 numbers the low-latency clauses 6.4.x. The public r8 uses 9.X throughout, so the report probably compared another file. Do not use its conclusion that r8 and r9 have the same core requirements. |
| `delta-cr-low-latency-live-r8-vs-cr-low-latency-live-r9.md` | Heuristic structural diff (`rag/tools/delta_report.py`) | It finds no shared headings because the inputs differ in format and numbering; not usable as evidence of the content of r9. |
