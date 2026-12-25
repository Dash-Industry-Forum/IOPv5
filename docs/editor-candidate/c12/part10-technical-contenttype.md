# Part 10: technical correction of `@contentType` for timed metadata (editor decision Q3)

Branch `maintenance/part10-technical-contenttype`, on top of the editorial candidate
`maintenance/part10-5.0.1-candidate` (5.0.1-draft.2). Candidate label **5.1.0-draft.1**: the version
number is not decided here (see "Version" below). Not published.

**Decision.** Campaign 12, Block A, Q3: alternative A. For the timed metadata Adaptation Sets of Part 10,
`contentType="application"` is required instead of `contentType="meta"`, in the normative text and in the
MPD examples. It is a separately approved technical correction, not an editorial erratum. The published
5.0.0 and its PDF are unchanged.

**Normative meaning changes: yes.** The value that packagers write and that validators and clients compare
changes. `meta` is not a value of `@contentType` in the MPD schemas of ISO/IEC 23009-1 (type
`RFC6838ContentTypeType`: text, image, audio, video, application, font), so an MPD that follows 5.0.0 is
not schema-valid; with `application` it can be. Content made to 5.0.0 with `meta` must be regenerated to
conform to the corrected version.

| ID | Location | Old text | New text |
|---|---|---|---|
| T-P10-1a | 9.2.5 MPD signaling (`#timed-metadata-signalling`), item 5 | `<li>The <code>@contentType</code> attribute set to ”meta”</li>` | `<li>The <code>@contentType</code> attribute set to "application"</li>` |
| T-P10-1b | Example 9-1 (`#example-metadata-track`), first line | `<AdaptationSet codecs="urim" contentType="meta" mimeType="application/mp4" id="1"` | `<AdaptationSet codecs="urim" contentType="application" mimeType="application/mp4" id="1"` |
| T-P10-1c | Example 9-2 (`#example-event-message-track`), first line | `<AdaptationSet codecs="evte" contentType="meta" mimeType="application/mp4" id="1"` | `<AdaptationSet codecs="evte" contentType="application" mimeType="application/mp4" id="1"` |

The wrong opening quotation mark of `”meta”` is corrected with the value (straight quotation marks).

Not added: the informative client note that the Campaign 11 recommendation proposed together with A
("clients identify timed metadata Adaptation Sets by the `urn:dashif:events:metadataconfiguration:2022`
descriptor and `@codecs`"). The approved alternative A names the requirement and the examples only; the
note is listed for the editor in the pull request.

Outside this branch (integration branch, other streams): Part 11 `#specific-metadata-tracks` (its Issue on
`meta`), Part 12 conformance checks, and the MPEG clarification package (Block E1).

## Version

`docs/publication/architecture.md`, "Status and version": "PATCH: editorial corrections. MINOR: technical
changes." By that rule a technical correction gives **5.1.0**. Options for the editor:

1. **Recommended: 5.1.0.** Release the editorial 5.0.1 from `maintenance/part10-5.0.1-candidate` first
   (or not at all), and release this correction as 5.1.0 (`5.1.0-draft.1` when the label is set). The
   version then tells implementers that a checked value changed.
2. 5.0.1 with both: one release, but a PATCH version would carry a normative change, against the rule.

Coordinator resolution (Campaign 12): the versioning rule of `docs/publication/architecture.md` (PATCH for editorial corrections, MINOR for technical changes) settles option 1, so the candidate is 5.1.0. The cover, title and running header show `5.1.0-draft.1` and the catalogue status
Working Draft (draft marks on every page).
