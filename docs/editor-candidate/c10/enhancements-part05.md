# Part 5: items deferred from the 5.0.1 errata candidate

Not in candidate 5.0.1-draft.1, because they change or may change a requirement, or the
correct text cannot be determined from the published document alone. Candidates for a later
version of Part 5. Defect numbers refer to `docs/reconciliation/part05/defects.md`.

| ID | Defect | Location | Item | Why not an erratum |
|---|---|---|---|---|
| ENH-P5-1 | D20 | 5.7.2, Table 5, InitializationSet | "it must set the @inAllPeriods of the Initialization Set is set to false": broken sentence containing a requirement | Rewording fixes the requirement ("must" → shall?), see D31 |
| ENH-P5-2 | D31 | 5.5.1, 5.6.2.2, 5.6.4.1, 5.7.2, 5.7.3, 5.8.1, 5.9.2, 5.9.4, 5.10.3 | "must"/"MUST" not allowed by the modal-verb clause | Which cases mean "shall" is a technical decision |
| ENH-P5-3 | D6 | Table 5, AdaptationSet (ad and slate) | "please refer to Table 3": Table 3 is the SCTE-35 example; intended target unclear | Target cannot be determined |
| ENH-P5-4 | D14 | 5.4 / Table 5 | `@initializationRefId` vs `@initializationSetRef` | Attribute name to be checked against ISO/IEC 23009-1 (clause to be verified) |
| ENH-P5-5 | D7, D8, D10, D11, D12, D13 | 5.2, 5.3, 5.4, 5.6.4, 5.6.5, 5.7.3 | Other wrong or missing clause, reference and interface numbers | Probable targets only ("probably"); editor confirmation needed before they become errata |
| ENH-P5-6 | D21, D22, D23, D24, D25, D26 | 5.4, 5.5.1, 5.6.4.2, 5.6.5, 5.7.1, 5.7.4 | Missing words in requirement bullets, space in a compared `@type` value, list structure | Touch requirement sentences or compared values |
| ENH-P5-7 | D28, D29 | Figures 1, 5, 7 | Wrong labels and arrow directions | Figure redraw |
| ENH-P5-8 | D32, D33, D34, D35, D30 | 3.1, 3.2, 5.1.1, 5.6.5, 5.7.1 | Status statements, duplicate term, empty Symbols clause | Content decisions |
| ENH-P5-9 | D38 | Annex A, cover | Publication date 2021-11-30 / 2021-11 / parts.yaml 2021-11-29 | Editor confirms the date |
| ENH-P5-10 | Language list | 3.3, 5.4, 5.5.2, 5.7.1 to 5.8.2 | Remaining language errors ("may removed", "can used", "built on to of", ...) | Editorial; left for a 5.0.1-draft.2 if the editor wants them, to keep this candidate mechanical |
| ENH-P5-11 | D17 (was E-P5-9) | 5.7.2, Table 5, `Latency@target` | Use column '0' with the description 'Target Latency is provided'. The key defines M, O and R for attributes; in the same column '0' means 'shall be absent' for elements (SegmentList, EmptyAdaptationSet, UTCTiming). 'O' (optional, as in Table 2) and 'M' ('is provided') are both possible readings | Moved out of the 5.0.1 candidate in Campaign 11: the correction chooses between 'absent', 'optional' and 'mandatory', so normative meaning can change. **Decided by the editor (Campaign 12, Block C): 'O' (optional), in the next technical revision of Part 5, not in the editorial 5.0.1 patch.** 5.0.1 keeps the published '0' |
