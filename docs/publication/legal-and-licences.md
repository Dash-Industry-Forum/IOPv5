# Legal notices, cover elements and bundled software (editor decision D4)

Checked on 2026-12-25 against the sources on this branch, a template build of all parts and the published PDFs of the catalogue (text layer read with `pdftotext` and `pypdf`). Nothing here is a legal opinion: the items marked "DASH-IF confirms" need the confirmation of DASH-IF before the first release ([publication readiness](PUBLICATION-READINESS.md)).

## Legal text and cover

| Element | Source | Finding | Status |
|---|---|---|---|
| IPR and copyright notice | `specs/_boilerplate/ipr.inc.md`, taken from the DASH-IF-owned `DASH-IF-IOP` repository at a pinned commit | Same text in every part; names DASH-IF as copyright holder | Unchanged |
| IPR contact address | `ipr.inc.md` | The boilerplate names `https://www.dashif.org/`, as printed in Part 6; the published PDFs of Parts 1, 5 and 7–10 print `http://dashif.org/`. Reproductions of published PDFs are the PDFs themselves and are never rebuilt, so they keep their address | DASH-IF confirms the address for new versions |
| Cover notice ("Important notice", postal address) | `specs/_boilerplate/cover-notice.html` | Shown on every cover. The default variant is the historical one, so a new version (for example Part 7 5.1.1 in the rehearsal) shows the historical notice too | DASH-IF confirms which variant new versions carry (qualification 3 of decision B1) |
| Series line | `publication/parts.yaml` (`series:` per version), `template.series()` | New versions: "DASH-IF Interoperability Guidelines, Version 5". Reproductions of published versions: "DASH-IF Interoperability Points;" exactly as printed on their PDF covers | Settled (D1) |
| Title | `parts.yaml` (`title:` per version) | Reproductions keep their printed title, for example Part 5 "Ad Insertion in DASH", Part 6 "Content Protection" | Settled (D1) |
| Designation ("TECHNICAL SPECIFICATION") | `parts.yaml` (`designation:`) | Present where the published cover prints it; absent for Part 8 5.1.0 and Part 10 5.0.0, whose covers do not print it | Matches the PDFs |
| Date | `parts.yaml` (`date:`) | Part 6 5.1.0 is dated 2025-12-08 as printed | Settled (H-2) |
| Logo | `publication/template/dashif-logo.jpg` | DASH-IF's own logo | DASH-IF material |

## Bundled software and fonts

| Item | Where | Licence | Status |
|---|---|---|---|
| Bikeshed 8.0.3 (build tool, not shipped) | build environment | CC0-1.0 | No notice needed in the pages |
| Bikeshed's default stylesheet, inlined into each HTML page | built pages | CC0-1.0 (part of Bikeshed) | No notice needed. It defines a variable pointing to a W3C watermark image that no page uses (no page has the W3C status classes); built pages load nothing from the network |
| Mermaid 10.9.3 browser build | `publication/template/vendor/`, copied next to pages with diagrams | MIT (`mermaid-LICENSE.txt`); bundles DOMPurify, d3, dagre, KaTeX and others under their own licences ([vendor README](../../publication/template/vendor/README.md)) | DASH-IF confirms that the MIT notice with the list is sufficient |
| `iop.css`, `iop.js` | `publication/template/` | Written for this repository | DASH-IF material |
| Fonts in HTML | none bundled | System fonts only, by CSS family lists | No licence question |
| Fonts in PDFs | embedded subsets, chosen by the machine that prints | PDFs made locally embed subsets of Arial, Consolas, Segoe UI and Cambria Math, all with embedding permission "editable" (fsType 8). The release workflow prints on Ubuntu, where the fonts are free fonts (Liberation, DejaVu) | Check the font list of the first CI-made PDF (`pdffonts`) before approving the release |
