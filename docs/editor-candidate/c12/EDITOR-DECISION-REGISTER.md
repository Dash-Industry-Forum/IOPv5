# Campaign 12: editor decision register (ED-12) and implementation status

**Decision.** The IOPv5 editor reviewed the Campaign 11 decision package and approved all five decision blocks, A to E, with qualifications, in one consolidated editor decision, ED-12 (2026-12-25). The decision text of each item is in [`../c11/EDITOR-DECISIONS-FINAL.md`](../c11/EDITOR-DECISIONS-FINAL.md); ED-12 refines it where stated below. Nothing here reopens a settled decision.

**Status values.**
- **Implemented:** in the specification text and tools.
- **Implemented, ISO pending:** implemented with a visible "ISO verification pending (V-NN)" note. The normative strength is not raised until verification; see [ISO-VERIFICATION-REPORT.md](ISO-VERIFICATION-REPORT.md).
- **Prepared:** a document or branch is ready; any external step waits for the editor.
- **Owner action:** needs the editor or a repository administrator.

The streams' reports in this folder give the details.

## Block A: technical decisions

| Item | Decision (ED-12) | Status | Where |
|---|---|---|---|
| Q1 | Keep `dash-if-ondemand` with its IOP v4.3 meaning (3.10.3 constraints, 3.2.4 presence rules) unless a media-specific part specifies otherwise | Implemented, ISO pending (V-01 and V-09 on clause numbers and profile semantics) | Part 3 0.5: P3-R042 and `#ondemand-presence-rules`. The only "specifies otherwise" is Part 8 `@lang` for Preselection. Validator `P3_ONDEMAND_PRESENCE_RULES`; P12-3-MPD-24. Consistency of Parts 7, 9 and 11 checked ([profiles-report.md](profiles-report.md) §3). The review fixes add P3-R044: the IOP v4.3 3.10.3 constraints apply in full, and the list only restates them. **Open (F-2):** whether Part 8's "O" for `@audioSamplingRate` and "0..N" for AudioChannelConfiguration specify otherwise than 3.2.4. Interim: 3.2.4 applies, and a gap on these two only gives a warning |
| Q2 | An MPD-level `Latency@referenceId` should be omitted in multi-Period MPDs unless the mapping applies throughout; otherwise the current Period's ProducerReferenceTime applies | Implemented, ISO pending (V-11, V-24) | Part 4 0.8: P4-R284 and P4-R285; P4-R252 gives way to P4-R284. Warning `P4_LL_LATENCY_REFERENCE_MULTI_PERIOD`; P12-4-MPD-88 and P12-4-CLI-80 (experimental) |
| Q3 | `contentType="application"` for Part 10 timed metadata, as a separate technical correction | Implemented on the maintenance line, as candidate 5.1.0-draft.1 (draft PR #137). Integration side implemented | Branch `maintenance/part10-technical-contenttype`. Version 5.1.0 follows the settled versioning rule (MINOR for technical changes). Part 11 note; P12-10-MPD-01 (experimental until published); vectors `meta-urim` and `meta-urim-application`. V-35 (ISO clause on `@contentType`) |
| Q4 | Verify through the authorized standards library | **Open**: library granted 2026-12-26; it returns register metadata, not text. Nothing verified; blockers B-1 to B-4 (report section 11) | All nine Q4 items and V-01 to V-13 are listed with the editions needed, plus V-14, V-20 to V-24 and V-35 ([ISO-VERIFICATION-REPORT.md](ISO-VERIFICATION-REPORT.md)). No other project recorded a reusable finding with library provenance |

## Block B: the 38 recommendations, with qualifications

| Item | Decision (ED-12) | Status | Where |
|---|---|---|---|
| 2.1 to 2.38 | All approved | Implemented: branch `campaign11/recommendations-on-63acb09` merged (ca01af5), then refined below | Integration branch |
| B1-1 | Not supported by IOPv5 is not prohibited by MPEG-DASH | Implemented where relevant | Part 11 MPD Patch note; Part 13 support-status wording |
| B1-2 | Unverified ISO claims must be visibly distinguishable | Implemented | "ISO verification pending (V-NN)" notes. The Part 12 tool flags them (`iso_verification`, `iso-pending.csv`, `#iso-verification-pending`) and holds a check that could fail experimental unless its requirement has an agreed DASH-IF source of its own |
| B1-3 | Legal text of new editions needs DASH-IF publication confirmation | **Owner action** | `docs/publication/legal-and-licences.md` |
| 2.3 | Thumbnail `@timescale`/`@codecs` omission; inheritance respected; no CMAF track rules for images | Implemented | P2-R216; P12-2-MPD-91 rev 2 |
| 2.6 | Avoid `@duration` together with SegmentTimeline; strength only after Q4 | Implemented, ISO pending (V-08): stays "should not" and a warning | P2-R212; P12-2-MPD-86 rev 3 experimental |
| 2.7 | Mixed on-demand profile signalling, subject to profile semantics | Implemented, ISO pending (V-09) | P3-R041 |
| 2.8 | `prft` flags: encoder 0, captured 24, application unresolved; other values not declared invalid | Implemented, ISO pending (V-10) | Part 4 `#ll-prft-linkage` |
| 2.9 | At most one ServiceDescription without Scope and one per distinct Scope at each level; precedence after Q4 | Implemented, ISO pending (V-11) | Part 4; the check stays a warning |
| 2.10 | Target latency at the live edge versus regular live; latency control is not the initial position | Implemented | Part 4 |
| 2.12 | Early-request constraint for short Segments, on the DASH availability calculation | Implemented | Part 4 (uses the Part 2 availability start times) |
| 2.13 | Explicit `Period@start` on the first Period of a dynamic MPD | Implemented, ISO pending (V-23): applied as an IOP v4.3 requirement, and recorded as an additional IOP constraint if ISO does not require it | P4-R276 |
| 2.14 | Latency control continues across seamless Period boundaries; intended changes signalable | Implemented | Part 4 |
| 2.17 | Part 12 follow-ups; identifier audit (P12-4-MPD-86) | Implemented | No ID names two checks. P12-2-MPD-86 and P12-4-MPD-86 are distinct statements that share a number in different prefixes ([part12-report.md](part12-report.md)) |
| FR-01 | Reused live Segments keep their addressing; repackaged trick-mode Representations do not | Implemented | P4-R230 and P11-R016 (both now editor-resolved) |
| FR-02 | InbandEventStream may be added in an MPD update, as in published Part 10 | Implemented, ISO pending (V-21) | P4-R283; exception in P4-R273 |
| FR-03 | Part 12 class follows the requirement status | Implemented | 20 statements, agreed → editor-resolved; generic rule in `part12_catalogue.py` |
| FR-04 | Thumbnail Adaptation Sets in on-demand content: normative exception | Implemented, ISO pending (V-09) | P3-R043 (`#ondemand-thumbnails`); P12-3-MPD-25. The review fixes add P3-R045: the thumbnail Adaptation Set does not claim the on-demand profiles and names `isoff-live:2011` in its own `@profiles`. **Open (F-4/F-5):** the editor may prefer a dedicated identifier, or a statement that profile signalling does not apply to image Adaptation Sets. This is a conservative interim treatment |
| FR-05 | Remove the Part 7 web edition "Document Status" subclause | Implemented | Part 7 Annex A is now Change History only. Anchors forwarded (`moved.yaml`). Open topics in `docs/governance/part07-work-items.md` |
| FR-09 | Historical publication-fidelity gate | Implemented | [historical-web-edition-fidelity.md](historical-web-edition-fidelity.md): no normative difference in any part. Parts 5 to 10 can be confirmed; Part 1 is PDF-only (Annexes Y and Z are not in the 5.0.0 PDF) |
| Independent review | 15 findings on the integrated candidate (0 blockers, 9 should-fix, 6 editorial) | Implemented | [review-fixes-report.md](review-fixes-report.md): new P3-R044, P3-R045 and P4-R286. P4-R258 now requires only the presence of `prft` boxes. V-40 to V-43 mark ISO-derived Part 2 claims, so P12-2-MPD-59, P12-2-XV-25, P12-2-XV-15 and P12-2-CLI-04 are experimental until verified |
| Drafting clauses | Remove Open Issues and Work Items at the review milestone | Implemented | Parts 2, 3, 4 and 11; the items are kept in `OPEN-QUESTIONS.md` |

## Block C: errata

| Item | Status | Where |
|---|---|---|
| Five candidates, 105 rows | Prepared: draft PRs, not merged | #132 Part 1 5.0.1-draft.2, #133 Part 5 5.0.1-draft.2, #134 Part 6 5.1.1-draft.2, #135 Part 7 5.1.1-draft.3, #136 Part 10 5.0.1-draft.2; CI passed on all |
| Part 5 Table 5 (`@availabilityTimeOffset` under BaseURL, use M kept; ad/slate and ad/main copy defects) | Implemented in #133 | E-P5-1, E-P5-6/7 |
| Part 7 HDR clause references; legacy non-CMAF clarification (CMAF not made universally mandatory) | Implemented in #135 | |
| Part 5 `Latency@target` O | Recorded for the next technical revision only | ENH-P5-11 |
| Part 6 5.1.0 date 2025-12-08 | Implemented | #134 (E-P6-22) and the integration catalogue |
| Part 10 Q3 | Separate technical correction | #137 (see Q3) |

## Block D: publication

| Item | Status | Where |
|---|---|---|
| D1 series name "DASH-IF Interoperability Guidelines, Version 5" (IOPv5); historical titles kept on reproductions | Implemented | `publication/parts.yaml`, templates, covers; `SeriesAndTitles` tests |
| D2 first release: Parts 1, 5, 6, 7, 8, 9, 10 at their published versions | Implemented in tooling and rehearsal | [release-rehearsal-report.md](release-rehearsal-report.md) |
| D3 FR-09; PDF-only fallback; supplementary-HTML mechanism assessed | Implemented; mechanism is design only | `docs/publication/supplementary-html-design.md` (immutability unchanged) |
| D4 governance | Prepared; **owner action** for settings | `docs/publication/SETTINGS-CHECKLIST.md`: the environment has 1 required reviewer and self-review prevented; the branch rule and admin bypass cannot be read through the API |
| D5 Timing Model stays; forwarding map not active | Verified, no change | |
| D6 presentation fixes; Annex Z.3 update | Implemented | Mobile ToC; Part 4 diagram clipping. Annex Z.3 on `campaign12/part01-next` (5.1.0-draft.2) |
| Stale rollback point | Implemented | `publication/tools/check_deployed.py`, run by `release-site.yml` before the build |

## Block E: external coordination

| Item | Status | Where |
|---|---|---|
| E1 MPEG clarification package | Prepared; the editor submits | [MPEG-CLARIFICATION-PACKAGE.md](MPEG-CLARIFICATION-PACKAGE.md): every question kept until the library check |
| E2 validator coordination | Done in part | dashcheck#26: fixes confirmed, comment posted. DASH-IF-Conformance#794: no reply, comment held. Conformance defect candidate C12-CS-1 not filed. Torbjörn's entries not filed |
| E3 upstream DASH-IF corrections | Filed | Dash-Industry-Forum/DASH-IF-IOP#444 (live2vod Period timing and `@presentationTimeOffset`); Dash-Industry-Forum/Guidelines-TimingModel#68 (`mdhd` timescale, 2^53 − 1 wording) |
| E4 identifier registry | Prepared; not filed | [IDENTIFIER-REGISTRY-PROPOSAL.md](IDENTIFIER-REGISTRY-PROPOSAL.md) |
| E5 review of the candidate | PR #131 updated; WG notice drafted | [WG-REVIEW-NOTICE.md](WG-REVIEW-NOTICE.md) |
| FFmpeg and GPAC defects | Prepared drafts; not filed | Need the editor's account or choice |

Not authorized and not done: merging #131 or any maintenance PR into the working branch or `main`; publishing; deploying; the Timing Model deprecation notice or forwarding; MPEG submission; history rewrite.

## Supplement to ED-12 (2026-12-26): merge of #131 and decisions D1 to D5

PR #131 was merged into `tstockhammer-rag-workflow` with a merge commit on 2026-12-26. The merge commit is `04fab03`. CI passed on head `bd5517f` before the merge and on `04fab03` after it. The editor then decided the five questions left open by Campaign 12. They are implemented on `campaign12/final-decisions`.

| Decision | Status | Where |
|---|---|---|
| D1: Part 8's explicit optionality (`@audioSamplingRate` O, AudioChannelConfiguration 0..N) takes precedence over the IOP v4.3 3.2.4 presence rules that Part 3 keeps | Implemented. The interim F-2 warning is withdrawn, and the absence is not a finding | Part 3 0.6 `#ondemand-presence-rules`; P3-R042; P12-3-MPD-24 |
| D2: no `isoff-live:2011` requirement for a thumbnail Adaptation Set because it uses SegmentTemplate; no thumbnail profile identifier; no unverified profile rule enforced | Implemented. ISO pending (V-50) | P3-R045 retired; P3-R043 kept; Part 3 and Part 11 0.4 notes; P12-3-MPD-26 retired |
| D3: Annexes Y and Z out of the historical Part 1 5.0.0 edition and the 5.0.1 candidate; material kept in the next technical edition | Implemented. The 22 removed ids forward to clause 7 or the change history (`publication/anchors/moved.yaml`). Part 1 HTML now matches the PDF (FR-09). It can be confirmed, but stays PDF-only in the first release unless the editor decides otherwise | Working-branch line; #132 (5.0.1-draft.3); `campaign12/part01-next` (5.1.0-draft.3) |
| D4: supplementary HTML, separate from the first release; published artifacts and archives immutable | Implemented as an opt-in mechanism (`assemble_site.py --supplements`). Unused, the output is byte-identical; `release-site.yml` is unchanged | `docs/publication/supplementary-html-design.md` |
| D5: availability time offsets are additive, not overwritten | Implemented on the working reading. ISO pending (V-55 to V-59) | P2-R171 retired (supersedes direction D, issue #41 option iii); P2-R217 added; P4-R262 rebound; `tools/validation/availability_offset.py`; regression vectors `ato-c1` to `ato-c7`; P12-2-CLI-29 experimental |

Standards-library access, the highest remaining priority, is an owner action. Q4 has not been carried out.


## Campaign 13 editor directions (ED-13, 2026-12-26)

The editor's directions for the consolidation of Campaign 13. Branch `campaign13/consolidation` merges
`campaign13/iso-verification`, `campaign13/publication-brand`, `campaign13/github-environments` and
`campaign13/ci-boilerplate-retry`. Details: [`../c13/`](../c13/).

| Item | Direction (ED-13) | Status | Where |
|---|---|---|---|
| D1 | Keep the current dated ISO baselines (ISO/IEC 23009-1:2022, 14496-12:2022, 23000-19:2024). Assess the move to 23009-1:2026 separately. Catalogue or clause-index information is not a verification of normative semantics | Implemented (no baseline changed); assessment prepared | [c13/DASH-2026-MIGRATION-ASSESSMENT.md](../c13/DASH-2026-MIGRATION-ASSESSMENT.md); report section 11.5 |
| D2 | Prepare one ISO verification worksheet for the editor, grouped for a single review session; no register output or licensed text | Prepared | [c13/ISO-VERIFICATION-WORKSHEET.md](../c13/ISO-VERIFICATION-WORKSHEET.md) |
| D3 | **Verified** standard designations, editions and clause references may be cited publicly, subject to the applicable library terms, as already authorized by the owner. Licensed text is not quoted; register output is not committed | Recorded; settles blocker B-2 of the ISO report | report section 11.5 |
| D4 | Keep the DASH-IF branding correction: brand blue `#0165FF`, full brand-blue cover panel, darker accessible variant `#0047b8`; desktop, mobile and PDF previews for final visual approval | Implemented; previews prepared | `campaign13/publication-brand` (277e007); owner's Campaign 13 visual folder |
| D5 | Organisation-level assessment of leaving the legacy Bronze GitHub plan; no subscription or settings change | Prepared (owner's papers) | `SETTINGS-CHECKLIST.md` "Environments and the organisation plan" |
| D6 | Investigate the failed CI run on draft PR #124 and prepare a correction without weakening gates | Implemented locally: transient HTTP 503 from raw.githubusercontent.com; bounded retry for transient errors only, SHA-256 and pinned commit kept, new test | `campaign13/ci-boilerplate-retry` (6302bf1) |
| D7 | Consolidate the Campaign 13 branches, verify all gates, preserve the published baselines, maintain this register | Prepared, not merged | [c13/INTEGRATION-RECOMMENDATION.md](../c13/INTEGRATION-RECOMMENDATION.md) |
| D8 | One owner action list | Prepared | [c13/OWNER-ACTION-LIST.md](../c13/OWNER-ACTION-LIST.md) |
| Owner approval (2026-12-26) | Browser migration under the browser isolation policy: PDFs and screenshots only with Playwright's Chromium / the clean launchers; `make_pdf.py` on a separate infrastructure branch; compare with the saved r4 artifacts; local only | Implemented locally, not merged: `infra/clean-browser` (11edfd0); rendering difference: hyphenation (page counts, covers, bookmarks unchanged) | `docs/publication/pdf-browser.md` on that branch; owner's migration report |
| Owner direction (2026-12-31) | The browser migration results are **accepted**, including the documented hyphenation and pagination differences in newly generated documents. Push `infra/clean-browser`, open its PR against the working branch, and verify the pinned Chromium on Linux CI | Done: PR #139 (head 11edfd0). The CI `build` passed on Linux: Chromium build 1248 (Chrome for Testing 156.0.8078.4) installed, 13 PDFs printed with it, `check_pdf` 0 differences, page counts identical to the local Windows run, release-only assembly and release dry run passed, profile test passed. **Not merged** | PR #139; [c13/INTEGRATION-RECOMMENDATION.md](../c13/INTEGRATION-RECOMMENDATION.md) |
| Owner direction (2026-12-31) | Prepare the seven-group worksheet for an interactive editor review in ChatGPT, with no licensed text or register output | Prepared. The groups are copied verbatim from the worksheet; ChatGPT records only outcome, standard, edition and clause; the editor reads the texts outside ChatGPT | [c13/ISO-REVIEW-CHATGPT.md](../c13/ISO-REVIEW-CHATGPT.md) |
| Owner direction (2026-12-31) | Administrator briefing on the Bronze restriction and the move to GitHub Free | Prepared in the owner's papers. No setting changed | owner's Campaign 13 `github-plan/ADMIN-BRIEFING.md` |
| Owner approval (2026-12-31) | Merge PR #139 into the working branch with a merge commit; bring `campaign13/consolidation` up to the new baseline, push it and open a PR; verify CI on the combined code. Do not merge the consolidation PR or PR #124 | Done. PR #139 merged as `bc7c780` (its tree is identical to the one CI tested on #139). The PR #124 CI on `bc7c780` passed (run 52955809990). The consolidation branch merged `bc7c780` and opened as **PR #140**; its CI on `676745c` passed (run 52956383691): strict builds, anchors (588 kept), independence, 13 PDFs with Chromium 1248 (0 differences, page counts unchanged), site, release-only assembly, release rehearsal, all tests. **PR #140 not merged: waiting for the editor's approval** | PR #139, PR #140 |
