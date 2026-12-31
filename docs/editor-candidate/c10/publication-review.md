# Campaign 10: review of the HTML and PDF output of all 13 documents

Workstream F (publication), branch `campaign10/publication`, starting from 04e76b2.

**What was reviewed:**
- The template build (`build_all.py --template`) of all 13 documents.
- The PDFs made by `make_pdf.py`, both the campaign 9 preview of 04e76b2 and the new build.
- The home page.

**How:**
- Each PDF was rendered to images: the cover, the contents, pages from the middle and the last page of every document. More pages were rendered where a problem showed.
- The front matter was compared with the 11 published PDFs.
- The shared IPR, foreword and modal-verb text was compared word by word with every published PDF.
- Overflowing tables were measured in Chrome at the print width (170 mm).
- The visible text of every document was compared between 04e76b2 and the new build.

**Severity:**
- High: a reader cannot use the output, or the output is wrong.
- Medium: the output is misleading or inconsistent across documents.
- Low: a cosmetic or structural issue, or a decision that is pending.

## Summary

| Severity | Found | Fixed in this branch | Open: decision | Open: source change (other stream) | Open: template | Kept as published |
|---|---:|---:|---:|---:|---:|---:|
| High | 2 | 2 | 0 | 0 | 0 | 0 |
| Medium | 7 | 2 | 3 | 2 | 0 | 0 |
| Low | 14 | 0 | 5 | 3 | 3 | 3 |
| **Total** | **23** | **4** | **8** | **5** | **3** | **3** |

**The text did not change.**
- The visible text inside `<main>` is identical between 04e76b2 and the new build for all 13 documents: 31,234 lines, with 0 lines different.
- Only link targets changed: 2,140 links between parts, in Parts 1, 2, 3, 4 and 13.
- The normative content of the published parts is therefore unchanged. Only the cover, the running header and link targets differ.

**The shared front matter matches the published versions.**
- The IPR disclaimer, foreword and modal-verb text in `specs/_boilerplate/ipr.inc.md` match all 11 published PDFs word for word.
- There is one exception: the address of the IPR policy. The PDFs of Parts 1, 5, 7, 8, 9 and 10 print `http://dashif.org/`. The shared text uses `https://www.dashif.org/`, as Part 6 does (PR-15).

## Findings

