# Approved technical corrections and next-revision enhancements of published parts

Campaign 12, stream "fidelity" (WP4). This list is **separate from the editorial errata**: the 105
editorial correction items approved in Block C are in the change lists of the five maintenance
candidates (`docs/editor-candidate/c11/ERRATA-REVIEW.md`). An item here changes, or may change, what a
conforming implementation does, so it never goes into an editorial PATCH candidate or into a web edition
of a published version.

## 1. Approved technical corrections

| ID | Part, published version | Decision | Change | Normative meaning changes | Branch | Version |
|---|---|---|---|---|---|---|
| T-P10-1 (was E-P10-1, ENH-P10-1; decision T-03) | Part 10, 5.0.0 | Q3, alternative A (Block A); "a separately approved technical correction to Part 10, not a mechanical editorial erratum" | 9.2.5 `#timed-metadata-signalling` item 5: `@contentType` set to "application" instead of "meta"; Examples 9-1 and 9-2: `contentType="application"` | Yes: the value that packagers write and validators and clients compare. `meta` is not in the `@contentType` enumeration of the MPD schemas (`RFC6838ContentTypeType`); MPDs made to 5.0.0 must be regenerated | `maintenance/part10-technical-contenttype` (on top of the editorial 5.0.1-draft.2), candidate label `5.1.0-draft.1` since 328111b; change list `docs/editor-candidate/c12/part10-technical-contenttype.md` on that branch | **Editor decides** 5.0.1 or 5.1.0; recommendation 5.1.0 (section 3) |

Consequences outside Part 10 (Q3 also names them; other streams, integration branch): the Part 11
reference (`#specific-metadata-tracks`, its Issue on `meta`), the Part 12 conformance checks for
`@contentType` of timed metadata, and the MPEG clarification package (Block E1, "timed metadata content
type"). Not edited by this stream.

Open choice for the editor inside T-P10-1: the Campaign 11 recommendation proposed an informative client
note together with alternative A ("clients identify timed metadata Adaptation Sets by the
`urn:dashif:events:metadataconfiguration:2022` descriptor and `@codecs`"). The approved alternative names
only the requirement and the examples, so the note is **not** on the branch. It can be added on request.

ISO verification: **V-35** (new, this stream). Claim: ISO/IEC 23009-1 restricts `@contentType` to the
RFC 6838 top-level media types (the schemas enumerate text, image, audio, video, application, font).
Evidence so far is schema evidence only, which Q4 says does not replace the normative text. Interim
treatment: the correction stands on the editor decision Q3 and on schema validity; the normative clause of
ISO/IEC 23009-1 on `@contentType` is "clause to be verified". No ISO clause number is cited on the branch.

## 2. Approved enhancements for the next technical revision (not in any editorial patch)

| ID | Part | Decision | Change | Where recorded | State |
|---|---|---|---|---|---|
| ENH-P5-11 (was E-P5-9) | Part 5, 5.0.0, 5.7.2 Table 5, `Latency@target` | Block C: "make it optional, using O, in the next technical revision. Do not silently include this in the editorial patch" | Use column '0' becomes 'O' (optional, as in Table 2) | `docs/editor-candidate/c10/enhancements-part05.md` on `maintenance/part05-5.0.1-candidate` (decision recorded, c9ffb72) | Not applied anywhere. 5.0.1-draft.2 and the web edition keep the published '0'. To be applied in the first technical revision of Part 5 (5.1.0-draft.1 under the versioning rule) |

## 3. Version of the Part 10 technical correction (item for the editor)

`docs/publication/architecture.md`, "Status and version": "PATCH: editorial corrections. MINOR: technical
changes." A draft "is named after the version it will become, with a counter". Applied to T-P10-1:

| Option | Releases | Fit with the rule |
|---|---|---|
| **A (recommended): 5.1.0** | Editorial 5.0.1 from `maintenance/part10-5.0.1-candidate` (optional, may be skipped), then 5.1.0 = 5.0.1 + T-P10-1, drafts `5.1.0-draft.N` | Matches: a technical change is a MINOR version, and the version tells implementers that a checked value changed |
| B: 5.0.1 with both | One release: editorial errata and T-P10-1 | Against the rule: a PATCH version would carry a normative change |

Coordinator resolution (Campaign 12, 2026-12-26): the settled versioning rule decides option A, so this is not an editor
decision. The branch's `Revision` is `5.1.0-draft.1` since 328111b (draft PR #137).

## 4. Not technical corrections (for completeness)

- Part 6 publication date of 5.1.0, 2025-12-08 (Block C): a catalogue correction, not a text change; row
  E-P6-22 of the editorial candidate 5.1.1-draft.2.
- Part 7 clause 4 non-CMAF sentence (E-P7-1): editorial, kept in 5.1.1; it does not make CMAF mandatory
  (ENH-P7-1 stays an enhancement).
- Part 7 FR-05 (Document Status subclause removed): a fidelity correction of the web edition and of the
  5.1.1 candidate, not a change of the published content.
