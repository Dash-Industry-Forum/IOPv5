# Campaign 10, workstream F (publication): report

- **Branch:** `campaign10/publication`, starting from 04e76b2.
- **State:** local commits only. Nothing was pushed, published or deployed, and no workflow was started.

## What changed

| Commit | Content |
|---|---|
| 611eff9 | Template and tools: PDFs at full size, working links between parts, identity of web editions, a check for workspace paths, the release rehearsal, and the prepared Timing Model forwarding |
| 2880dfd | Publication documents: target architecture, the transition from the RAG preview, and the release runbook |
| (this commit) | Review of the HTML and PDF output (`publication-review.md`) and this report |

### Template (`publication/template/iop.css`, `publication/tools/template.py`, `build_all.py`, `make_pdf.py`)

**Full-size PDFs.**
- Chrome had scaled every page of Part 7 to 88 %, Part 12 to 78 % and Part 13 to 68 %, because tables were wider than the page.
- Long identifiers and links inside table cells may now break. Tables with seven or more columns, and the heading just before them, print on landscape pages.
- `make_pdf.py` now fails when the pages are scaled down. CI runs it for all 13 documents.

**Links between parts.**
- The sources link to `https://dashif.org/Guidelines/iop-v5/<folder>.html`, which does not exist. This affects 2,140 links and the canonical address of all 13 documents.
- The template build now writes relative links in the HTML.
- In the PDFs these links go to `https://dashif.org/IOPv5/part-N/#clause`. The cover links to the home page and to the versions also go to permanent addresses.
- The canonical address is the permanent draft address. It is set with `--md-ED`, so no `.bs` file changes.
- The base address is defined once, as `site` in `publication/parts.yaml`.

**Identity of a web edition.**
- The identity line is now as on the published PDF, for example `DASH-IF IOP-7 V5.1.0 (2026-11)`. The Version row gives the published date and the date of the last change separately.
- Before, the cover showed `V5.0.0 (2026-12-21)`, as if version 5.0.0 were from December 2026.
- The companion is named `DASH-IF IOP Feature Inventory`.
- The template reads an optional catalogue field `version`, to be used once decision 2 is taken. No value is set.

**The text is unchanged.**
- The visible text inside `<main>` is identical to 04e76b2 for all 13 documents: 31,234 lines.
- The published parts differ only in the cover, the running header and link targets.
- The shared IPR, foreword and modal-verb text matches all 11 published PDFs word for word. The one exception is the documented address of the IPR policy.

### Separation from the RAG system

- `assemble_site.py` fails a release if a released page shows a `rag/` path, and lists such pages in a preview.
- Parts 4, 12 and 13 still show such paths (2, 9 and 2 different paths), so they cannot be released yet. This is a handoff to those parts; see below.

### Release and rollback

- `publication/tools/release_dry_run.py` rehearses a release locally:
  - it simulates the approvals for the named documents and makes the same decision as `check_approvals.py`;
  - it builds the documents and their PDFs, checks the published PDFs against their checksums, and assembles the site;
  - it checks that no unreleased document is on the site and that no link is broken;
  - it writes `SHA256SUMS` and makes a rollback point with `restore_site.py`, then unpacks it and compares every file.
- `build.yml` now runs the rehearsal for Parts 7 and 2 on every pull request (without PDFs).
- `docs/publication/release-checklist.md` now contains:
  - the meaning of each approval;
  - a step-by-step runbook for a new version of a part, with variants;
  - the live check against the checksum list;
  - the criteria for a rollback.

### Prepared, not in effect: forwarding of the Timing Model

- `publication/redirects/timing-model.yaml` maps all 59 anchors of `Guidelines-TimingModel` (commit 6202416) to Part 2 or Part 4, following the clause table in `timing-model-migration.md`.
- `publication/tools/make_redirect.py` makes the forwarding page, and `--check` verifies the targets against a build.
- `tests/test_redirects.py`, which runs in CI, fails if a target anchor disappears.
- The page would be deployed by the Timing Model repository, after the deprecation notice and a separate approval.

### Documents

- `docs/publication/architecture.md`:
  - target architecture and the transition table from the RAG preview;
  - addresses of draft PDFs and permanent links in PDFs;
  - the Timing Model in two stages;
  - the state of status and version, with proposals;
  - the three independence checks;
  - new decisions 5 to 7.
- `template.md`, `migration.md` and `rollback.md` are updated to match.

## Gates

Run on 2880dfd with `gates.sh`. All 15 gates passed (rc=0):
- workflows, release_gate, restore;
- links: 45 files;
- inventory_check, inventory_tests, part02_inventory;
- build and build_template: 13 of 13;
- mpd: 258 of 258;
- poc: 25 tests;
- schema: 221 of 221 against each of the 5th and 6th edition schemas;
- mcp, part12_catalogue, part13_inventory.

