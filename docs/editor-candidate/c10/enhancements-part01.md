# Part 1: items deferred from the 5.0.1 errata candidate

These items are not in candidate 5.0.1-draft.1 because they add content, change what the
document says about other parts, or need a decision. They are candidates for a later version
of Part 1 (5.1.0 or later). Nothing here is approved.

## A. Technical or content items (enhancements)

| ID | Location | Item | Why not an erratum | Proposed handling |
|---|---|---|---|---|
| ENH-P1-1 (E-P1-2) | Annex A, rows `dash-if-ondemand`, `dash-if-mixed` | Add that IOP v5 Part 3 keeps both identifiers with their IOP v4.3 meaning; optionally note the v4.3 3.10.4 spelling `dash-if-mixed-ondemand` that Part 3 treats as equivalent for clients (P3-R038) | Adds information about a later part (Part 3 editor's candidate, not published) | With the Part 3 publication. Proposed note below Table A.1: "IOP v5 Part 3 keeps `http://dashif.org/guidelines/dash-if-ondemand` and `http://dashif.org/guidelines/dash-if-mixed` with the meaning they have in IOP v4.3." |
| ENH-P1-2 (E-P1-3) | Annex A | List the low-latency identifier of Part 4 (and, if adopted, the gap-free constraint-set identifier of Part 2) | New identifier rows; depends on OQ-14 (registration, `www.` spelling) | After OQ-14 is answered by the Part 1 editor / IOP TF |
| ENH-P1-3 (E-P1-5) | 5.4.11 `#part-11-additional` | The list says Part 11 covers "Query and Token Mechanisms" (issue #30); the Part 11 draft does not | Changes the described scope of another part; the Part 11 scope is being defined in parallel (Campaign 10 Part 11 stream, OQ-17). The candidate leaves the published list unchanged ("among others" already makes it non-exhaustive) | Pending the Part 11 stream. Scope-neutral wording, if Part 11 drops the topic: "Part 11 includes additional functionalities relevant for interoperability, for example thumbnail tracks and metadata tracks." |
| ENH-P1-4 (D3) | Annex A, first paragraph | "the IOPs in Table A.1 and Extensions in A.2": there is no Table A.2 | Two possible corrections with different content: restore the extensions table of IOP v4.3 (Table 2) or delete the reference. Editor choice | Editor. If deletion: "This Annex defines the IOPs from previous versions of DASH-IF IOP in Table A.1. The version of the Implementation Guidelines in which each IOP was added is also provided in the table." |
| ENH-P1-5 (D5) | 6, last sentence | "Interoperability Points defined in earlier versions than v4.3": Annex A also lists two v4.3 points | Changes a statement of fact; trivial but not a typing error | "... defined in earlier versions, up to and including v4.3, ..." |
| ENH-P1-6 (D19) | 2.1, 5.5.1 | RFC 7230 to 7234 and RFC 5246 are obsoleted or updated (successor RFCs to be verified, e.g. RFC 9110 to 9112 for HTTP) | Changes normative references, technical | Next version of Part 1, see `docs/reconciliation/part01/proposals.md` section B |
| ENH-P1-7 (D20) | Introduction | Issue tracker of the old DASH-IF-IOP repository | Proposal P4 (single issue tracker) is with the Working Group | WG decision on P4 |
| ENH-P1-8 (D17, D18) | 5.4.7, 5.4.8 | Part 7 and Part 8 descriptions are those of v5.0.0 | Content update | Next version |
| ENH-P1-9 (D14) | 2.1, Introduction, 5.4 | Part titles differ between the reference list and clause 5.4 | Needs a decision on the official part titles (`publication/parts.yaml`) | Editor, with the publication architecture stream |
| ENH-P1-10 (D15) | Annex A | Normative or informative is not stated | Status of the annex is a content decision | Editor |
| ENH-P1-11 (D22) | 2.1 | Editions 14496-12:2021 and 23000-19:2022 not confirmed | Clause/edition to be verified; no guess | Verification task (ISO catalogue) |
| ENH-P1-12 (D7, D8, D9 rest, D10, D11, D12, D21, D24, D26, D29, D30, D4) | various | Duplicate reference, empty term/symbol clauses, missing abbreviations, interface-name and figure differences, language | Editorial but each needs a choice of wording or a figure change; left for the next revision to keep the errata candidate small and mechanical | Next version; can be added to a 5.0.1-draft.2 if the editor wants them as errata |

## B. Pending other streams

- E-P1-5 depends on the Part 11 scope (OQ-17). If the Part 11 stream confirms that query and
  token mechanisms stay out of Part 11, ENH-P1-3 can become an erratum of 5.0.1 (the published
  sentence would then be wrong about a published part); until then it is not.
