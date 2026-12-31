# Converting and reconciling published parts

Rule: the latest published version of a part is the basis. A draft may differ from it only where a difference is listed here and marked as agreed or editorial.

## Files for each part

`docs/reconciliation/partNN/` contains:

| File | Content |
|---|---|
| `README.md` | Result in short, sources, what is open |
| `clauses.csv` | Every published clause and its counterpart in the draft |
| `requirements.csv` | Every published sentence with a modal verb: identical, changed or missing |
| `additions.csv` | Every sentence with a modal verb in the draft that the published version lacks |
| `figures.csv` | Figures and tables |
| `differences.md` | Every remaining difference, with class and reason |
| `defects.md` | Errors in the published text. They are recorded, not corrected |
| `proposals.md` | Text that was in the earlier draft but not in the published version, for the Working Group |

Which sources are agreed text and which are proposals: [`source-status.md`](source-status.md).

The four CSV files come from `tools/reconciliation/compare_published.py`; do not edit them by hand. The published PDFs are not in Git. `publication/parts.yaml` lists their addresses.

Classes in `differences.md`: **agreed change** (with the decision), **editorial**, **new proposal**, **lost by mistake**. A new proposal belongs in `proposals.md` and not in the specification text.

## Rules for the text

1. Take the words from the published PDF, sentence by sentence and in the same order. Do not shorten, improve or modernize. Do not take text from memory or from the earlier draft.
2. Keep `shall`, `should`, `may`, `can` and `must` exactly. Mark `shall`, `should` and `may` with `<span class=modal-keyword>…</span>`.
3. Keep clause order, clause titles and clause numbers. Numbers are generated, so check them in a build with `--template`; there they are the same as in the PDF. IPR text, modal verbs, executive summary and introduction have no number.
4. Allowed as editorial, without listing each case: a link instead of a typed clause, table or reference number; repaired line breaks and hyphens from the PDF; code formatting. Every other correction, even of a typing error, is listed in `differences.md`.
5. Errors stay in the text as published and go to `defects.md`: wrong references, contradictions, `Error! Reference source not found`, empty clauses.
6. Tables become `<table class="data"><caption>…</caption>`, complete, with all cells and notes. Do not type "Table 3:" in captions; the number is generated.
7. Figures: a diagram that can be redrawn exactly becomes Mermaid or SVG text; otherwise use the original image from the PDF. Each figure needs a caption and an alternative text. Compare the result with the PDF page by eye.
8. Code and XML examples are copied exactly and stay in `<xmp>` or `<pre>` blocks.
9. Keep existing anchors where a clause has the same subject. List removed anchors in `README.md`, so that they can be redirected.
10. References: every published reference becomes an entry in the `biblio` block, with the cited edition. Use the same normative or informative status (`[[!X]]` or `[[X]]`).
11. Text that exists only in the earlier draft goes to `proposals.md`, word for word, with its source where the draft names one. If a part was published first and then extended by agreed work, name the agreement.
12. Metadata in the `.bs` file: `Revision` and `!Document Status` name the published version the text follows, as in Part 7. The change history of the published version is kept.

## Checks

```text
python publication/tools/build_all.py --part partNN-name --die-on warning --template --out OUT
python publication/tools/build_all.py --part partNN-name --die-on warning --out OUT2
python publication/tools/check_links.py
python tools/reconciliation/compare_published.py PUBLISHED.pdf OUT/partNN-name.html docs/reconciliation/partNN
python tests/run_mpd_tests.py
```

**Address of the IPR policy.** The PDFs of Parts 1, 5, 7, 8, 9 and 10 print `http://dashif.org/`, the PDF of Part 6 prints `https://www.dashif.org/`. Since `legal.ipr_address: published` in `publication/parts.yaml`, each web edition of a published version prints the address of its own PDF, so line R002 of `requirements.csv` is identical in all seven parts (comparison of Campaign 12). Documents that are not a web edition of a published version print the address in `specs/_boilerplate/ipr.inc.md`.

**Structure.** The tool compares sentences, not the nesting of lists. On 2026-12-21 all lists were compared by their indent, and the printed numbers of all tables, figures and examples by a separate script.

In `clauses.csv`, "Intellectual Property Rights" always shows 0 %. Its text is there, but the web edition has it under the sub-heading "Disclaimer". This lowers the total share of words kept. The sentences are compared correctly.

Target: no `missing` line in `requirements.csv` and every `changed` line explained in `differences.md`. Then look at the pages in a browser next to the PDF. The tool compares words; numbers in tables, formulas and figures need a person.

A part is called "Published" in HTML only after its editor has confirmed this comparison.
