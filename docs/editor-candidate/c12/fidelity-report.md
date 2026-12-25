# Campaign 12: stream "fidelity" report (WP4)

Branch `campaign12/fidelity` from ca01af5. Scope: instruction sections 4 B3 FR-05, 5 (Block C) and 6 D3
(FR-09). Nothing was pushed; no PR, issue or comment was made on GitHub (read-only `gh` only).

## 1. What changed

### Integration side (`campaign12/fidelity`)

| Commit | Change |
|---|---|
| cd70464 | **FR-05.** Part 7 web edition: the added "Document Status" subclause of Annex A is removed; Annex A is "Annex A (informative): Change History", as in the published 5.1.0. `publication/anchors/moved.yaml`: `annex` and `document-status` lead to `change-history`. Open topics kept in `docs/governance/part07-work-items.md` |
| 268b412 | **FR-09.** `compare_published.py` rerun for Parts 1, 5, 6, 7, 8, 9, 10 on the `--template` build of this branch; tool outputs committed (`docs/reconciliation/partNN/*.csv`; Part 6 unchanged); counts in the READMEs and `differences.md` updated (R002 now identical everywhere; Part 7 Annex A rows) |
| 01dc974 | `docs/editor-candidate/c12/historical-web-edition-fidelity.md`, `technical-corrections.md`, `maintenance-pr-drafts.md` |
| (this commit) | This report |

### Maintenance line (not pushed)

| Branch | Old head | New head | Change |
|---|---|---|---|
| `maintenance/part01-5.0.1-candidate` | 583a49b | **d27ed56** | 5.0.1-draft.2: approval recorded; draft marks; 19 rows unchanged; Annex Y/Z point recorded |
| `maintenance/part05-5.0.1-candidate` | e52aac2 | **c9ffb72** | 5.0.1-draft.2: E-P5-1 (BaseURL, "M" kept) and E-P5-6/E-P5-7 (ad/slate, ad/main) verified present; `Latency@target` "O" recorded for the next technical revision only (ENH-P5-11); draft marks |
| `maintenance/part06-5.1.1-candidate` | 5f6969d | **546b3d3** | 5.1.1-draft.2: date of 5.1.0 = 2025-12-08 in `parts.yaml` (row E-P6-22; defect 14, ENH-P6-4 resolved); draft marks |
| `maintenance/part07-5.1.1-candidate` | 57239b1 | **9373af5** | 5.1.1-draft.3: HDR references (E-P7-d1.6 dynamic metadata signalling clause; d1.9/d1.10 source metadata clause) and E-P7-1 (non-CMAF, "should" kept) verified; FR-05 applied to the candidate too; draft marks |
| `maintenance/part10-5.0.1-candidate` | 62f2fa5 | **2506c7f** | 5.0.1-draft.2: approval recorded; Q3 kept out; draft marks |
| `maintenance/part10-technical-contenttype` (new, from 2506c7f) | – | **39e7ca7** | Q3 alternative A: 9.2.5 item 5 and Examples 9-1, 9-2 `contentType="application"`; label `5.x-tc-draft.1`; change list `docs/editor-candidate/c12/part10-technical-contenttype.md` |

All 105 approved editorial rows are kept (Part 1 19, Part 5 18, Part 6 21, Part 7 13, Part 10 34). One
catalogue row was added (E-P6-22, Part 6 date), as confirmed by the editor.

**Draft marks (finding).** On the 87e50e9 template, every candidate (also the Campaign 11 candidate
PDFs in the assets) built as the "Unconfirmed Web Edition" of the published version, with the published
version number and no candidate mark; only the non-template build showed the Document Status line, on the
cover only. Fixed on each maintenance branch by setting `Revision` to the candidate version and the
catalogue status of that part to Working Draft. Result: the version and the draft sentence on the cover,
in the title and in the running header of **every** page (Part 1 25/25, Part 5 47/47, Part 6 33/33,
Part 7 17/17, Part 10 21/21, Part 10 technical 21/21 pages). The integration template has a `version`
field for this; the coordinator should use that when the maintenance line meets the integration line.

## 2. FR-09 result

Full record: `historical-web-edition-fidelity.md`. Every reported difference (requirements, additions,
clauses, captions, plus a word-by-word diff of every clause: 109 places) was classified. **No normative
difference** in any part. Drafting-only text: Part 7 Document Status (removed); Part 1 Annexes Y and Z
(not removed, needs the editor).

