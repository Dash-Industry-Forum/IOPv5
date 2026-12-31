# Campaign 12: coordination stream report (WP2 reporting, WP6 block E)

Branch `campaign12/coordination`, from ca01af5. Date 2026-12-25.

**No external action was taken.** Nothing was filed, commented, posted or pushed. All GitHub
access was read-only (`gh issue view`, `gh api` GET, `gh search`); web pages were fetched
read-only. The coordinator performs every external action after reviewing the drafts.

## 1. What was done

| Task | Deliverable | Where |
|---|---|---|
| 1 ISO verification (Q4, deliverable 3) | ISO verification report | `docs/editor-candidate/c12/ISO-VERIFICATION-REPORT.md` |
| 1 owner action | Exact policy snippet (with real paths, so kept out of Git) | owner's assets, `campaign12/coordination/OWNER-ACTION-library-grant.md`; shape in the report, section 8 |
| 2 E2 validator collaboration | State of both threads, upstream changes, two comment drafts | assets `campaign12/coordination/E2-coordination-drafts.md` |
| 2 E2 tool defects | FFmpeg and GPAC inventory, three ready-to-submit drafts with instructions | assets `campaign12/coordination/E2-tool-defect-drafts.md` |
| 3 E3 upstream DASH-IF corrections | Two ready-to-file issues, re-verified against current sources | assets `campaign12/coordination/E3-issue-drafts.md` |
| 4 E1 MPEG package | Six questions, all marked "to be confirmed after library verification" | `docs/editor-candidate/c12/MPEG-CLARIFICATION-PACKAGE.md` |
| 5 E4 registry | Registry check and update proposal | `docs/editor-candidate/c12/IDENTIFIER-REGISTRY-PROPOSAL.md` |
| 6 E5 | WG review notice (deadline placeholder); PR #131 body | `docs/editor-candidate/c12/WG-REVIEW-NOTICE.md`; assets `campaign12/coordination/PR131-body.md` (current body saved as `PR131-body-current.md`) |

Evidence copies of everything fetched (upstream source files, registry CSVs, FFmpeg and GPAC
sources) are in assets `campaign12/coordination/evidence/`, with a SHA-256 manifest.

## 2. Key findings

### ISO verification (Q4)

- Library access re-confirmed refused: `access denied: project None is not authorized for source
  'library'`; `gateway_status` shows no project binding. **0 items verified.**
- All nine Q4 items, V-01 to V-04 and V-08 to V-13 (ISO parts) and the new V-14, V-20 to V-24
  (allocated by the profiles and live streams; observed read-only) are "unavailable: library not
  granted to this project". V-05, V-06, V-07 and the non-ISO parts of V-13 are not library items.
- V-06 (public IOP v4.3 text) was read: P3-R031's "shall" covers the four fixed `sidx` values, which
  v4.3 3.10.3.4.2 states as "is set to"; `earliest_presentation_time` is "typically 0". Recorded as an
  observation for the editor, not a resolution.
- Dated references, 13 documents: six findings. Published Part 1 cites ISO/IEC 14496-12:**2021** and
  23000-19:**2022**, editions that the public catalogue listings do not show (errata candidates for
  the Part 1 maintenance line, after confirmation). Part 4 cites 23009-1:2020/Amd.1 inline against a
  2022 biblio. Part 7's web edition dates 23009-1 as 2026, while its published PDF leaves it undated
  (fidelity item for FR-09).
- Other projects: no authorized finding with library provenance on these questions. Nothing reused.

### E2

- DASH-IF-Conformance#794: no reply. dashcheck#26: the author fixed both findings (PRs #28 and #29,
  merged 2026-12-25 21:56 and 21:59 UTC, main cc1c196) and replied at 22:01 UTC that both are fixed
  and will be in the next release; the reply "covers the two findings only", so the question on his
  remaining list entries is still open. #29 adds bug 59 to his list.
- **Independently verified:** both PR heads and the merged state were built from source (Go 1.27.3
  in the existing `golang:1.26` image; no image built) and run offline on the two MPDs of #26. The
  false MPD-LL-CHUNKED and MPD-LL-SERVICEDESC errors and the MPD-PARSE abort are gone; the new
  MPD-IOP-DURATION-YM error fires. Evidence in the owner's assets.
- The Conformance Software is unchanged since 59d220b (2026-10-23); no maintainer has replied to any
  of #777 to #794.
- Recommended: post the short #26 comment (thanks, independent confirmation, the list question left
  open without pressing); hold the #794 comment until a maintainer reply or a concrete first vector
  set.

### Tool defects (FFmpeg, GPAC)

| ID | Defect | Re-check 2026-12-25 | Channel |
|---|---|---|---|
| C44 | FFmpeg `utc_timing_url` not XML-escaped | still present at FFmpeg master cb84069 (file byte-identical to the reviewed copy) | code.ffmpeg.org, **editor's account** |
| C50 | GPAC 64-bit `ProducerReferenceTime@presentationTime` printed with `%d` | still present at gpac master 372ac036 (line 3515); no duplicate issue | GitHub gpac/gpac (coordinator) |
| C51-a | FFmpeg MPD PRFT/PTO ignore `-output_ts_offset` | code unchanged | code.ffmpeg.org, editor's account, after C44 |
| C51-b | FFmpeg negative `prft` media_time | held: depends on V-10/V-20 | none |

