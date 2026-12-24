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

## Known limits

- Mermaid 10.9.3 comes from a public server (CDN), so flow charts are missing offline. It should be stored in the repository before the first release. The logo already is.
- Tall flow charts have small text in print and on phones. Redrawing them left to right would help.
- `make_pdf.py` was tested on Windows with Chrome, not on Linux. Landscape pages for wide tables need Chrome 85 or later (CSS named pages).
- The generated reference lists at the end are titled "Normative References" and "Non-Normative References" by Bikeshed, while clause 2 of the published parts says "Normative references" and "Informative references".
