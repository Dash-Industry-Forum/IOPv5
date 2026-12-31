# Third-party files of the publication template

| File | What | Source | Licence |
|---|---|---|---|
| `mermaid-10.9.3.min.js` | Mermaid 10.9.3, the browser build (`dist/mermaid.min.js` of the npm package), unchanged | npm package `mermaid@10.9.3`; the package integrity `sha512-V80X1isSEvAewIL3xhmz/rVmc27CVljcsbWxkxlWJWY/1kQa4XOABqpDl2qQLGKzpKm6WbTfUEKImBlUfFYArw==` was checked against the npm registry | MIT, `mermaid-LICENSE.txt` |

The build copies the file next to every page with a diagram, so that the HTML pages and the PDFs draw the diagrams without a network. It replaces the download from a public server (CDN) that campaign 10 found (publication-review PR-18).

The browser build bundles libraries with their own licences (for example DOMPurify, d3, dagre, KaTeX), as listed in the package.json of the npm package. DASH-IF should confirm that the MIT notice together with this list is sufficient before the first release (`docs/publication/PUBLICATION-READINESS.md`).

`SHA256SUMS` holds the checksums; `tests/test_publication.py` checks them. To update: replace the file with the browser build of another version, change `template.MERMAID`, the table above and `SHA256SUMS`, and rebuild the parts with diagrams (today Parts 4 and 12).