### E3

| Defect | Current source | Status | Duplicates |
|---|---|---|---|
| E-L2V-1 live-to-VoD Period timing and PTO formula | DASH-IF-IOP master f5b3b22, `specs/live2vod/01-live2vod.inc.md` lines 38-39, 149-185 (same blob as the Campaign 10 record) | **still present** | none |
| E-TM-1 Timing Model `tkhd`/`mdhd` and 2^53 bound | Guidelines-TimingModel master 6202416, `22-Addressing.inc.md` line 51, `29-Misc.inc.md` lines 3-7 | **still present** | none (issue #1, closed, mentions a broken `tkhd` link only) |

The Campaign 10 patches still apply cleanly to the current files. The Timing Model draft also
proposes the line 5 bound change ("exceeding 2^53" to "exceeding 2^53 − 1"), flagged separately.

### E4

- The authoritative catalogue is the GitHub repository Dash-Industry-Forum/Identifiers (CSV files,
  PR-based), rendered at dashif.org/identifiers/profiles/. None of the four identifiers is listed.
- The registry writes the existing DASH-IF identifiers with `https://`, while IOP v4.3 and IOP v5
  Part 1 define them with `http://`. Proposed as a separate question to the maintainers (R-0); not
  changed.
- Proposed lines: dash-if-ondemand and dash-if-mixed (plus the v4.3 alias dash-if-mixed-ondemand)
  ready now; low-latency-live-v5 (with `www.`) after Part 4 publication or now with the r8
  reference; gap-free-v5 after Part 2 approval.

## 3. Handoffs

| To | Item |
|---|---|
| Coordinator | External actions in section 5 |
| Coordinator | Confirm the V-number allocations V-14 (profiles) and V-20 to V-24 (live) when merging, so that no number is used twice |
| Fidelity stream | F-6: Part 7 web edition biblio dates 23009-1 as 2026 with a non-catalogue address; the published PDF has it undated |
| Maintenance stream (Part 1) | F-1, F-2: Part 1 cites 14496-12:2021 and 23000-19:2022; errata candidates after a catalogue confirmation |
| Live stream (Part 4) | F-3, F-4: 23009-1:2020/Amd.1 inline citations; undated ISO BMFF biblio |
| Editor | Policy grant (section 8 of the ISO report); V-06 observation |

## 4. Commits and gates

| Commit | Content |
|---|---|
| d8e66f7 | ISO verification report, MPEG package, registry proposal, WG notice, this report |
| (follow-up commit on the same branch) | dashcheck reply and verification of the merged PRs; report sections renumbered |

Gates: all 15 rc=0 on d8e66f7 (outdir `scratchpad/c12/gates-coordination`), re-run on the branch
head after the follow-up commit (same outdir; result in the hand-back message). Only Markdown files
under `docs/editor-candidate/c12/` were added; no source, generated file or gate was touched.

## 5. External actions for the coordinator (none taken)

| # | Action | Target | Who |
|---|---|---|---|
| X-1 | Comment on dashcheck#26 (draft section 4) | https://github.com/tobbee/dashcheck/issues/26 | coordinator, recommended |
| X-2 | Comment on DASH-IF-Conformance#794 (draft section 5) | https://github.com/Dash-Industry-Forum/DASH-IF-Conformance/issues/794 | coordinator, conditional |
| X-3 | File E-L2V-1 | https://github.com/Dash-Industry-Forum/DASH-IF-IOP/issues/new | coordinator (authorized by E3) |
| X-4 | File E-TM-1 | https://github.com/Dash-Industry-Forum/Guidelines-TimingModel/issues/new | coordinator (authorized by E3) |
| X-5 | File the GPAC defect (D-2) | https://github.com/gpac/gpac/issues/new | coordinator |
| X-6 | File the FFmpeg escaping defect (D-1) | https://code.ffmpeg.org/FFmpeg/FFmpeg/issues/new | **editor's account** |
| X-7 | File the FFmpeg PRFT/PTO defect (D-3), after X-6 | same | **editor's account** |
| X-8 | Registry: issue R-0, then a PR with the "ready" lines | https://github.com/Dash-Industry-Forum/Identifiers | after editor review of the proposal |
| X-9 | Update the PR #131 body | https://github.com/Dash-Industry-Forum/IOPv5/pull/131 | coordinator, after integration (fill the placeholders) |
| X-10 | Send the WG review notice | DASH-IF WG channel | editor (deadline) |

## 6. Needs the editor

- Grant the standards library to IOPv5 (owner action; exact snippet in the owner's assets).
- File the FFmpeg reports from their code.ffmpeg.org account (X-6, X-7).
- Choose the review deadline for the WG notice, and the timing of the registry lines.
- No new normative ambiguity was found by this stream.
