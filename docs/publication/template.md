# Publication template and style rules (proposal)

## Try it

From `rag-authoring-starter/`, in the project environment:

```bash
python tools/publication/build_all.py --template --die-on warning --out ../dist
python tools/publication/make_pdf.py ../dist/part04-live-low-latency.html
```

Without `--template` the build is the same as before. With it, the parts marked `template: true` in `publication/parts.yaml` use the new layout, and `index.html` becomes the new home page.

| File | Purpose |
|---|---|
| `publication/parts.yaml` | The list of documents: titles, status, published versions |
| `publication/template/iop.css` | Layout for screen, phone and print |
| `tools/publication/template.py` | Makes the cover, navigation and home page |
| `tools/publication/make_pdf.py` | Makes the PDF with Chrome, with page numbers in the contents list |

The template does not change any file in `specs/`.

## What the template does

- **Cover:** document number, version and date, title, status with one sentence on what it means, latest published version, editors, feedback links.
- **Navigation:** home, previous part, next part, list of all parts.
- **Front matter:** Intellectual Property Rights and Modal Verbs have no clause number, as in the published PDFs. Scope is therefore clause 1. In the current layout Scope is clause 2, so every clause number drops by one.
- **PDF:** A4 cover page, contents list with page numbers, bookmarks, running header with document number, version, status and date.
- **No formula script:** MathJax is gone. No part contains formulas, and it could mistake `$Number$` for one.

## Style rules

| Element | Rule |
|---|---|
| Figures | `<figure>` with a `<figcaption>` below. The number is added automatically; never type "Figure 3" |
| Tables | `<table class="data">` with a `<caption>` above. The number is added automatically. Every table has a caption |
| References to figures, tables and clauses | Always a link to the anchor, never a typed number |
| Notes and examples | `Note:` and `<div class="example">`; no hand-made boxes |
| Requirement words | `shall`, `should`, `may` and so on in plain type, as in the published PDFs. The markup stays in the source so that tools can count them. Highlighting is avoided because the markup is incomplete, and a word without it would look like a weaker requirement |
| Terms | Defined once with `<dfn>` in the definitions clause, and linked from there on |
| MPD names | Elements bold (`<b>Period</b>`), attributes as code (`@id`) |
| References | One shared list for all parts. One key per document, for example always `MPEGDASH`. Dated references for requirements |
| Order of clauses | Scope, References, Definitions, technical clauses, annexes, Change History last |

## Not part of the prototype

These need changes in the specification sources, one part at a time:

- Shared reference list. 62 keys are in use. Eight occur in several parts, and five of these differ between parts: `MPEGDASH`, `DASHIF-IDENTIFIERS`, `DASHIF-CODECS`, `DASHIF-TIMING`, `SCTE214-1`.
- Captions: seven typed figure numbers in Part 5; tables without a caption in Part 6 (one) and Part 13 (six).
- Part 4: Change History is in the middle of the document, and two clauses are called "Live Services".
- Part 1, clause 3: asterisks are visible around some requirement words.
- Images of all parts go into one output folder, so equal file names would overwrite each other. The address scheme in [architecture.md](architecture.md) solves this with one folder per part.

## Known limits

- The logo comes from dashif.org and Mermaid 10.9.3 from a public server (CDN). Offline, both are missing. Before the first release, both should be stored in the repository.
- Tall flow charts have small text in print and on phones. Redrawing them left to right would help.
- `make_pdf.py` was tested on Windows with Chrome, not on Linux.
