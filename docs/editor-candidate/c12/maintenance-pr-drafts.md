# Maintenance candidates: pull-request drafts

Opened as draft PRs on 2026-12-26: #132 (Part 1), #133 (Part 5), #134 (Part 6), #135 (Part 7), #136 (Part 10 editorial), #137 (Part 10 technical, 5.1.0-draft.1 at 328111b).

Campaign 12, stream "fidelity". Prepared for the coordinator, who pushes the branches and opens the
candidate PRs (this stream does not push). One PR per branch, **as a draft**. Do not merge any of them:
merging maintenance releases into `main` and publishing new editions need separate approval (Block E6).

## Base-branch advice

- The five editorial candidates are based on **87e50e9**, which is the head of the working branch
  **`tstockhammer-rag-workflow`** (`origin/tstockhammer-rag-workflow` = 87e50e9 at the time of writing).
  Open each PR **against `tstockhammer-rag-workflow`**: the diff then shows only the candidate's commits.
- Do **not** open them against `main`: 87e50e9 is not in `main` (286e98f), so a PR to `main` would show the
  whole working branch (that is PR #124).
- `maintenance/part10-technical-contenttype` is stacked on `maintenance/part10-5.0.1-candidate`. Open it
  **against `maintenance/part10-5.0.1-candidate`** (push that branch first), so that the technical
  correction is reviewed on its own. If the editorial PR is later retargeted or closed, retarget this one
  to `tstockhammer-rag-workflow`.
- CI: the branches carry the 87e50e9 workflow. Before any later merge, check that CI ran on the final head
  of each PR.

| Branch | Head | Base for the PR | Commits on top of the base |
|---|---|---|---|
| `maintenance/part01-5.0.1-candidate` | d27ed56 | `tstockhammer-rag-workflow` | 4 |
| `maintenance/part05-5.0.1-candidate` | c9ffb72 | `tstockhammer-rag-workflow` | 3 |
| `maintenance/part06-5.1.1-candidate` | 546b3d3 | `tstockhammer-rag-workflow` | 2 |
| `maintenance/part07-5.1.1-candidate` | 9373af5 | `tstockhammer-rag-workflow` | 3 |
| `maintenance/part10-5.0.1-candidate` | 2506c7f | `tstockhammer-rag-workflow` | 2 |
| `maintenance/part10-technical-contenttype` (new) | 39e7ca7 | `maintenance/part10-5.0.1-candidate` | 1 |

Common to all six: catalogue status **Working Draft** and `Revision` = candidate version on the branch, so
that the cover, the title and the running header of every PDF page mark the build as a draft (before, the
template build showed each candidate as the "Unconfirmed Web Edition" of the published version). The
published entry of the part in `publication/parts.yaml` (address, SHA-256) is unchanged; the published
PDFs are not in Git and were verified byte-identical to the catalogue.

---

## 1. Part 1 candidate 5.0.1-draft.2

**Title:** Part 1 5.0.1-draft.2: editorial corrections of the published 5.0.0 (candidate, draft)

**Body:**

```markdown
Editorial maintenance candidate of DASH-IF IOP Part 1 **5.0.0**. Draft PR: not for merge; publication needs separate approval.

**What it contains**
- 19 editorial corrections (errata items approved by the editor in Campaign 12, Block C): change list `docs/editor-candidate/c10/errata-part01-changes.md`, review `docs/editor-candidate/c11/ERRATA-REVIEW.md` section 3 (integration branch).
- No requirement text and no modal keyword changes.
- Deferred items (not errata): `docs/editor-candidate/c10/enhancements-part01.md`.
- Metadata: Revision 5.0.1-draft.2; catalogue status Working Draft on this branch, so every page is marked as a draft; Document Status; change-history row.

**Point for the editor.** Like the 5.0.0 web edition, this candidate contains Annex Y (DASH-IF Registries) and Annex Z (Document Status), which the published 5.0.0 PDF does not have. An editorial 5.0.1 would publish them as new informative text. See `docs/editor-candidate/c12/historical-web-edition-fidelity.md` (integration line), section 4.1.

**Checks:** strict and `--template` builds of Part 1 without warnings; PDF 25 pages, draft mark and version 5.0.1-draft.2 on 25 of 25 pages; `check_links.py`, `tests/test_release_gate.py`, `tests/test_workflows.py` pass.

Base: `tstockhammer-rag-workflow` (87e50e9).

🤖 Generated with [Claude Code](https://claude.com/claude-code)
```

## 2. Part 5 candidate 5.0.1-draft.2

**Title:** Part 5 5.0.1-draft.2: editorial corrections of the published 5.0.0 (candidate, draft)

**Body:**

```markdown
Editorial maintenance candidate of DASH-IF IOP Part 5 **5.0.0**. Draft PR: not for merge; publication needs separate approval.

**What it contains**
- 18 editorial corrections (approved by the editor, Campaign 12, Block C): `docs/editor-candidate/c10/errata-part05-changes.md`.
- Editor confirmations, verified on this branch:
  - Table 5: `@availabilityTimeOffset` placed under BaseURL, with its use "M" kept (E-P5-1);
  - Table 5: the ad/slate and ad/main copy-and-paste defects corrected (E-P5-6, E-P5-7).
- **Not in this patch:** `Latency@target` in Table 5 stays "0" as published. The editor decided "O" for the next technical revision only (ENH-P5-11 in `docs/editor-candidate/c10/enhancements-part05.md`).
- No requirement text and no modal keyword changes.
- Metadata: Revision 5.0.1-draft.2; status Working Draft on this branch (draft marks on every page); Document Status; change-history row.

**Checks:** strict and `--template` builds without warnings; PDF 47 pages, draft mark on 47 of 47; `check_links.py`, `test_release_gate.py`, `test_workflows.py` pass.

Base: `tstockhammer-rag-workflow` (87e50e9).

🤖 Generated with [Claude Code](https://claude.com/claude-code)
```

## 3. Part 6 candidate 5.1.1-draft.2

**Title:** Part 6 5.1.1-draft.2: editorial corrections of the published 5.1.0 (candidate, draft)

**Body:**

```markdown
Editorial maintenance candidate of DASH-IF IOP Part 6 **5.1.0**. Draft PR: not for merge; publication needs separate approval.

**What it contains**
- 21 editorial corrections (approved by the editor, Campaign 12, Block C): `docs/editor-candidate/c10/errata-part06-changes.md`; the six reconciliation notes resolved (`part06-reconciliation-notes.md`).
- **Publication date of 5.1.0: 2025-12-08**, as in the document's own change history (editor confirmation). `publication/parts.yaml` had 2025-12-09; corrected on this branch (catalogue row E-P6-22; defect 14 and ENH-P6-4 resolved). The cover identifier "(2025-12)" and the PDF are unchanged.
- No requirement text and no modal keyword changes.
- Metadata: Revision 5.1.1-draft.2; status Working Draft on this branch (draft marks on every page); Document Status; change-history row.

**Note for the integration line:** the same date correction is needed in `publication/parts.yaml` there (publication stream).

**Checks:** strict and `--template` builds without warnings; PDF 33 pages, draft mark on 33 of 33, cover shows "8 December 2025"; `check_links.py`, `test_release_gate.py`, `test_workflows.py` pass.

Base: `tstockhammer-rag-workflow` (87e50e9).

🤖 Generated with [Claude Code](https://claude.com/claude-code)
```

## 4. Part 7 candidate 5.1.1-draft.3

**Title:** Part 7 5.1.1-draft.3: editorial corrections of the published 5.1.0 (candidate, draft)

**Body:**

```markdown
Editorial maintenance candidate of DASH-IF IOP Part 7 **5.1.0**. Draft PR: not for merge; publication needs separate approval.

**What it contains**
- 13 editorial corrections (approved by the editor, Campaign 12, Block C): 12 of 5.1.1-draft.1 (commit e42111d; issues #111 four of seven cases, #113, #114) and E-P7-1 (`docs/editor-candidate/c10/errata-part07-changes.md`).
- Editor confirmations, verified on this branch:
  - HDR references go to their intended clauses: the `urn:dvb:dash:hdr-dmi` row to the dynamic metadata signalling clause, 6.3.1 and 6.3.2 to the HDR source metadata clause;
  - clause 4 keeps the clarification that legacy non-CMAF video profiles are not specified by Part 7. The "should" of clause 4 is unchanged: CMAF is **not** made universally mandatory (ENH-P7-1 stays an enhancement).
- **Annex A as published (editor decision FR-05):** the added "Document Status" subclause, which the published 5.1.0 does not have, is removed; Annex A is "Annex A (informative): Change History". The open topics (VVC #45, AV1 without an issue, Dolby Vision #47) are kept in `docs/governance/part07-work-items.md`. This is not an erratum row.
- Still open (ENH-P7-2, ENH-P7-3): the two "ask the author" cases of #111, including "parameters in clause 5.5.1" in 5.4.3.
- Metadata: Revision 5.1.1-draft.3; status Working Draft on this branch (draft marks on every page); Document Status; change-history row.

**Checks:** strict and `--template` builds without warnings; PDF 17 pages, draft mark on 17 of 17; `check_links.py`, `test_release_gate.py`, `test_workflows.py` pass.

Base: `tstockhammer-rag-workflow` (87e50e9).

🤖 Generated with [Claude Code](https://claude.com/claude-code)
```

## 5. Part 10 candidate 5.0.1-draft.2 (editorial)

**Title:** Part 10 5.0.1-draft.2: editorial corrections of the published 5.0.0 (candidate, draft)

**Body:**

```markdown
Editorial maintenance candidate of DASH-IF IOP Part 10 **5.0.0**. Draft PR: not for merge; publication needs separate approval.

**What it contains**
- 34 editorial corrections (approved by the editor, Campaign 12, Block C): `docs/editor-candidate/c11/errata-part10-changes.md`.
- **Not in this candidate:** the `@contentType` value of timed metadata Adaptation Sets (editor decision Q3). It is a separately approved technical correction, in the stacked PR from `maintenance/part10-technical-contenttype`.
- Other deferred items: `docs/editor-candidate/c11/enhancements-part10.md`.
- No requirement text and no modal keyword changes.
- Metadata: Revision 5.0.1-draft.2; status Working Draft on this branch (draft marks on every page); Document Status; change-history row.

**Checks:** strict and `--template` builds without warnings; PDF 21 pages, draft mark on 21 of 21; `check_links.py`, `test_release_gate.py`, `test_workflows.py` pass.

Base: `tstockhammer-rag-workflow` (87e50e9).

🤖 Generated with [Claude Code](https://claude.com/claude-code)
```

## 6. Part 10 technical correction: `@contentType` "application"

**Title:** Part 10: technical correction, @contentType "application" for timed metadata (Q3; candidate, draft)

**Body:**

```markdown
Technical correction of DASH-IF IOP Part 10 (published 5.0.0), stacked on the editorial candidate 5.0.1-draft.2. Draft PR: not for merge; publication needs separate approval.

**Decision:** editor decision Q3 (Campaign 12, Block A), alternative A: for the timed metadata Adaptation Sets of Part 10, `contentType="application"` is required instead of `contentType="meta"`. Approved as a technical correction, separate from the editorial patch.

**Normative meaning changes: yes.** `meta` is not a value of `@contentType` in the MPD schemas of ISO/IEC 23009-1, so an MPD that followed 5.0.0 was not schema-valid. MPDs made to 5.0.0 must be regenerated to conform.

| ID | Where | Old | New |
|---|---|---|---|
| T-P10-1a | 9.2.5 item 5 | `@contentType` attribute set to ”meta” | `@contentType` attribute set to "application" |
| T-P10-1b | Example 9-1 | `contentType="meta"` | `contentType="application"` |
| T-P10-1c | Example 9-2 | `contentType="meta"` | `contentType="application"` |

Change list: `docs/editor-candidate/c12/part10-technical-contenttype.md`.

**For the editor**
1. **Version: 5.1.0** (candidate label `5.1.0-draft.1`). The versioning rule of `docs/publication/architecture.md` (PATCH = editorial corrections, MINOR = technical changes) settles it; the provisional label `5.x-tc-draft.1` was replaced in 328111b.
2. Optional informative client note proposed in Campaign 11 together with option A ("clients identify timed metadata Adaptation Sets by the `urn:dashif:events:metadataconfiguration:2022` descriptor and `@codecs`"): not added, because the approved alternative names only the requirement and the examples.
3. The ISO/IEC 23009-1 normative clause on `@contentType` is still to be verified (V-35); the evidence is the MPD schema.

Part 11 references and Part 12 checks are updated on the integration line, not here.

**Checks:** strict and `--template` builds without warnings; PDF 21 pages, draft mark on 21 of 21; no "meta" value left in the build; `check_links.py`, `test_release_gate.py`, `test_workflows.py`, `tests/run_mpd_tests.py` pass.

Base: `maintenance/part10-5.0.1-candidate`.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
```
