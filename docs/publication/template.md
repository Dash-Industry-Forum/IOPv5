# Publication template and style rules

Status: general layout approved by the project owner on 2026-12-21, after review of Parts 1 and 4.

## Try it

From the repository root, in the project environment:

```bash
python publication/tools/build_all.py --template --die-on warning --out dist
python publication/tools/make_pdf.py dist/part04-live-low-latency.html
```

Without `--template` the build is the same as before. With it, the parts marked `template: true` in `publication/parts.yaml` use the new layout, and `index.html` becomes the new home page.

| File | Purpose |
|---|---|
| `publication/parts.yaml` | The list of documents: titles, status, published versions |
| `publication/template/iop.css` | Layout for screen, phone and print |
| `publication/tools/template.py` | Makes the cover, navigation and home page |
| `publication/template/iop.js` | Contents panel: collapse, change the width, remember both |
| `publication/tools/make_pdf.py` | Makes the PDF with Chrome, with page numbers in the contents list |
| `publication/tools/check_pdf.py` | Checks that a PDF shows the same title, identity, version, status, date and marking as its page |
| `publication/tools/check_anchors.py` | Checks that a candidate keeps the anchors of the latest published version |
| `publication/template/vendor/` | Mermaid 10.9.3 (MIT), stored in the repository with its licence and checksums |
| `specs/_boilerplate/cover-notice.html` | The designation and notice of the published PDFs, word for word |

The template does not change any file in `specs/`.

## What the template does

- **Cover:** series, part number and title, identity line, status with one sentence on what it means, version, latest published version, editors, feedback links, publisher, and the commit the copy was built from.
- **Identity line:** as on the published PDFs, `DASH-IF IOP-7 V5.1.0 (2026-11)`. A web edition of a published version carries the month of that version, so that it cannot be mistaken for a new one; the date of its last edit is in the Version row. A draft carries its day, `DASH-IF IOP-2 V0.5 (2026-12-24)`. A companion has no number: `DASH-IF IOP Feature Inventory V0.3 (2026-12-24)`. The running header of the PDF repeats the identity line and the status.
- **Dates:** the document date is the date of the last change to the text. The day the copy was built is shown separately ("This copy").
- **Navigation:** home, previous part, next part, list of all parts, and links to the PDF and to the published version. The home page lists published specifications and working drafts separately.
- **Contents panel:** narrower, can be closed, and its width can be changed with the mouse or the arrow keys.
- **Front matter:** Intellectual Property Rights and Modal Verbs have no clause number, as in the published PDFs. Scope is therefore clause 1. In the current layout Scope is clause 2, so every clause number drops by one.
- **PDF:** A4 cover page, contents list with page numbers, bookmarks, running header with document number, version, status and date. Tables with seven or more columns are printed on landscape pages. `make_pdf.py` stops if Chrome had to scale the pages down because something is wider than the page.
- **Links between parts:** the sources write them as `https://dashif.org/Guidelines/iop-v5/<folder>.html#clause`, an address that does not exist. The template build turns them into links to the neighbouring file, `assemble_site.py` into site addresses, and `make_pdf.py` into the permanent address `https://dashif.org/IOPv5/part-N/#clause` (the `site` line of `parts.yaml`). Authors keep writing the old form until the sources are changed in one step.
- **Canonical address:** the permanent address of the draft, `https://dashif.org/IOPv5/part-N/draft/`, in place of the `URL` line of the `.bs` file.
- **Development candidates and releases:** every build that is not a release (drafts, errata candidates, versions under review, unconfirmed web editions) has a banner at the top of the page, a line in the cover status box and, in the PDF, a line in the foot of every page: "Development candidate — not a DASH-IF publication" (or "Unconfirmed web edition — not a DASH-IF publication; the published PDF is the specification"). It also carries `noindex`. A release (status Published, version of the latest published version) has none of this, and its canonical address is the version folder. See [architecture](architecture.md), "Status and version".
- **Identity in the page:** `<meta name="iop-identity">`, `iop-version`, `iop-status`, `iop-date`, `iop-kind` and `iop-canonical` give the identity of the build to tools; `check_pdf.py` compares them with the PDF.
- **Legal notices:** the IPR, foreword and modal-verb text comes only from `specs/_boilerplate/ipr.inc.md`; the cover notice only from `specs/_boilerplate/cover-notice.html`. Nothing is written in the template. `legal` in `parts.yaml` selects one of two variants for the two open questions P-06 and P-07:

  | Setting | `published` (default) | other value |
  |---|---|---|
  | `ipr_address` | A web edition prints the IPR policy address of its published PDF (`ipr` of the version in `parts.yaml`: `http://dashif.org/` for Parts 1, 5, 7, 8, 9, 10; `https://www.dashif.org/` for Part 6). Drafts print the address of the shared text | `harmonised`: every document prints the address of the shared text, `https://www.dashif.org/` |
  | `cover_notice` | A web edition shows the designation of its PDF on the cover ("TECHNICAL SPECIFICATION"; not found in the text of the Part 10 PDF, so not shown there), and the postal address and the "Important notice" after the cover; in print they are on page 2, as in the published PDFs. Drafts show none | `none`: no document shows them |

  Only the address in the sentence "… IPR Policy can be obtained at …" changes; the build stops if that sentence is not found.
