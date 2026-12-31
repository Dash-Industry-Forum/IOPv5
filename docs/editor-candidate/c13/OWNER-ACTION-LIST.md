# Owner action list (Campaign 13, updated 2026-12-31)

One list for the owner and editor (Thomas Stockhammer). Branch `campaign13/consolidation`. Nothing has been merged, published,
deployed or submitted, and no GitHub or standards-gateway setting has been changed. PR #139 (`infra/clean-browser`) was merged
into the working branch on 2026-12-31 with the owner's approval. `campaign13/consolidation` is open as PR #140, not merged.

## A. Decisions already taken (no action)

| Ref | Decision | Recorded in |
|---|---|---|
| ED-12, D1–D5 | Campaign 12 editor decisions and supplement | `c12/EDITOR-DECISION-REGISTER.md` |
| D-P2-12 (a) / ED-13 D1 | Keep ISO/IEC 23009-1:2022, 14496-12:2022, 23000-19:2024 as baselines; catalogue and clause-index data are not verification | register ED-13; ISO report 11.5 |
| ED-13 D3 | Verified designations, editions and clause references may be cited publicly, subject to the library terms | register ED-13; ISO report 11.5 |
| Browser policy | Browser automation only with Playwright's Chromium / clean launchers; implemented locally (owner approval 2026-12-26) | owner's `BROWSER-MIGRATION.md` |
| ED-13 D4 | DASH-IF brand blue `#0165FF`, full brand-blue cover panel, accessible darker variant `#0047b8` | `campaign13/publication-brand` |
| Browser migration results (2026-12-31) | Accepted, including the hyphenation and pagination differences in newly generated documents; PR #139 opened and verified on Linux CI | register ED-13 |
| Gateway grant | Library-only access for project `iopv5` (in place, verified 2026-12-26) | ISO report 11.1 |

## B. Remaining technical decisions (editor)

| # | Decision | Input ready | Effort |
|---|---|---|---|
| B1 | **ISO verification session**: answer the worksheet (7 groups, about 2.5 h), on paper or interactively in ChatGPT (no ISO text or register output pasted) | [ISO-VERIFICATION-WORKSHEET.md](ISO-VERIFICATION-WORKSHEET.md), [ISO-REVIEW-CHATGPT.md](ISO-REVIEW-CHATGPT.md) | one session |
| B2 | Questions answered "unclear" → which go to MPEG (M-1 prft/edit list is high priority) | `c12/MPEG-CLARIFICATION-PACKAGE.md` | after B1 |
| B3 | When to move to ISO/IEC 23009-1:2026 (recommended: one coordinated revision after the first releases) | [DASH-2026-MIGRATION-ASSESSMENT.md](DASH-2026-MIGRATION-ASSESSMENT.md) | decision only |
| B4 | **Approve merging PR #140** (`campaign13/consolidation`; CI passed on the combined code). This is the next approval gate. Visual approval D1 belongs with it | [INTEGRATION-RECOMMENDATION.md](INTEGRATION-RECOMMENDATION.md) | review |
| B6 | ~~Merge PR #139~~ **Done 2026-12-31** (`bc7c780`) | — | — |
| B5 | Version-page hook for a later supplementary HTML edition (before the first release; not a blocker) | `docs/publication/supplementary-html-design.md` | decision only |

## C. External actions (owner or third parties)

| # | Action | Who | Note |
|---|---|---|---|
| C1 | Make the **licensed texts of the cited editions** available for the session: ISO/IEC 23009-1:2022, 14496-12:2022, 23000-19:2024. Confirm which editions you can read; a later edition can be recorded only as background | owner | Without the 2022 DASH text, B1 verifies nothing for the 2022 citation |
| C2 | **GitHub plan**: decide whether DASH-IF moves from the legacy Bronze plan to GitHub Free (recommended) or Team. The move is one-way. Six confirmations are needed beforehand (authority, billing record, private repositories, path in the UI, environment rules, 2FA) | DASH-IF organisation owner / billing manager | owner's papers: Campaign 13 `github-plan/ADMIN-BRIEFING.md` (briefing), `PLAN-MIGRATION-ASSESSMENT.md` |
| C3 | Optional: send the drafted GitHub Support request (cause of the 404s; whether the existing rules are enforced) | org owner | owner's papers: Campaign 13 `github-environments/DIAGNOSIS.md`; not sent |
| C4 | DASH-IF confirmations: IPR address (PR-15), designation and notice (PR-14), Mermaid licence notice | DASH-IF | unchanged from Campaign 12 |
| C5 | Names of release starter, approvers and publication authority; at least one more release reviewer | editor, DASH-IF | `approvals.yaml` |
| C6 | ~~Re-run the failed `build` check of draft PR #124~~ **Done 2026-12-31:** a re-run of the failed job on the unchanged head 0835a44 passed (run 51960355300, attempt 2). The failure was transient (HTTP 503 "Backend.max_conn reached" from raw.githubusercontent.com); the retry fix in the consolidation branch stays as hardening | — | — |

## D. Publication prerequisites (first release)

| # | Prerequisite | State |
|---|---|---|
| D1 | Visual approval of the final pages with the brand colours (desktop, mobile, PDF) | **previews ready**: Campaign 13 `visual/` |
| D2 | Environment protection of `github-pages` working and verifiable: branch rule `main` only, administrator bypass off, second reviewer | **blocked by C2** (environments not manageable on the legacy plan); until then only the `release-site.yml` gate is verified |
| D3 | Legal confirmations (C4) | open |
| D4 | Approver names (C5) | open |
| D5 | Merge of the integration branch into `main` through a PR whose `build` check passed on its final head | after B4 and your approval |
| D6 | Editors confirm the web editions of Parts 5–10 (status `Published`); Part 1 PDF-only | open |
| D7 | Retire the old layout in CI (P-08) | after the first release preparation |
| D8 | PDFs of new versions printed by CI with the pinned Chromium | **In force** on the working branch since `bc7c780` (CI on #139, #124 and #140: same page counts as local). Before the first release, the release workflow's own PDF step runs for the first time; it is not exercised by PR CI |

The ISO questions (B1) do **not** block the first release: it contains only published parts (D2 of ED-12). They block the
first releases of the development parts 2, 3, 4, 11 and 12.