Additional checks:
- `tests/test_redirects.py` and `tests/test_workflows.py`: rc=0.
- PR #130's `tests/test_build_independence.py`, run on this branch: OK.

**Final build on 2880dfd** (in `scratchpad/c10/publication/final/`):
- template build of 13 documents and 13 PDFs, built one at a time;
- `assemble_site.py` with the published PDFs;
- release rehearsal for Parts 7 and 2 with the published PDFs;
- Timing Model forwarding checked against the build.

Results (`final.log`):
- 13 of 13 documents built, and 13 PDFs with 444 pages in total, all at 100 % scale.
- Site: 78 pages, 0 broken links, the 10 published PDFs and 13 draft PDFs.
- 3 pages show workspace paths: Parts 4, 12 and 13, reported as handoffs.
- Release rehearsal: passed, with 93 files; the rollback point restores the same files.
- Timing Model forwarding: 59 anchors, with every target present in the build.

## Overlap with draft PR #130 (`knowledge/verified-findings`)

- **What #130 adds:**
  - `tests/test_build_independence.py`, a static check that no publication tool reads `rag/` and no Bikeshed source includes a file from it;
  - one `build.yml` step after "Check links and images";
  - knowledge-base files under `rag/`.
- **How the two fit together:** this branch adds an output check, so that no released page shows a `rag/` path. That complements #130's input check rather than duplicating it.
- **Files:** no file overlaps, except `build.yml`. Both branches add steps there, but in different places: #130 after the link check, this branch after "Assemble a release of one part". A merge should not conflict.
- **Test run:** #130's test passes on this branch. The new tools contain no quoted `rag/` path.
- **Documentation:** `architecture.md` names #130 as one of the three independence checks.

## Handoffs

**Part 4 stream**
- Restore the clause order (publication-review PR-07): Change History is clause 5, between two clauses both titled "Live Services" (4 and 6). Clause 2 is "Normative References" only.
- Remove the visible `rag/` paths (PR-08): `rag/sources.yaml` in `01-part04.inc.md`, and `rag/reports/reconcile-low-latency-r8-r9.md` in `02-low-latency.inc.md`. The built page shows 2 different paths.

**Part 12 stream**
- Remove the 9 visible `rag/reports/...` paths in `01-conformance.inc.md` (PR-08).
- Add a References clause, and place Change History after the annexes (PR-09).
- Give Annex A its designation, normative or informative (PR-22).

**Part 13 owner (feature coverage stream)**
- Remove the 2 visible `rag/` paths in `03-timeline-maintenance.inc.md` and `01-feature-inventory.inc.md` (PR-08).
- Decide on Scope, References and Terms clauses once the companion's status is decided (PR-11).

**Parts 2, 3 and 11**
- Remove the numbered "Open Issues and Work Items" clauses before WG Review (PR-10).

**All authors**
- In table cells, put long identifiers and links in `<code>` or link markup (`template.md`, "Wide tables").
- Keep writing links between parts in the old absolute form. The build rewrites them.

**Coordinator**
- When merging this branch and #130, `build.yml` gets three new steps. Run `test_workflows.py` after the merge.

## Open items and decisions needed

1. **Base address:** is it `https://dashif.org/IOPv5/`? (Architecture decision 1.) It is the `site` value in `parts.yaml`.
2. **Draft versions:** should drafts carry the version they will become, for example `5.0.0-draft.N`? (Decision 2.) The proposal is that N continues the present counter.
3. **Series name:** published "DASH-IF Interoperability Points" or the template's "DASH-IF Interoperability Guidelines, Version 5"? (Decision 5.)
4. **Titles of Parts 5 and 6:** should the web edition carry the published title? (Decision 6.)
5. **Timing Model forwarding:** should stage 2 follow the notice at all, and when? (Decision 7.)
6. **DASH-IF legal:** two questions.
   - Confirm the harmonised address `https://www.dashif.org/` in the IPR text (PR-15).
   - Decide whether web editions and new versions reproduce the published cover elements: the "TECHNICAL SPECIFICATION" designation, the postal address and the "Important notice" download line (PR-14).
   No legal text was changed or invented.
7. **Old layout:** retire it once the template is approved (PR-17). Its `!Document Status` and `URL` lines are inconsistent (PR-16).
8. **Mermaid:** load it from the repository instead of the CDN before the first release (PR-18).

**Not done:**
- The `.bs` metadata lines were deliberately left unchanged (PR-16), to avoid conflicts with the streams that edit the parts.
- `release-site.yml` has still never run on GitHub, because it can run only from `main`.
- The settings in `safety.md`, "Still to do", remain open: the branch rule and the administrator bypass of the environment, and a second reviewer.