- **Typography:** one font stack, `Arial, Helvetica, "Liberation Sans", sans-serif`, for the page, the PDF, the home page and the version pages; code in `Consolas, "Liberation Mono", Menlo, monospace`. Heading sizes on screen 1.5, 1.25, 1.1 and 1 em, in print 14, 12, 11 and 10 pt; body 10 pt in print; tables 8.5 pt in print; code 8 pt in print.
- **Generated reference list:** titled "Normative References" and "Informative References", as in clause 2 of the published parts (Bikeshed writes "Non-Normative References"; the build renames it, the anchor `#informative` stays).
- **Diagrams:** Mermaid is a file next to the page (`mermaid-10.9.3.min.js`, copied by the build only where a page has a diagram). Pages and PDFs need no network.
- **No formula script:** MathJax is gone. No part contains formulas, and it could mistake `$Number$` for one.

## Style rules

| Element | Rule |
|---|---|
| Table and figure numbers | Counted 1, 2, 3 or by clause (Table 6-1), whichever the published version uses. Set with `numbering` in `parts.yaml` |
| Wide tables | Up to six columns fit an A4 page in portrait. Long identifiers and links in a cell should be in `<code>` or link markup: those may break anywhere, plain words do not. Tables with seven or more columns go on landscape pages automatically |
| Figures | `<figure>` with a `<figcaption>` below. The number is added automatically; never type "Figure 3" |
| Tables | `<table class="data">` with a `<caption>` above. The number is added automatically. Every table has a caption |
| References to figures, tables and clauses | Always a link to the anchor, never a typed number |
| Notes and examples | `Note:` and `<div class="example">`; no hand-made boxes |
| Requirement words | `shall`, `should`, `may` and so on in plain type, as in the published PDFs. The markup stays in the source so that tools can count them. Highlighting is avoided because the markup is incomplete, and a word without it would look like a weaker requirement |
| Terms | Defined once with `<dfn>` in the definitions clause, and linked from there on |
| MPD names | Elements bold (`<b>Period</b>`), attributes as code (`@id`) |
| References | One shared list for all parts. One key per document, for example always `MPEGDASH`. Dated references for requirements |
| Order of clauses | Scope, References, Definitions, technical clauses, annexes, Change History last |

## Structure of a part

1. Shared front matter without a clause number: Intellectual Property Rights, Foreword, Modal Verbs. It comes from `specs/_boilerplate/`; do not copy it into a part.
2. Clause 1 Scope, clause 2 References, clause 3 Terms, symbols and abbreviations.
3. Technical clauses, annexes, Change History.

For a part with a published version, the published clause numbers win over this order, so that references from other documents stay correct. A new clause goes to the end or into a new annex. Never insert one in the middle without a decision of the Working Group.

## Still to do in the sources

One part at a time:

- Shared reference list. 62 keys are in use. Eight occur in several parts, and five of these differ between parts: `MPEGDASH`, `DASHIF-IDENTIFIERS`, `DASHIF-CODECS`, `DASHIF-TIMING`, `SCTE214-1`.
- Tables without a caption in Part 13 (six).
- Images of all parts go into one output folder, so equal file names would overwrite each other. The build stops if that happens. The address scheme in [architecture.md](architecture.md) solves this with one folder per part.

- Clause order (findings of campaign 10, `docs/editor-candidate/c10/publication-review.md`): Part 4 has Change History as clause 5 between two clauses both called "Live Services"; Part 12 has no References clause; Parts 2, 3 and 11 have "Open Issues and Work Items" as a numbered clause; Part 13, a companion, has no Scope, References or Terms clause.
- Paths of the authoring workspace (`rag/...`) in the visible text of Parts 4, 12 and 13. A release of these parts stops until they are gone.

## HTML and PDF from one source

There is one source and one build. `build_all.py --template` turns the Bikeshed source into the HTML page; `make_pdf.py` prints exactly that page with Chrome (after turning links to other parts into permanent addresses and adding page numbers to the contents list). It reads nothing else, so HTML and PDF cannot come from different sources. `check_pdf.py`, which `make_pdf.py` runs after each PDF and `build.yml` runs over the whole build, fails unless the PDF shows the same title, identity line, version, status and date as the page, and the "not a DASH-IF publication" mark exactly when the page has it.

## Known limits

- Tall flow charts have small text in print and on phones. Redrawing them left to right would help.
- `make_pdf.py` was tested on Windows with Chrome, not on Linux. Landscape pages for wide tables need Chrome 85 or later (CSS named pages).
- The generated reference lists repeat clause 2 (publication-review PR-12): the duplication remains; only the title was aligned.
- Mermaid's browser build bundles libraries with their own licences; see `publication/template/vendor/README.md`.