| Part | Verdict |
|---|---|
| 1 | Not yet: PDF-only first release (Annexes Y and Z are not in 5.0.0; H-1) |
| 5, 7, 8, 9, 10 | Web edition can be confirmed once H-1 is applied |
| 6 | Web edition can be confirmed once H-1 and H-2 are applied |

Integrity: all 10 catalogue versions match the local published PDFs byte for byte (this branch, 87e50e9,
all six maintenance branches); `SHA256SUMS` of the PDF folder OK; no PDF is in Git. Identifier lines,
designations, page-2 notice and IPR addresses match the PDFs.

## 3. FR-05: issues #111 to #117 (read-only)

All seven are open: #111 clause references, #112 Role scheme values, #113 empty Terms/Symbols, #114
"IOP V5.0.0", #115 (Part 1) description of Part 7, #116 citation numbers, #117 `@schemIdUri` and codec
link. None covers the topics of the removed Document Status table. VVC is #45 (open; #64 closed
duplicate), Dolby Vision #47 (open; #66 closed duplicate). **AV1 has no issue.**

## 4. Gates

`gates.sh` on `campaign12/fidelity` (outdir `scratchpad/c12/gates-fidelity`), run on the tree of 01dc974:
**15 of 15 rc=0** (section 7). `check_anchors.py` on the gates preview: 588 anchors kept. Maintenance branches: strict and `--template` builds of the changed part without warnings,
PDF built, `check_links.py`, `tests/test_release_gate.py`, `tests/test_workflows.py` rc=0 on each; also
`tests/run_mpd_tests.py` on the technical branch. `check_anchors.py` on the FR-05 build: 588 anchors kept.

## 5. Handoffs

1. **Publication stream, H-1:** covers of the seven web editions print the new series name and catalogue
   title; D1 requires the historical ones ("DASH-IF Interoperability Points;", "Part 5: Ad Insertion in
   DASH", "Part 6: Content Protection"). Proposed: per-version `series`/`title` in the `published`
   entries of `parts.yaml`, used by the web-edition cover. Exact strings in the fidelity record, section 1.
2. **Publication stream, H-2:** `parts.yaml` Part 6 `published.date` 2025-12-09 → 2025-12-08 on the
   integration line (done on the maintenance branch).
3. **Coordinator:** push the six maintenance branches and open draft PRs as in `maintenance-pr-drafts.md`
   (five against `tstockhammer-rag-workflow`; the technical one stacked on the Part 10 candidate).
4. **Coordinator / Part 11 and Part 12 streams:** Q3 on the integration line (Part 11
   `#specific-metadata-tracks`, Part 12 `@contentType` checks, MPEG package item) is not in this stream.
5. **Coordinator:** the Campaign 11 candidate PDFs in `_assets/iopv5/campaign11/errata-review/` carry no
   draft mark; use the Campaign 12 ones in `_assets/iopv5/campaign12/fidelity/candidates/`.

## 6. Needs the editor

1. **Part 1 Annexes Y and Z** in the 5.0.0 web edition and in the 5.0.1 candidate: not in the published
   5.0.0. Interim treatment: not removed (all parts link to Annex Z; the Part 1 development candidate
   rewrites it); Part 1 verdict "not yet: PDF-only". Choose: move them to the development candidate only,
   or keep them and release Part 1 PDF-only first.
2. **Part 10 technical correction version:** 5.0.1 or 5.1.0. Recommendation **5.1.0** (architecture.md:
   PATCH editorial, MINOR technical). Also: add the optional informative client note or not.
3. **Part 7 R020/R021:** the web edition prints `@schemeIdUri` where the PDF has `@schemIdUri` (recorded
   correction, #117). Interim: kept as an editorial correction. Strict alternative: restore the PDF
   spelling in the web edition and carry the fix as a 5.1.1 erratum row.
4. **AV1** topic of the removed Part 7 table has no issue; file one if the topic is kept.

V-numbers used: **V-35** (ISO/IEC 23009-1 normative clause on `@contentType` values; schema evidence only;
listed in `technical-corrections.md`). V-36 to V-39 unused.

## 7. Gate results

workflows, release_gate, restore, links, inventory_check, inventory_tests, part02_inventory, build,
build_template, mpd, poc, schema, mcp, part12_catalogue, part13_inventory: all rc=0.

## 8. Evidence (local, outside Git)

`_assets/iopv5/campaign12/fidelity/` with `SHA256SUMS` (52 files, verified): `candidates/` (the six
candidate PDFs and template HTML builds), `fr09/` (fresh tool outputs, word-by-word diffs per part, PDF
integrity check, the helper scripts). Disk free at the end: about 28 GiB.
