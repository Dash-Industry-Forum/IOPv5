# Part 10: items deferred from the 5.0.1 errata candidate

Not in candidate 5.0.1-draft.1, because they change or may change a requirement or a checked value,
or the correct text cannot be determined from the published document alone. Candidates for a later
version of Part 10 (or for a technical erratum, if the editor so decides). Nothing here is approved.
Defect numbers refer to `docs/reconciliation/part10/defects.md`.

## A. Technical erratum: `@contentType="meta"` (ENH-P10-1, formerly E-P10-1)

**Decided (Campaign 12, editor decision Q3): option A, `contentType="application"`, as a separately approved
technical correction of Part 10, not as an editorial erratum.** It is prepared on the branch
`maintenance/part10-technical-contenttype` (on top of this candidate), not in 5.0.1-draft.2. Whether it ships
with 5.0.1 or as 5.1.0 is for the editor (`docs/publication/architecture.md`: PATCH editorial, MINOR technical).

**Where.** 9.2.5 MPD signalling, item 5 (`#timed-metadata-signalling`), and Examples 9-1 and 9-2.

**Problem.** Item 5 requires "The `@contentType` attribute set to ”meta”", and both examples write
`contentType="meta"`. In the MPD schemas of ISO/IEC 23009-1 (the 5th edition, 2022, that Part 10
cites, and the later schema files), `@contentType` has the type `RFC6838ContentTypeType`, an
enumeration of `text`, `image`, `audio`, `video`, `application` and `font`. `meta` is not a value,
and it is not an RFC 6838 top-level media type either. An MPD that follows item 5 therefore fails
schema validation; the published requirement can never have produced a schema-valid MPD.

**Why it is not in the editorial candidate.** Any correction changes the value that packagers
write and that validators and clients compare. Which value replaces `meta` (or whether the
attribute is dropped) is a technical choice; it is editor decision T-03 (`c10/EDITOR-DECISIONS.md`),
"pass to the Part 10 editor; ask MPEG together with M-1". The change is normative: **yes**.

**Evidence.** DASH-IF Conformance Software `resources/xsd/DASH5th.xsd` and `DASH4th-amd1.xsd`,
type `RFC6838ContentTypeType` (local copies used in the Campaign 10 validator comparison);
the same enumeration in the MPD schema file used by the DASH-IF JSON MPD project; IETF RFC 6838
(top-level media types); published PDF p.16 (item 5) and p.17 (Examples 9-1, 9-2).

**Options (exact wording).**

| Option | Item 5 | Examples 9-1 and 9-2 | Consequence |
|---|---|---|---|
| A (recommended) | `The @contentType attribute set to "application"` | `contentType="application"` | Schema-valid; matches `@mimeType` `application/mp4` (item 4). Clients that select Adaptation Sets by `@contentType` see a non-audio/video type. Content made to 5.0.0 with `meta` stays schema-invalid and must be regenerated to conform; a client that looks for `meta` literally should also accept `application` |
| B | `The @contentType attribute, if present, set to "application"` | `contentType` removed | Schema-valid; `@contentType` is optional in the schema. Timed metadata is then identified only by the `urn:dashif:events:metadataconfiguration:2022` descriptor and `@codecs` |
| C | unchanged | unchanged | Keep `meta` and ask MPEG to add it to the enumeration. Content stays schema-invalid until a new MPD schema includes it |

Recommendation: A, with the client note "Clients identify timed metadata Adaptation Sets by the
`urn:dashif:events:metadataconfiguration:2022` descriptor and `@codecs`" as an informative note, and
the MPEG question of T-03 asked in any case. The wrong opening quotation mark of `”meta”` is
corrected together with this item.

## B. Other deferred items

| ID | Defect | Location | Item | Why not an erratum |
|---|---|---|---|---|
| ENH-P10-2 | D01 | 6.1 | "announced in the MPD ... may be ignored" contradicts 6.2.3.2 and 6.2.5 (probably "not announced") | Changes which events a client may ignore |
| ENH-P10-3 | D02 | Executive summary, 1, 4 | Promise a timing model, processing model, reference architecture, dispatch modes and a sample API that the document does not contain | Content |
| ENH-P10-4 | D04, D05 | 7.2.8 | `message_data` vs `@messageData`; list of characters that "break" XML (includes allowed characters, misses `&`) | Changes a recommendation's object |
| ENH-P10-5 | D06 | 7.1 and Table 7-1 | `@timescale` and `@presentationTimeOffset`: list says should/can, table says shall | Requirement conflict |
| ENH-P10-6 | D07 | 9.2.6 | "detect duplicated ISO/IEC 23001-18 spanning multiple samples": a word (probably "events") replaced | Probable reconstruction only |
| ENH-P10-7 | D08 | 9.2.5, Examples 9-1, 9-2 | `@value` "URI and value pairs": examples give URIs only; separator and missing value undefined | Defines a syntax |
| ENH-P10-8 | D09, D11, D12, D14, D16 | 9.2.5, 1, 6.1, 6.2.2.x, 6.2.5, 7.2.8, 7.2.10, Tables 6-1, 7-1 | Mixed list of requirements; "must" (six times); requirement in a NOTE; "Recommended usage" captions over "shall" cells | Which cases mean "shall" is technical |
| ENH-P10-9 | D10 | 7.2.3, 8 | "equivalency rules" are defined only for inband events | Defines a rule |
| ENH-P10-10 | D13 | Table 6-2 | `presentation_time` and `presentation_time_delta` both "shall be set"; version not stated | Requirement scope |
| ENH-P10-11 | D15 | 6.2.3.3 | Second paragraph starts without its first words ("DASHEventMessageBox version 1, ...") | Probable reconstruction ("When using" or "For") |
| ENH-P10-12 | D17 | 7.2.7 | "256 kb – 1MB": kilobit or kilobyte | Value ambiguity |
| ENH-P10-13 | D21 to D25, D29 | 2.2, 3.1, 3.2, 3.3, 5, 9.3 | Unused reference [i.2] and term; empty Symbols clause; missing abbreviations (ABR, API, EPT, ISOBMFF, URI); "clauses" for one clause; "As mentioned" | Content choices; can go into a 5.0.1-draft.2 if wanted |
| ENH-P10-14 | D31 | 5, 6.1, 7.1, 9.1, 10 | Clause numbers of ISO/IEC 23009-1 and 14496-12 were copied, not checked | Verification task (clause to be verified) |
| ENH-P10-15 | language list | 9.2.6 | `EventMessageEmtpyBox (emeb)`: the box name is to be verified against ISO/IEC 23001-18 before it is respelled | Name of a box defined elsewhere; not verified (standards library not accessible) |
| ENH-P10-16 | language list | Introduction, 9.1, several | Series name "IOP V5.0.0" (Part 7 #114 pattern); "Timed metadata representation carry tracks ... similarly (i.e. as in media)"; "signalling"/"signaling", "ISO-BMFF"/"ISOBMFF", code font | Rewording; next version |

## C. Defects of the published PDF that are not in the web edition

D27 and D28 (lists of tables and examples), D30 (empty last row of Annex A) and the disclaimer
spelling "pe mitted" exist only in the Word/PDF edition: the web edition generates the lists, has no
empty row and uses the shared IPR text. No action in the web edition.
