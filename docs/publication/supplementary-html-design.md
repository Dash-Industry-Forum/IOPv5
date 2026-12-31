# Adding a verified HTML edition to a version published as PDF only

Status: **prepared in the tools, opt-in and off by default; not used by the first release** (Campaign 12 supplement to ED-12, editor decision D4: "Prepare a controlled supplementary-HTML mechanism allowing a faithful HTML representation to become available later without modifying existing published artifacts or unnecessarily incrementing the technical specification version. Keep this mechanism separate from the initial release. It must not delay the first publication."). Option C below is implemented in `template.py`, `assemble_site.py` and `check_deployed.py`, with tests (section 7). `release-site.yml` and `release_dry_run.py` are not changed and do not pass `--supplements`, so no release can produce a supplement until a separately reviewed change enables it (section 8). The archive protection is not weakened: it is extended to the new folders.

The earlier assessment (Campaign 12 decision D3 of 2026-12-25, block D) follows; sections 1 to 6 are the design, sections 7 and 8 what is implemented and what remains.

## 1. The problem

- The first release publishes every published version in its own folder, `/IOPv5/part-N/<version>/`. A part whose web edition is not confirmed is released PDF-only: the folder holds the published PDF and a short version page, and the version archive `/IOPv5/part-N/versions/` says "PDF only; no HTML edition".
- Version folders never change (`assemble_site.py --previous`, architecture "Version archives"). The Campaign 12 rehearsal confirmed that a web edition confirmed after the first release is refused: "part-6/5.1.0/ is published already as PDF; it cannot be replaced by a new web edition" (`docs/editor-candidate/c12/release-rehearsal-report.md`, refusal 02).
- Today the only way to publish that HTML edition is a new PATCH version. A PATCH version, however, says that the text changed, which is untrue for a pure HTML representation. The decision rules this out ("without ... artificially incrementing the technical specification version").

Fidelity verdicts (FR-09): Parts 5 to 10 can be confirmed before the first release. Part 1 could not while its web edition contained Annexes Y and Z; since editor decision D3 removed them, the FR-09 rerun finds it can be confirmed too ([historical-web-edition-fidelity.md](../editor-candidate/c12/historical-web-edition-fidelity.md), update). Part 1 stays PDF-only in the first release unless the editor decides otherwise, so the mechanism matters for Part 1 and later for any edition that the editors cannot confirm in time.

## 2. Requirements

| # | Requirement | Source |
|---|---|---|
| S-1 | No byte of any deployed file of a version folder changes; no file is removed from it | D3, architecture "Version archives" |
| S-2 | The technical version stays the same: the HTML is a representation of version X, not version X.1 | D3 |
| S-3 | The published PDF remains the specification of that version; the HTML says so and names the PDF and its SHA-256 | D3, B1 qualification 3 |
| S-4 | The HTML is added only after an explicit confirmation that it matches the PDF (editor of the part), and only through the normal release (approval in `approvals.yaml`, release starter, a different approver) | D4 |
| S-5 | Once deployed, the supplement is itself immutable and protected like a version folder, including through rollback points and `check_deployed.py` | WP5 |
| S-6 | Readers find it: version archive, stable address `/part-N/#clause`, the version page of that version | D6 (stable links, version history) |
| S-7 | A second, corrected HTML representation of the same version is possible without touching the first | S-1 |

## 3. Options

| Option | How | Assessment |
|---|---|---|
| A. New PATCH version | Publish 5.0.1 with the HTML | Works today, but violates S-2 (an artificial version). Rejected by D3 |
| B. Add files to the version folder | `part-1/5.0.0/` gets `index.html` replaced and the HTML added | Violates S-1; it needs exactly the weakening of the archive protection that D3 forbids. Rejected |
| C. Supplement in its own immutable folder | A new folder outside the version folder, for example `part-1/5.0.0-html.1/`, holding the HTML representation; mutable pages (archive, forwarding, `latest.js`) point to it | Meets S-1 to S-7. **Recommended** for a separate architectural change |
| D. HTML only in `draft/` as unconfirmed web edition | Keep showing it at `/part-N/draft/` with the "Unconfirmed web edition" mark | Possible today, but it is not a publication and does not satisfy "verified HTML representation". Useful as an interim state |

