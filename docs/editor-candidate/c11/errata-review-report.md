# Campaign 11, stream errata-review: report

Date 2026-12-25. Nothing is pushed, filed or published. All candidates are "not approved".

## 1. What was done

| Item | Branch | Commit | Result |
|---|---|---|---|
| Part 10 errata candidate 5.0.1-draft.1 (new) | `maintenance/part10-5.0.1-candidate` (from 87e50e9) | 62f2fa5 | 34 editorial corrections (E-P10-2 to E-P10-35); change list `docs/editor-candidate/c11/errata-part10-changes.md`, deferred items `enhancements-part10.md` (ENH-P10-1 to 16) |
| Part 5 candidate: E-P5-9 moved out | `maintenance/part05-5.0.1-candidate` | e52aac2 (on 73ab7ef) | Table 5 `Latency@target` '0' to 'O' is not mechanical ('0' means "shall be absent" elsewhere in the same column); now ENH-P5-11; source back to the published '0' |
| Consolidated errata review | `campaign11/errata-review` | this commit | `docs/editor-candidate/c11/ERRATA-REVIEW.md`; PDF in the owner's assets (campaign 11, `errata-review/`) |

Parts 1, 6 and 7: reviewed item by item; nothing moved out (branch heads unchanged: 6fd2feb, 5f6969d, 57239b1).

## 2. Part 10 decision on E-P10-1 (`@contentType="meta"`)

**Not editorial; not in the candidate.** The published item 5 of 9.2.5 and Examples 9-1, 9-2 use a
value that the `RFC6838ContentTypeType` enumeration of the MPD schemas does not contain (text, image,
audio, video, application, font), so an MPD following the text can never have been schema-valid.
But every correction changes a value that packagers write and validators and clients check, and the
choice of value is technical (editor decision T-03). Recorded as a technical erratum, normative
meaning changes: yes, with exact wording for options A (`application`, recommended), B (optional,
`application` if present) and C (keep `meta`, ask MPEG), in `enhancements-part10.md` section A.

## 3. Per-part counts (change-list rows)

| Part | Candidate | Editorial (in candidate) | Moved out in Campaign 11 | Deferred (enhancements) |
|---|---|---|---|---|
| 1 | 5.0.1-draft.1 | 19 | 0 | 12 |
| 5 | 5.0.1-draft.1 | 18 | 1 (E-P5-9 to ENH-P5-11) | 11 |
| 6 | 5.1.1-draft.1 | 21 | 0 | 4 |
| 7 | 5.1.1-draft.2 | 13 (12 of draft.1, numbered E-P7-d1.1 to .12 in the review, + E-P7-1) | 0 | 4 |
| 10 | 5.0.1-draft.1 | 34 | 1 (E-P10-1 to ENH-P10-1) | 16 |

Points kept but flagged for confirmation in the review (section 2.3): E-P5-1 (the 'M' then applies to
`BaseURL@availabilityTimeOffset`), E-P7-d1.9/10 (6.3.1/6.3.2 target chosen by subject, issue #111).

## 4. Verification of quoted wording

`build_review.py` (kept with the assets, folder `verify/`) resolves the files each `.bs` includes,
checks every previous wording against them at 87e50e9 and every proposed wording against the branch
head, and locates the previous wording in the published PDF. Result: 105 of 105 previous wordings
found (98 exact, 7 with the change list's `<br>` read as a line break), 105 of 105 proposed wordings
found, 100 of 105 located in the published PDF (the five not located are XML examples and
bibliography metadata), 12 of 12 annex blocks found exactly in the public source copies.
Per-item result: `verification.csv` in the assets.

## 5. Gates

Part 10 candidate (`gates.sh`, scratchpad `c11/errata/gates-p10`) and Part 5 after the move
(`gates-p5`): workflows, release_gate, restore, links, inventory_check, inventory_tests, build,
build_template, mpd, schema, mcp: rc=0. poc: rc=2, `tests/test_conformance_poc.py` does not exist on
the 87e50e9 base (not in that base's workflow). part02_inventory, part12_catalogue, part13_inventory:
skipped by `gates.sh` (files absent on this base). Strict and template builds of Parts 5 and 10:
warning-free; PDFs: Part 5 47 pages, Part 10 21 pages. Parts 1, 6, 7: Campaign 10 builds and PDFs are
of the same heads (SHA-256 checked against the Campaign 10 SHA256SUMS before copying).

This branch (`campaign11/errata-review`) adds only two documents under `docs/editor-candidate/c11/`.

## 6. Handoffs

1. Decisions/questions stream: E-P10-1 is T-03 with prepared options; E-P5-9 (ENH-P5-11) is a new small
   editor choice (proposed 'O' as in Table 2).
2. OPEN-QUESTIONS section 6 (coordinator): add "E-P10-1: technical erratum, not in candidate (Part 10
   5.0.1-draft.1 on `maintenance/part10-5.0.1-candidate`)"; E-P5-1 row: "E-P5-9 moved out".
3. Part 1 branch: `enhancements-part01.md` still calls ENH-P1-3 "pending the Part 11 stream", while
   OPEN-QUESTIONS records E-P1-5 as closed by Part 11 (no text change either way; not edited here).

## 7. Open items

- Editor approval of the five candidates; none is approved or published. Release steps (Revision,
  cover status in `publication/parts.yaml`, changelog) not prepared.
- ISO clause numbers in evidence cells remain "to be verified" (standards library not accessible);
  the `EventMessageEmtpyBox` spelling of Part 10 waits for a check of the box name in ISO/IEC 23001-18
  (ENH-P10-15).
- Filing E-L2V-1 and E-TM-1 upstream needs approval (Annexes A and B of the review).