| ID | Part | Severity | Finding | Evidence | Status |
|---|---|---|---|---|---|
| PR-01 | 7, 12, 13 | High | **PDFs are printed at reduced size.** Chrome scaled every page down because tables were wider than the page:<br>• Part 7 at 88 % (body text 8.8 pt);<br>• Part 12 at 78 % (7.8 pt);<br>• Part 13 at 68 %, with table text at 5.8 pt. | Measured on the campaign 9 PDFs. The overflowing tables are 1 in Part 7, 4 in Part 12 and 14 in Part 13. The cause is long URNs and links inside cells, plus 7 to 11 columns. | **Fixed:**<br>• `iop.css`: long identifiers and links inside cells may break, and tables with 7 or more columns print on landscape pages.<br>• `make_pdf.py` now stops when the pages are scaled.<br>All 13 PDFs now print at 100 %. Part 13 grew from 28 to 60 pages, Part 12 from 39 to 70. |
| PR-02 | 1, 2, 3, 4, 13 (and the canonical link of all 13) | High | **Links between parts are dead.** They point to `https://dashif.org/Guidelines/iop-v5/<folder>.html`, which does not exist. This affects 2,140 links in the HTML preview and in every PDF, and the canonical address of every page. | `grep` of the built pages. The address is written in the sources, which the template does not change. | **Fixed in the template build.** The sources keep the old form, and the build rewrites it:<br>• in the HTML, a link to the neighbouring file;<br>• on the site, the site address (as before);<br>• in a PDF, the permanent address `https://dashif.org/IOPv5/part-N/#clause`;<br>• the canonical address becomes `…/part-N/draft/`. |
| PR-03 | 1, 5 to 10 | Medium | **A web edition looked like a new version.** The cover identity read `DASH-IF IOP-1 V5.0.0 (2026-12-21)` and the Version row read "5.0.0, 21 December 2026". This suggests a version 5.0.0 dated December 2026. The running header showed the same. | Cover images of the campaign 9 PDFs. | **Fixed.** The identity line is now as on the published PDF, `DASH-IF IOP-1 V5.0.0 (2022-06)`. The Version row reads "5.0.0, published 23 June 2022. Web edition, last changed 21 December 2026". |
| PR-04 | 13 | Medium | **The companion's identity was ambiguous.** It read `DASH-IF IOP V0.3`, with no name. | Cover. | **Fixed:** it now reads `DASH-IF IOP Feature Inventory V0.3 (2026-12-24)`. |
| PR-05 | all | Medium | **The series name differs from the published one.** The published PDFs say "DASH-IF Interoperability Points; Part N: …". The template and the home page say "DASH-IF Interoperability Guidelines, Version 5". | Covers of the 11 published PDFs. | **Open: editor decision** (architecture.md decision 5). Not changed here. |
| PR-06 | 5, 6 | Medium | **Titles differ from the published titles.**<br>• Published: "Ad Insertion in DASH" and "Content Protection".<br>• Catalogue, `.bs` and the published Part 1: "Ad Insertion and Content Replacement" and "Content Protection and Security".<br>The web edition and the home page show the catalogue title next to the link to the PDF, which carries the other title. | Covers. `docs/reconciliation/part06/differences.md` row 10 records this as "Editorial, not changed here". | **Open: editor decision** (decision 6). Recommendation: a web edition carries the title of the version it reproduces, and the new title comes with the next version. |
| PR-07 | 4 | Medium | **The clause order breaks the structure rule.**<br>• Clause 5 is "Change History", placed between clause 4 "Live Services" and clause 6 "Live Services".<br>• Clause 2 is titled "Normative References" and has no informative list.<br>• Change History is not last. | Headings of the built page. | **Open: handoff to the Part 4 stream.** |
| PR-08 | 4, 12, 13 | Medium | **Readers see paths of the authoring workspace.** The visible text names `rag/...` paths:<br>• Part 4: 2 different paths, for example `rag/reports/reconcile-low-latency-r8-r9.md`;<br>• Part 12: 9, for example `rag/reports/part05-f0010-test-vector-inventory.md`;<br>• Part 13: 2, for example `rag/features/feature-inventory.yaml`.<br>Part 6 has two more, but in comments only. | `assemble_site.py` workspace check. | **Open: handoff to the Part 4, 12 and 13 owners.** A release of these parts now stops until the paths are gone. |
| PR-09 | 12 | Low | No References clause: clause 2 is "Terms and Definitions". Change History (clause 7) comes before Annex A. | Headings. | **Open: handoff to the Part 12 stream.** |
| PR-10 | 2, 3, 11 | Low | "Open Issues and Work Items" is a numbered clause (2: clause 14; 3: clause 5; 11: clause 5). Parts 2, 4 and 11 also have an Issues Index. | Headings. | Open. This is expected for drafts, but it must go before WG Review (part editors). |
| PR-11 | 13 | Low | The companion has no Scope, References or Terms clause. Clause 1 is "Introduction". | Headings. | **Open: WG decision** on the companion's status (it is listed as a companion in `parts.yaml`). |
| PR-12 | all | Low | **References appear twice, under different names.** References are listed in clause 2 and again in the generated, unnumbered list at the end. Bikeshed titles that list "Normative References" and "Non-Normative References", while clause 2 of the published parts says "Informative references". | Last pages of every PDF. | Open: template limit (`template.md`, Known limits). |
| PR-13 | all | Low | **Reference keys are inconsistent across parts.** For example, `[MPEGDASH]` is dated 2022 in Part 2 and undated in Part 8. Five keys differ between parts. | Reference lists. | Open: already planned (`template.md`, "Shared reference list"). |
| PR-14 | 1, 5 to 10 | Low | **Some cover elements of the published PDFs are not reproduced:**<br>• the designation "TECHNICAL SPECIFICATION";<br>• the postal address of DASH-IF;<br>• the "Important notice: The present document can be downloaded from http://www.dashif.org/guidelines".<br>The template shows the publisher and an e-mail address instead. | Page 2 of the published PDFs. | **Open: DASH-IF decision.** Should the web editions and new versions reproduce this published notice and designation? No text was invented. |
| PR-15 | 1, 5, 7, 8, 9, 10 | Low | The shared IPR text uses `https://www.dashif.org/`, while these published PDFs print `http://dashif.org/`. This is intentional and documented in the boilerplate file. | Word comparison. | **Open: DASH-IF legal confirmation** that the harmonised address is acceptable in the legal notice. |
| PR-16 | all | Low | **The `!Document Status` metadata lines are inconsistent.** There are eight wordings:<br>• Part 1 says "Working Draft 0.3" with `Revision` 5.0.0;<br>• Part 12 says "Editor's candidate 0.9";<br>• Parts 6 and 9 give no number.<br>They link to a Part 1 Annex Z address that does not exist. Only the old layout shows these lines. | `.bs` metadata. | Open. Proposal in architecture.md, "Status and version": remove them when the old layout is retired. Not changed here, to avoid conflicts with the streams that edit the parts. |
| PR-17 | all | Low | CI still builds and uploads the old layout (`dist`), which has the dead links and the inconsistent status lines. | `build.yml`. | **Open: editor decision.** Retire the old layout once the template is approved. |
| PR-18 | 2, 4, 5, 6 (diagrams) | Low | Mermaid is loaded from a CDN, so offline builds and PDFs made without a network have no flow charts. `make_pdf.py` detects this and fails. | `template.md`, Known limits. | Open (known). Vendor Mermaid before the first release. |
| PR-19 | 8 and others | Low | Because of the PR-01 fix, a code value in a narrow column can now break inside a token. Example: Part 8 Table 4-2, `@codecs` values such as `mha[1,2].mhm1`. | Page 10 of Part 8. | Open, cosmetic. The alternative was pages scaled down to 68 %. |
| PR-20 | 7 | Low | Annex A has no title: "Annex A (informative)". | As in the published 5.1.0 PDF. | Kept as published. |
| PR-21 | 5, 8, 10 | Low | The annex designation is capitalised as "(Informative)"; other parts write "(informative)". | As in the published PDFs. | Kept as published. |
| PR-22 | 1, 12 | Low | "Annex A:" has no designation (normative or informative). | Part 1: as published. Part 12: draft. | Part 1 kept as published. Part 12: handoff (with PR-09). |
| PR-23 | home page | Medium | The table of published specifications shows the catalogue titles. For Parts 5 and 6 these differ from the PDFs they link to. | Home page. | **Open:** follows decision 6 (PR-06). |

## What works and was checked

**Covers.** All 13 covers show the same elements:
- the series;
- the part number and title, or the companion name;
- the identity line and the status with its explanation;
- version, latest published version, other versions, editors, feedback, publisher and source commit.

**Contents.** All 13 PDFs have a contents list with page numbers. `make_pdf.py` checks that no page number has moved. The PDFs also have bookmarks.

**Running header.** The header shows the identity and the status on every page except the cover, and the page number is at the foot.

**Front matter.** The front matter (IPR, Foreword, Modal verbs) has no clause number, so Scope is clause 1, as in the published PDFs.

**Table and figure numbering.**
- Parts 8 and 10 number tables by clause (Table 4-1, Table 6-1), as published.
- The other parts number consecutively.

**Navigation.**
- The bar has home, previous part, next part, all parts, the PDF and the versions.
- The home page lists published specifications, drafts and companions separately.
- In the PDFs the navigation bar is hidden, and links to the home page or versions go to the permanent addresses.

**Links.** The links in the PDFs were checked in three documents:
- Part 3: 36 links to `https://dashif.org/IOPv5/part-2/#…`;
- Part 13: 2,031 links to Parts 2 to 12;
- Part 1: links to the version lists of the parts.