## 4. Recommended design (option C)

**Address.** `/IOPv5/part-N/<version>-html.<k>/`, for example `/IOPv5/part-1/5.0.0-html.1/`. `k` starts at 1; a corrected representation becomes `-html.2` (S-7). The name is outside `template.SEMVER`, so it can never be mistaken for a version folder, and it sorts next to its version.

**Content.** The page built from the confirmed sources, the images it uses, and `supplement.json`:

```json
{"document": "part01-overview", "represents": "5.0.0", "pdf": "DASH-IF-IOP-Part1-v5.0.0.pdf",
 "pdf_sha256": "624e4b8c…", "confirmed_by": "…", "confirmation": "link", "sources": {"specs/part01-overview": "…", "specs/_boilerplate": "…"}}
```

It holds no PDF: the PDF stays in the version folder, and the page links to `../5.0.0/<file>.pdf`.

**Marking.** Cover status: "HTML representation of the published version 5.0.0. The published PDF (link, SHA-256) is the specification." No "not a DASH-IF publication" mark (it is confirmed and approved), but also not the plain "Published" of a release, so that S-3 is visible. `check_pdf.py` does not apply (no PDF is made from it); instead a check compares the identity line, title and series of the page with the catalogue entry of the version.

**Catalogue.** The version entry in `parts.yaml` gets `html: {k: 1, date: …}`. `template.kind()` gets a fourth kind, `supplement`, used only for this build.

**Discovery without touching the version folder.**

- `/part-N/versions/` (mutable) shows "PDF; HTML representation added <date>" with a link.
- `/part-N/index.html` (mutable forwarding page) sends `#clause` links to the supplement when it is the latest version.
- The version page of a PDF-only version already loads `../latest.js` (mutable) to show the "Superseded" notice. If `latest.js` also carries `window.IOP_HTML = {"5.0.0": "5.0.0-html.1"}` and the version page script shows "An HTML representation of this version is available", the old page announces the supplement without changing a byte. **Timing:** this hook must be in the version page *before* the first release, because the version pages of the first release can never be changed afterwards. Without the hook, readers still find the supplement through the archive and the stable address. Adding the hook is part of the separately reviewed change; it is not made here.

**Protection (S-5).**

- `assemble_site.keep_versions` treats `*-html.*` folders like version folders: copied unchanged from the deployed site, and refused if a release would put other content into one.
- A supplement folder may be *added* only when the catalogue has the matching `html` entry, the version folder exists on the deployed site, and the approval of the part is valid.
- `check_deployed.py` probes the supplement folders of the catalogue like the version folders.
- Rollback points contain them like any other file.

**Approval (S-4).** The approval item stays `specs/<part>`; its approver confirms "this HTML matches the published PDF of version X". The run summary names the supplement explicitly, so that the release approver sees that a supplement is being added.

## 5. What would have to change (for the separate review)

| Area | Change |
|---|---|
| `architecture.md` | New address form, the `supplement` kind, the rules above |
| `template.py` | `kind() == "supplement"`, cover text, identity, `latest.js` field, version page hook |
| `assemble_site.py` | Build the supplement folder; extend `keep_versions`; archive page and forwarding |
| `check_deployed.py`, `release_dry_run.py` | Probe and rehearse supplement folders |
| Tests | Supplement added without any change to the version folder; second supplement; refusal to change a deployed supplement; refusal without the catalogue entry; rollback carries it |
| Part 1 Annex Z.3.2 | One sentence: a verified HTML representation of a PDF-only version may be added later at its own address |

## 6. Recommendation (Campaign 12, block D; superseded in part by D4)

1. ~~Do not change the tools now.~~ D4: the tools are prepared, opt-in and off by default (section 7). The archive protection is extended, not weakened.
2. First release: release each part whose web edition is confirmed with its HTML; release Part 1 (and any part not confirmed in time) PDF-only. This is supported and rehearsed (`release-rehearsal-report.md`, r1 and r1c). Unchanged by D4.
3. To publish the HTML of Part 1 5.0.0 later without a PATCH version: enable `--supplements` in the release path by a separately reviewed change (section 8), then release as in section 4. If the version-page hook of section 4 is wanted, decide before the first release, because the version pages of the first release are final.

