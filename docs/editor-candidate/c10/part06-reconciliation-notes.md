# Part 6: disposition of the six reconciliation notes (Issue boxes)

Candidate 5.1.1-draft.1, branch `maintenance/part06-5.1.1-candidate`.

## Finding

The six Issue boxes are **not in the web edition**. The build of Part 6 includes only
`01-spec-text.inc.md` and `06-content-protection.inc.md` (see `part06-content-protection.bs`), which
follow the published v5.1.0 text and contain no Issue box (the built HTML has 0 `class="issue"`).
The boxes are in four source files of the earlier Bikeshed draft that no page includes
(`10-general`, `40-license-request-model`, `80-misc`, `90-enhanced-clear-key`; listed as unused in
`docs/reconciliation/part06/README.md`). They were written before the reconciliation against
v5.1.0 and are answered by it.

Each box is replaced by an HTML comment that points here; the draft files are otherwise
unchanged and still not built. Nothing in the published text changes because of these notes.

## Dispositions

| Note | File (draft, not built) | Question | Published v5.1.0 / web edition | Disposition |
|---|---|---|---|---|
| N-1 | `10-general.inc.md` (DRM system configuration) | Generalise the rule "select a random item from a set of equivalent `laurl`/`authzurl`" to all sets of alternative URLs | v5.1.0 7.3 keeps the rule for `dashif:Laurl`/`Authzurl` only, with the condition "if the attributes of the elements have the same values"; the web edition has the same text | **Technical item**: ENH-P6-1 (general URL-alternative handling, possible home Part 2 BaseURL selection). No erratum |
| N-2 | `10-general.inc.md` (HDCP) | Backfill of v5.1.0 clause 7.4 "Signaling HDCP output control information" still to be checked | The web edition (`01-spec-text.inc.md` `#SignalingHDCP`) is v5.1.0 7.4 word for word, including the example; the comparison found 152 of 152 modal sentences identical | **Web edition matches the PDF**; resolved. The example's leading space in `@schemeIdUri` and "required required"/"enfoce" are **errata** E-P6-11 to E-P6-13 |
| N-3 | `40-license-request-model.inc.md` | Define a useful set of problem types for license request failures | The interoperable license request model with `https://dashif.org/drm-problems/...` types is not in v5.1.0 at all (draft-only content) | **Technical item**: ENH-P6-2 (future Part 6 version). No erratum |
| N-4 | `80-misc.inc.md` (schema) | Draft lacks the published `Certurl` element and explanatory subclauses; namespace | v5.1.0 clause 5 (5.2 `Laurl`, 5.3 `Authzurl`, 5.4 `Certurl`) and Annex A schema with namespace `https://dashif.org/CPS`; the web edition has all of them (`#Schema`, `#LAURL`, `#AUTHURL`, `#CERTURL`, `#XMLSchema`). The draft's namespace `https://dashif.org/` is superseded | **Web edition matches the PDF**; resolved |
| N-5 | `80-misc.inc.md` (casing) | `Laurl` (prose) vs `laurl` (draft schema and examples); which casing is canonical | v5.1.0 uses `Laurl`, `Authzurl`, `Certurl` consistently in prose, examples (7.3, 7.5, 8, 10) and the Annex A schema (`xs:element name="Laurl"`). The web edition follows it (all `dashif:` uses capitalised) | **Web edition matches the PDF**; resolved: canonical casing is the published one. Compatibility with the lowercase `dashif:laurl` of IOP v4.3-era content and players is a **technical item**, ENH-P6-3 |
| N-6 | `90-enhanced-clear-key.inc.md` | Migration of v5.1.0 clause 11 (ECCP), cross-references and interaction with the license request model still to be reviewed | The web edition `#ECCP` (11.1 to 11.7) is v5.1.0 clause 11; its two typing errors are errata E-P6-20, E-P6-21 | **Web edition matches the PDF**; resolved. Interaction with a future license request model: part of ENH-P6-2 |

Summary: 4 resolved because the web edition matches the published text (N-2, N-4, N-5, N-6), of which
N-2 and N-6 also produced errata of the published text; 2 are technical items for a later version
(N-1, N-3), plus one compatibility question from N-5 (ENH-P6-3). None needed a change of the published
requirements.

Note for the release step: the four unused draft files could be moved out of
`specs/part06-content-protection/` (for example to `docs/reconciliation/part06/draft/`) so that they
cannot be mistaken for the specification. This is a repository-structure decision and is not part of
the errata candidate.
