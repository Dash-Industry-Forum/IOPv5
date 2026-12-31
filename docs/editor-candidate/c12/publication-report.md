# Campaign 12: publication stream report (block D, WP5)

Branch `campaign12/publication` (from ca01af5) and `campaign12/part01-next` (from 69c0860, with ca01af5 merged). Local commits only: **nothing was pushed, merged into another branch, deployed or filed; no workflow ran on GitHub; no repository setting was changed** (settings were read with read-only API calls). Published baselines and the live site are unchanged.

## 1. What was done, by decision

| Decision | Done | Where |
|---|---|---|
| D1 series name | New versions: "DASH-IF Interoperability Guidelines, Version 5", "IOPv5" in navigation and home page. Reproductions keep the series and title printed on their PDF: `series` "DASH-IF Interoperability Points;" and `title` per version in `parts.yaml` (Part 5 "Ad Insertion in DASH", Part 6 "Content Protection"); Part 6 5.1.0 dated 2025-12-08 (H-2); Part 8 5.1.0 designation removed, as on its PDF. Cover, `<title>`, version pages and home page ("Published as …") follow the version shown | 9f1fe89, 35ffbec, 31bb063; `template.py` `reproduced`/`title`/`series`/`label`; tests `SeriesAndTitles` |
| D2 release sequence | Tooling and documents follow the scope (Parts 1, 5, 6, 7, 8, 9, 10 published versions; Parts 2, 3, 4, 11, 12 candidates; Part 13 companion). Rehearsed: first release, Part 7 5.1.1, Part 2 5.0.0 | [rehearsal report](release-rehearsal-report.md); `PUBLICATION-READINESS.md`, `FIRST-RELEASE-SEQUENCE.md` |
| D3 PDF-only and supplement | A release with any subset of web editions, including none (`check_approvals.py`, `build_all.py`, `assemble_site.py --only`, `release_dry_run.py --pdf-only`); archive pages record "PDF only; no HTML edition". Supplementary mechanism assessed, design only (option C: own immutable folder); archive immutability not weakened. FR-09 verdicts applied: Part 1 PDF-only, Parts 5-10 confirmable | 97ed7a6, 9f1fe89; `docs/publication/supplementary-html-design.md` |
| WP5 stale rollback point | `check_deployed.py`: the release job compares the deployed site (GET only) with the newest rollback point through a site manifest `site-manifest.sha256`, and refuses a missing, stale, older or tampered state before building. Tests: `TakeTheDeployedSite` (8 stale/wrong cases, unreadable site), `test_workflows.py` | 1836b25; `rollback.md` |
| D4 governance | Settings read on 2026-12-25 and compared with the target: [SETTINGS-CHECKLIST.md](../../publication/SETTINGS-CHECKLIST.md). Legal notices, IPR address, cover elements and bundled licences: [legal-and-licences.md](../../publication/legal-and-licences.md) | 96917e5 |
| D5 Timing Model | No change. The 59-anchor map `publication/redirects/timing-model.yaml` exists and is **not active**: no workflow or publication tool uses `make_redirect.py` or `redirects/`; the live Timing Model page has no notice and no forwarding; `tests/test_redirects.py` passes | `architecture.md` |
| D6 presentation | Mobile: the floating ToC button is hidden below 48em and a "Contents" link is in the navigation. Part 4 sequence diagrams: lifelines clipped to the diagram (`iop.css`, more specific than the boilerplate rule; Part 4 source unchanged). Part 1 Annex Z.3 updated on `campaign12/part01-next`. Visual previews made | 0888308; part01-next 44ced25; package `visual/` (18 shots, `VISUAL-REVIEW.md`) |

Further commit: 24f446e (rehearsal findings: re-release of an unchanged version kept instead of refused; clean refusal for a missing rollback archive). Docs: 96917e5, 4f62436 and this report.

## 2. Governance findings (read-only, 2026-12-25)

- `github-pages`: **one** required reviewer (the editor), "Prevent self-review" on; administrator bypass and the branch rule are unreadable through the API (the organisation hides environments from REST).
- `main`: ruleset with one approval, last-push approval, required check `build`, no bypass. The check is matched **by name** and is not strict; `build-pr.yml` on `main` also has a job `build`.
- No protection for release tags (`part-*/v*`, `site-*`); Pages "Enforce HTTPS" off; SHA pinning not required by the repository setting.
- Two eligible reviewers do not give two approvals: GitHub accepts one. A second approval can only be a procedural rule (checklist P-2).
- Live site: before the first release (no manifest, recovery home page, no version folder).

## 3. Part 1 Annex Z.3 (`campaign12/part01-next`, 44ced25)

Candidate 5.1.0-draft.2. Z.3.2 gains PDF-only versions; new Z.3.3 Version History, Z.3.7 Document Identity (series name, IOPv5, historical names kept), Z.3.8 Separation from Working Material, Z.3.9 Approval of a Publication; Z.3.5 states the home page status. All 90 anchors kept (`check_anchors.py`); builds in both layouts with `--die-on warning`. The commit message says "Z.3.3 to Z.3.6 renumbered to Z.3.4 to Z.3.6"; correct is Z.3.3–Z.3.5 → Z.3.4–Z.3.6 (history not rewritten). `parts.yaml` on that branch lacks the D1 `series`/`title` fields of `campaign12/publication`: the merge must take both.

## 4. Verification

- 15 gates on `campaign12/publication`: all rc=0 (run after 24f446e; later commits change documents only).
- `tests/test_publication.py` 50 OK; `test_release_gate.py` 23 OK, 4 skipped (the `Gate` class needs `jq`, not installed locally; it runs in CI); `test_workflows.py`, `test_restore.py`, `test_redirects.py` OK.
- Rehearsal: 5 release runs, 12 refusals, 4 rollback tests ([rehearsal report](release-rehearsal-report.md)); evidence with `SHA256SUMS` (2992 files, verified).
- Visual previews checked by eye (section 1, D6).

## 5. Hand-offs

- Coordinator: merge `campaign12/part01-next` with the D1 fields of `parts.yaml`; Part 7 sources were not touched (the fidelity stream changed Annex A); the fidelity branch touches only `publication/anchors/moved.yaml` among the publication files.

## 6. Needs the editor

1. Identify at least one more release reviewer and make the environment settings ([SETTINGS-CHECKLIST.md](../../publication/SETTINGS-CHECKLIST.md), section 4): branch rule `main` only, administrator bypass off; recommended: tag ruleset, "Enforce HTTPS", pinned actions.
2. Obtain the DASH-IF confirmations: legal variant (IPR address, cover notice) for new versions, the Mermaid licence notice ([legal-and-licences.md](../../publication/legal-and-licences.md)).
3. Decide before the first release whether its version pages get the hook for a later supplementary HTML edition ([design](../../publication/supplementary-html-design.md)); otherwise Part 1's HTML comes with a new version.
4. Visual approval of the previews (D6).