## 7. What is implemented (D4)

| Piece | Behaviour |
|---|---|
| Catalogue | `html: {k: 1, date: YYYY-MM-DD, reference: ...}` in a version entry of `parts.yaml` (`published` or `earlier`). `template.html_entry()` checks it (k an integer from 1; date required); `template.supplement_folders()` lists `<version>-html.1` to `<version>-html.<k>`: a corrected representation raises k, and the earlier ones stay listed (S-7) |
| Kind | `template.kind()` gives `supplement` for a part with status Published whose latest published version has an `html` entry; folder `part-N/<version>-html.<k>/` (`template.SUPPLEMENT`, outside `SEMVER`). Cover: the identity, series and title of the published PDF, the sentence "This is an HTML representation of the published version X, confirmed to match its PDF. The published PDF (SHA-256 ...) is the DASH-IF specification" (S-3), no "not a DASH-IF publication" mark, dated by the publication |
| Assembly | `assemble_site.py --supplements` writes the page, its resources and `supplement.json` (document, represented version, `html` entry, PDF name and SHA-256, commit, Git ids of the sources); no PDF in the folder, the page links to `../<version>/<file>.pdf`. The version folder `part-N/<version>/` is built as before (PDF-only version page) and, with `--previous`, kept byte for byte. `versions/` says "PDF; HTML representation added <date>" with a link, `latest.js` carries `window.IOP_HTML`, and `/part-N/#clause` forwards to the supplement (S-6) |
| Off by default | Without `--supplements`, an `html` entry stops the assembly ("the supplementary-HTML mechanism is off"). With no `html` entry, the output is byte for byte the same with or without the option, and the same as with the tools before D4 |
| Protection (S-1, S-5) | A supplement is added only for a version that is on the deployed site (`--previous`), so the first release cannot carry one. Supplement folders of the deployed site are copied unchanged (`keep_supplements`); other sources for the same `html.k` are refused, and so is a catalogue that no longer lists a deployed supplement. `check_deployed.py` probes the supplement folders of the catalogue like version folders. Rollback points contain them like any other file |

Tests (`tests/test_publication.py`, class `Supplements`, in `build.yml`): the catalogue lists none and no part is of kind supplement; unused mechanism gives identical sites for the first release, a PDF-only release and a preview, with and without `--previous`; the deployed site is only read and every version folder stays byte for byte when a supplement is added; refusals: entry without the option, supplement in a first release, changed sources, dropped entry, malformed entry; a corrected representation gets its own folder and the first stays; cover marking; `check_deployed.py` knows the folders. A mutation check (protection code disabled) makes two of them fail.

Evidence that the first release is not affected (Campaign 12, `campaign12/final-d34`): the first release (Part 1 PDF-only, Parts 5 to 10 with web editions, published PDFs) and a PDF-only release were built and assembled at the same commit once with the tools of D4 and once with the tools of 04fab03: both sites are byte for byte identical (`docs/editor-candidate/c12/final-d34-report.md`).

## 8. What remains (separately reviewed change, not part of the first release)

| Item | Why it is not done |
|---|---|
| `release-site.yml` and `release_dry_run.py` pass `--supplements` (and the release summary names the supplement for the approver, S-4) | D4: the mechanism stays separate from the first release; changing the release workflow needs its own review |
| `check_pdf.py` / `make_pdf.py` for kind `supplement` (CI prints a PDF of every template page) | No PDF is published from a supplement; needed only once a catalogue entry exists |
| Version-page hook (`window.IOP_HTML` read by the PDF-only version pages) | It would change the bytes of the first-release version pages; the editor decides before the first release (open item of [PUBLICATION-READINESS.md](PUBLICATION-READINESS.md)). Without it, readers find a supplement through `versions/` and `/part-N/#clause` |
| Part 1 Annex Z.3.2 sentence | Added to the development candidate (`campaign12/part01-next`), not to a published edition |
