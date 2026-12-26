# Historical web editions: publication-fidelity gate (FR-09)

Campaign 12, stream "fidelity" (WP4), branch `campaign12/fidelity`. Editor decisions FR-05 and D3.
Scope: the seven published parts that are reproduced as web editions: Parts 1, 5, 6, 7, 8, 9 and 10.
`publication/parts.yaml` statuses are not changed here (they belong to the publication stream); this
document gives the verdicts.

## 1. Verdicts

**Update after editor decision D3 (Campaign 12 supplement, branch `campaign12/final-d34`).** Annexes Y and Z are
removed from the web edition of Part 1 5.0.0 and kept in the next technical edition. FR-09 rerun for Part 1
(`compare_published.py` and the word diff of `fidelity/fr09/scripts/worddiff.py` on the template build): 41 of 41
clauses with the published numbers, 46 of 46 modal sentences identical, `additions.csv` empty, no clause that the PDF
lacks, the word diff has the same six presentation-only places as before (IPR disclaimer sub-heading, figure labels
of 5.1 and 5.3, captions of 5.2 and Annex X, typed table number of Annex A); cover series, title, identity line and
designation as in the PDF (H-1 done). Verdict for Part 1: **web edition can be confirmed** by its editor. The first
release nevertheless stays PDF-only for Part 1 unless the editor decides otherwise (D3: "may remain PDF-only for
Part 1 until its historical HTML reproduction passes fidelity verification"); confirming it before the first release
is now possible. The table below is the verdict before D3.

| Part | Published version reproduced | Verdict | Reasons |
|---|---|---|---|
| 1 | 5.0.0 (2022-06-23) | **Not yet: PDF-only first release** | Content of clauses 1 to 7, Annex A and Annex X matches (46 of 46 modal sentences identical). But the web edition adds **Annex Y (DASH-IF Registries) and Annex Z (Document Status)**, about 1,700 words of informative text that the published PDF does not contain (section 4.1). Also H-1 (historical cover title) |
| 5 | 5.0.0 (2021-11-29) | **Web edition can be confirmed**, once H-1 is applied | Normative content matches; 265 of 268 modal sentences identical, the 3 others are presentation or tool artefacts; no added text. Cover shows "Ad Insertion and Content Replacement", the PDF "Ad Insertion in DASH" (H-1) |
| 6 | 5.1.0 | **Web edition can be confirmed**, once H-1 and H-2 are applied | 152 of 152 identical; no added text. Cover title "Content Protection and Security", PDF "Content Protection" (H-1). Published date shown as 9 December 2025; the document's change history and the editor say 2025-12-08 (H-2) |
| 7 | 5.1.0 (2026-11-24) | **Web edition can be confirmed**, once H-1 is applied | FR-05 done: the added "Document Status" subclause is removed (cd70464). 69 of 73 identical; the 4 others are a recorded spelling correction of an attribute name (#117) and PDF line breaks. Point for the editor: the reproduction prints `@schemeIdUri` where the PDF has `@schemIdUri` (section 4.3) |
| 8 | 5.1.0 (2024-03-12) | **Web edition can be confirmed**, once H-1 is applied | 136 of 137 identical, the other is a PDF line break; no added text. H-1: series line only (title "Audio" is the same) |
| 9 | 5.0.0 (2022-01-04) | **Web edition can be confirmed**, once H-1 is applied | 36 of 36 identical; no added text. H-1: series line only |
| 10 | 5.0.0 (2023-01-26) | **Web edition can be confirmed**, once H-1 is applied | 129 of 131 identical, the 2 others are captions with a typed number; no added text. H-1: series line only |

"Can be confirmed" means: this review found no normative difference and no drafting-only text, and the
remaining differences are documented as presentation-only. The status "Published" in HTML still needs the
editor's own confirmation (`docs/reconciliation/README.md`, last line); it is not given by this review.

If H-1 is not applied before the first release, all seven parts should go out as PDF-only first
releases (D3: "prepare the original PDF-only publication and record the missing HTML version"), because
the covers would not carry the historical title and series name (D1).

### Handoffs that the verdicts depend on (publication stream)

- **H-1: historical title and series name on the covers of web editions.** D1: "Preserve historical titles
  and series names when reproducing existing published editions." The template prints the new series name
  "DASH-IF Interoperability Guidelines, Version 5" (`publication/tools/template.py`, `iop-series`) and the
  catalogue title (`parts.yaml` `title`) on every web edition. The PDFs print (page 1):

  | Part | Series line of the PDF | Title of the PDF | Catalogue title now shown |
  |---|---|---|---|
  | 1 | DASH-IF Interoperability Points; | Part 1: Overview, Architecture and Interfaces | same |
  | 5 | DASH-IF Interoperability Points; | Part 5: Ad Insertion in DASH | Ad Insertion and Content Replacement |
  | 6 | DASH-IF Interoperability Points; | Part 6: Content Protection | Content Protection and Security |
  | 7 | DASH-IF Interoperability Points; | Part 7: Video | same |
  | 8 | DASH-IF Interoperability Points; | Part 8: Audio | same |
  | 9 | DASH-IF Interoperability Points; | Part 9: Text | same |
  | 10 | DASH-IF Interoperability Points; | Part 10: Events and Timed Metadata | same |

  Proposed: a per-version `series` and `title` in the `published` entries of `parts.yaml`, used by the
  cover of a web edition of that version (as `ipr` and `designation` already are). This is a template and
  catalogue change, not a text change; it was not made here, to avoid a conflict with the publication
  stream. `docs/publication/architecture.md` lists the point as open items 5 and 6; D1 now settles it.
- **H-2: Part 6 published date.** `parts.yaml` has `date: 2025-12-09` for 5.1.0; the editor confirmed
  2025-12-08 (Block C), the date in Annex B of the document. Applied on the maintenance branch
  (`maintenance/part06-5.1.1-candidate`, row E-P6-22); on the integration line it is the publication
  stream's catalogue.

## 2. Inputs and integrity

| Check | Result |
|---|---|
| Published PDFs | `_assets/iopv5/published-pdfs/`, 11 files; `sha256sum -c SHA256SUMS`: all OK |
| Byte identity with the catalogue | All 10 versions in `publication/parts.yaml` (latest and earlier) match a local PDF byte for byte, on this branch, on 87e50e9 and on the six maintenance branches |
| Published PDFs in the repository | None (they are not in Git; the template links to their addresses) |
| Build compared | `build_all.py --part <folder> --template --die-on warning` of this branch after FR-05, one part at a time; all rc=0 |
| Tool | `tools/reconciliation/compare_published.py` (run with a Python that has PyMuPDF; the project venv has none) |
| Records | Regenerated with the tool into `docs/reconciliation/partNN/` (commit 268b412); Part 6 unchanged |

## 3. Method

1. `compare_published.py` on each part: clauses, modal sentences (published and draft side), captions.
   The fresh outputs were compared with the committed ones before they were replaced.
2. Every "changed" or "missing" row and every row of `additions.csv` was read against the PDF text.
3. Because the tool compares only sentences with a modal verb, a second script compared **all words of
   every clause** (published clause against the matched web clause) and listed every insertion, deletion
   and replacement (109 places in seven parts). Every place was classified (section 5).
4. The headings of each web edition were compared with the published clause list, to find added clauses.
5. The built text of each web edition was searched for Issue boxes, TODO, TBD, FIXME, XXX, "to be
   verified", "reconciliation", "backfill", "Editor's note", "work item" and "open issue": no hit except
   the published modal-verbs wording ("ETSI Drafting Rules") and, in Part 1, Annex Z.
6. Covers: series line, title, identifier line, designation, notice, IPR address and dates of the web
   editions against page 1 and 2 of each PDF.

Figures and tables were compared by eye in Campaigns 10 and 11 (part READMEs); this review did not repeat
that, except for Part 7 Annex A.

## 4. Findings

### 4.1 Part 1: Annexes Y and Z are not in the published version

The web edition of 5.0.0 contains Annex Y "DASH-IF Registries" (Y.1 to Y.4.3) and Annex Z "Document
Status" (Z.1 to Z.5.5). They come from the earlier draft and are recorded in
`docs/reconciliation/part01/differences.md` as "New informative text" (rows 13 and 14); their six
process sentences are the 6 rows of `additions.csv`. They are not drafting notes, but they are not part
of the published 5.0.0 either, so the web edition is not a reproduction of 5.0.0 while they are in it.

Every other part links to `part01-overview.html#document-status` (Annex Z) from its Document Status line,
and the Part 1 development candidate `campaign11/part01-next` (5.1.0-draft.1) rewrites Annex Z for the
permanent publication (D6). Removing the annexes is therefore not a mechanical FR-05-type change; it is
**not done here** ("Needs the editor", fidelity report). Options: move Annexes Y and Z to the Part 1
development candidate only and keep the 5.0.0 web edition to the PDF (anchors redirected through
`moved.yaml`); or keep them and release Part 1 PDF-only first. The maintenance candidate 5.0.1 has the
same two annexes.

### 4.2 Part 7: FR-05 done

The web edition had "Annex A (informative)" with two subclauses, an added "Document Status" (a sentence on
the Google Docs origin, the table "Part 7 open issues and topics to progress": VVC and AV1, Dolby Vision,
and links to the issue tracker) and "Change History". The PDF has only "Annex A (informative): Change
History". Since cd70464 the web edition has the published heading and only the change history; the anchors
`annex` and `document-status` lead to `change-history` (`publication/anchors/moved.yaml`;
`check_anchors.py`: 588 anchors of the latest published versions kept). The open topics are recorded in
`docs/governance/part07-work-items.md`: VVC is issue #45, Dolby Vision #47, AV1 has no issue. Issues #111
to #117 (all open) are the editorial points of the published text and do not cover these topics.

### 4.3 Part 7: corrected spelling inside two requirement sentences

R020 and R021 (5.3): the PDF prints `@schemIdUri` (and "IOPS Only"); the web edition prints
`@schemeIdUri` ("IOPs only"). Recorded in `docs/reconciliation/part07/differences.md` as "Correction,
#117". `@schemIdUri` does not exist in MPEG-DASH, so the requirement means the same; it is classed
here as an editorial correction, not a normative difference, as the reconciliation rules allow listed
spelling corrections (`docs/reconciliation/README.md`, rule 4). The editor may prefer the strict reading
(errors stay as published, rule 5); then the two words go back to the PDF spelling in the web edition and
the correction moves to 5.1.1 as an erratum row. No other part corrects a word inside a requirement
sentence.

### 4.4 No normative difference found

No difference in a requirement, value, table cell or example was found in any part. All differences of
section 5 are presentation-only, tool artefacts, documented editorial corrections, or the Part 1 annexes.

## 5. Every reported difference, classified

Classes: **P** presentation-only (documented), **T** tool artefact (the text is the same), **E** documented
editorial correction, **D** drafting-only or added text, **N** normative difference.

### Part 1 (46 modal sentences: 46 identical)

| Where | Report | Class |
|---|---|---|
| additions.csv, 6 rows (Y.4.2, Z.3, Z.5.3, Z.5.4 twice, Z.5.5) | Sentences of Annexes Y and Z | D, section 4.1 |
| Word diff, IPR | Disclaimer text under the sub-heading "Disclaimer" | P (`docs/reconciliation/README.md`) |
| Word diff, 5.1, 5.3 | Labels inside the figures are text in the PDF; the web edition has the original drawings | P |
| Word diff, 5.2, Annex A, Annex X | Captions added; "Table 1" typed in the PDF | P (differences rows 5 to 7) |

### Part 5 (268: 265 identical, 3 changed)

| Where | Report | Class |
|---|---|---|
| R164 and its additions row | PDF cell breaks "da shif", "201 9" | T (differences R164) |
| R185 | Caption "Figure 6" typed in the PDF | P (differences R185) |
| R233 | List mark "ii." of the PDF joined to the sentence | T (differences R233) |
| Word diff, 4.2, 5.1.4, 5.2, 5.4, 5.6.5, 5.7.1 | Figure labels | P |
| Word diff, Tables 1 to 5 | Typed table numbers; column headings of the long tables | P / T |
| Word diff, Tables 2, 4, 5 (9 places) | Cells "0" and "1" of the Use column: the tool drops a line with one digit as a page number; the cells are in the PDF and in the web edition | T |
| Word diff, 5.4, 5.6.5, 5.7.3, 5.7.4 | PDF hyphenation ("presentationT imeOffset"), list marks "ii." to "vi." | T |
| Word diff, 4.3 | "Error! Reference source not found" kept as published (spacing only) | T |

### Part 6 (152: 152 identical)

| Where | Report | Class |
|---|---|---|
| Word diff, 4.1, 4.2, 9.4, 10 | Figure labels and typed figure numbers | P |
| Word diff, 7.3 (8 places) | Other line breaks inside Base64 `cenc:pssh` values of the examples | P (differences row 7) |
| clauses.csv, 11.7 | The tool does not see the heading "11.7 Examples" in the PDF; the clause is there | T |
| Word diff, Annex B | Caption of the change history | P |

### Part 7 (73: 69 identical, 4 changed)

| Where | Report | Class |
|---|---|---|
| R020, R021 and their additions rows | `@schemIdUri` and "IOPS Only" corrected; citation "[2]" shown by name | E, section 4.3 |
| R024, R026 and their additions rows | PDF breaks the URN "VideoFramePa ckingType" | T (differences R024, R026) |
| additions.csv, 5.4.1 "If N views ..." | The tool joins a table cell to the sentence | T |
| Word diff, 5.3, 5.4.1 | Table heading rows: present in the HTML, the tool reads them out of order | T |
| Word diff, 5.4.1 | "5.2.6" and "5.4.8" in one cell with a line break; the tool joins them | T |
| Word diff, 6.3.2 | "Note that Media Capabilities API ..." rendered as a Bikeshed note "Note: ..." | P (recorded in differences.md, Campaign 12) |
| Word diff, Annex A | Template row "&lt;Month year&gt; &lt;#&gt; ..." of the PDF left out; caption added | P (recorded in differences.md, Campaign 12) |
| Word diff, Tables 1 to 6 | Typed table numbers | P |
| figures.csv, Tables 4 and 5 "check" | PDF caption text broken up; checked by eye in Campaign 10 | T |
| Before FR-05: additions.csv "The following topics may be progressed ..." | Document Status subclause | D, removed (cd70464) |

### Part 8 (137: 136 identical, 1 changed)

| Where | Report | Class |
|---|---|---|
| R076 and its additions row | PDF breaks "20 12"; citation numbers shown by name | T (differences R076) |
| Word diff, Tables 4-1 to 5-10 | Typed table numbers | P |
| Word diff, 5.3.5, 5.4.2 | PDF hyphenation in table cells | T |
| Word diff, Annex A | "AC-4": the digit on its own line is dropped by the tool | T |

### Part 9 (36: 36 identical)

| Where | Report | Class |
|---|---|---|
| Word diff, 4, 5.1.1, 5.1.2.1, Annex A | Typed table numbers; caption of the change history | P |

### Part 10 (131: 129 identical, 2 changed)

| Where | Report | Class |
|---|---|---|
| R015, R072 | Captions with typed numbers "Table 6-1", "Table 7- 1" | P (differences row 1) |
| Word diff, 6.1, 7.1, 9.2.5, 9.2.6, 10 | Typed table and example numbers | P |
| clauses.csv, "same number 26" | 37 clause numbers are pictures in the PDF; numbers and titles were read from the page images in Campaign 10 | T (README) |

## 6. Version identity and legal notices

| Item | Result |
|---|---|
| Identifier line | Same as the PDF for all seven: "DASH-IF IOP-N V5.x.y (yyyy-mm)" |
| Designation | "TECHNICAL SPECIFICATION" for Parts 1, 5, 6, 7, 8 and 9 as in the PDFs; none for Part 10, whose PDF has none |
| Page-2 notice | DASH Industry Forum address, e-mail and "Important notice", word for word (`specs/_boilerplate/cover-notice.html`) |
| IPR policy address | The address printed in each PDF (`legal.ipr_address: published`): R002 identical in all seven |
| IPR text, foreword, modal verbs | Published wording (Campaign 11 FR-08; identical sentences) |
| Change histories | Kept as published; Part 7 template row left out (P) |
| Version and date on the cover | 5.0.0, 5.1.0 as published; dates from `parts.yaml`: Part 6 shows 9 December 2025, see H-2 |
| Series name and title | Not preserved, see H-1 |
| Status | "Unconfirmed Web Edition", with the sentence that the PDF is the specification, on all seven (not changed here) |

## 7. Supplementary HTML after a PDF-only release (D3)

Not assessed in detail by this stream (publication stream). Observation from the release tools:
`assemble_site.py` stops a release that puts "a web edition of a version that so far had only its PDF"
into an existing version folder (`docs/publication/architecture.md`, "Version archives"). Adding a
verified HTML edition later therefore needs the separately reviewed supplementary-artifact mechanism of D3;
the existing immutability protection must not be weakened for it.
