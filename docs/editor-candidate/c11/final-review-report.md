# Campaign 11: independent final review of the integrated specification

Stream "final review", branch `campaign11/final-review`, based on the integration head dc8c258.
Scope: the 12 parts and the informative Feature Inventory (`specs/`), and the build of dc8c258
(HTML and PDF of the gates run). Out of scope, handled by other streams: `rag/` paths and the
Part 1 Annex Z wording, release simulations, the editor decision document, and the 38 pending
recommendations of `campaign11/recommendations` (not read, not applied).

## 1. Method

1. **Generators in check mode.** `tools/reconciliation/requirements_inventory.py all check`
   (Parts 2, 3, 4, 11: 153, 26, 254 and 33 active requirements, 0 problems),
   `tools/conformance/part12_catalogue.py check` (0 problems) and
   `docs/editor-candidate/feature-inventory-review.py --check` (rc 0). After the changes of this
   branch, `part12_catalogue.py sync`, `generate` and `check`, the feature inventory review and the
   requirement inventory check were run again: no generated file changed.
2. **Published parts (1, 5, 6, 7, 8, 9, 10).** `tools/reconciliation/compare_published.py` was run
   again on each published PDF (Part 1 5.0.0, Part 5 5.0.0, Part 6 5.1.0, Part 7 5.1.0, Part 8 5.1.0,
   Part 9 5.0.0, Part 10 5.0.0) against the HTML of the dc8c258 build. Every "changed" or "missing"
   modal sentence was checked against the part's `differences.md`. The fresh CSVs were compared with
   the committed `docs/reconciliation/partNN/*.csv`. The headings of each web edition were compared
   with the published clause list, to find added clauses that a modal-sentence comparison cannot see.
3. **Placeholders.** The text of every built HTML page (scripts and styles removed) was searched for
   TODO, TBD, XXX, FIXME, "Error! Reference source not found", "clause 0", `[[`, `]]`, "to be
   verified" and notes to authors. Every Issue box was extracted and checked against
   `OPEN-QUESTIONS.md`. Empty clauses, tables with fewer than two rows, links to missing anchors
   (in the same part and across parts) and missing images were searched by script.
4. **Identifiers.** Every requirement ID (P2/P3/P4/P11-Rnnn) and every Part 12 statement ID cited in
   `specs/` was checked against the inventories and the catalogue (exists, active or explicitly
   called retired or replaced). Independently of the generator, each active Part 12 statement was
   compared with its requirement: requirement retired, fingerprint, keyword strength against
   severity, class against the requirement status.
5. **Cross-part reading.** The requirement texts of Parts 2, 3, 4 and 11 were collected and read by
   topic (UTCTiming and clock synchronisation, template variables, availability time offset and
   complete, ServiceDescription and `Latency`, `MPD@minimumUpdatePeriod`, indexing and `sidx`,
   events, time shift buffer and presentation delay, Period timing, trick modes and thumbnails),
   then the related clauses of Parts 5 and 10 and the Feature Inventory records were read against
   them. Profile identifiers were collected from all sources and compared.
6. **Candidate keyword changes.** `git diff c76865f dc8c258 -- specs/` (Campaign 11 changes) was
   read for keyword changes; earlier changes are covered by the inventories' history.

## 2. Findings

| ID | Category | Part / clause / anchor | Finding | Evidence | Action |
|---|---|---|---|---|---|
| FR-01 | contradiction | P4 `#live-to-vod-offering` (P4-R230); P11 `#trick-mode-live-to-vod` (P11-R016) | Part 4 requires the converted on-demand MPD to keep the live template variables for the Segment URLs; Part 11 recommends that Trick-Mode Adaptation Sets of the same converted service use one Segment per Period and indexed addressing, which has no template | P4: "The same template variables (`$Number$` or `$Time$`) as in the live service **shall** be used, so that the Segment URLs remain the same." P11: "If a live service is converted to an on-demand service (Part 4), its Trick-Mode Adaptation Sets **should** be offered with one Segment per Period and indexed addressing (Part 2)." Both agreed (live2vod; IOP v4.3) | For the editor |
| FR-02 | contradiction | P10 `#inband-mpd-update` (published 5.0.0); P4 `#live-mpd-update-constraints` (P4-R273) | Part 10 permits an MPD update to introduce a new InbandEventStream; Part 4 requires a Representation of an existing Period to keep functionally equivalent attributes and elements. Whether adding an InbandEventStream to an existing Period is permitted is not stated | P10: "In an MPD update, a new `InbandEventStream` element **may** be introduced to request the DASH client start processing the corresponding inband emsgs." and "An MPD update **may** add or remove an event scheme". P4: "A Representation of an existing Period **shall** keep functionally equivalent attributes and elements and functionally identical Segments with the same indices as the Representation with the same `@id` in the previous MPD" | For the editor |
| FR-03 | contradiction | Part 12 classes of 20 Part 4 statements; `tools/conformance/part12_catalogue.py` `classify()` | Part 12 says the class "is derived from the status of the requirement in the requirement inventory of its part" and "changes only through the annotations of its inventory". For Part 4 the status is the `disposition` column of `part04_annotations.tsv`, but `classify()` reads the `agreement` field, which Part 4 derives from the source (r8, v43, l2v). 20 requirements with status editor-resolved therefore have statements of class agreed | P4-R061 → P12-4-MPD-16; P4-R083 → MPD-27; P4-R106 → MPD-45; P4-R113 → SEG-04; P4-R114 → SEG-05; P4-R115 → SEG-06; P4-R143 → CLI-34, CLI-75; P4-R156 → CLI-42; P4-R202 → XV-35; P4-R213 → MAN-48; P4-R220 → MAN-51; P4-R232 → MPD-68; P4-R234 → MPD-70; P4-R241 → MAN-59; P4-R242 → MAN-60; P4-R243 → CLI-61; P4-R260 → MPD-79; P4-R261 → MPD-80; P4-R264 → CLI-68 (20 statements, 19 requirements). Example: P4-R260 annotation "r8 9.X.4.5 item 5a ... restated on the effective value (direction D)", status editor-resolved; P12-4-MPD-79 class agreed, revision basis "editorial". Parts 2, 3 and 11 have no such mismatch | For the editor |
| FR-04 | missing | P3 `#ondemand-profile` (P3-R016, P3-R017); P11 `#thumbnail-tile-signalling` (P11-R022, P11-R023) | No text says how a Thumbnail Tile Adaptation Set is offered in content that claims the DASH-IF On-Demand Profile. Part 3 requires indexed addressing for each Representation of the claim; Part 11 requires `SegmentTemplate` with `$Number$` and no Initialization Segment. The Part 3 Note leaves out only Adaptation Sets whose `@profiles` does not include the identifier | P3: "Each Representation **shall** contain one Segment that complies with the Indexed Self-Initializing Media Segment format ... and **shall** use indexed addressing". P11: "The Thumbnail Tiles **shall** be addressed with a SegmentTemplate that uses the `$Number$` template variable and `@duration` ...; a SegmentTimeline and the `$Time$` template variable **shall not** be used." No Part 11 example combines thumbnails with `dash-if-ondemand` | For the editor |
| FR-05 | normative change | P7 web edition, Annex A, `#document-status` | The web edition has a subclause "Document Status" with an open-issues table and the sentence "The following topics may be progressed in later versions of Part 7:" before the change history. The published 5.1.0 Annex A contains only the change history. `docs/reconciliation/part07/differences.md` and `README.md` do not record the addition (only `additions.csv` lists the sentence as "missing") | Published PDF p. 17: "Annex A (informative): Change History" followed directly by the table. Source `specs/part07-video/07-video.inc.md` lines 486 to 503 | For the editor (record as a deliberate addition, or remove it from the web edition) |
| FR-06 | placeholder | P12 `#conformance-check-classes` | The example of a statement held experimental by an open register item named `P12-4-XV-42`, which is retired and replaced by `P12-2-SEG-04` | `OPEN-QUESTIONS.md` section 4: "P4-R257 is retired ... P12-4-XV-42 is replaced by P12-2-SEG-04"; catalogue: P12-4-XV-42 retired, `replaced_by` P12-2-SEG-04 | Fixed in 576624d (see section 4) |
| FR-07 | missing | P12 Annex, table of test assets, row "MPD snapshot validity and content add/remove rules" | The row cited the retired P4-R033 | P4-R033 retired: "replaced by the two IOP v4.3 4.4.3.1 publication deadlines (new identifiers)", which are P4-R270 and P4-R271 | Fixed in 576624d: P4-R033 replaced by P4-R270, P4-R271 |
| FR-08 | normative change (record) | `docs/reconciliation/part01/differences.md` rows 1, 3, 4; `part09/differences.md` rows 2 to 4 | The records still said that the last IPR disclaimer paragraph, the Foreword and the published modal-verbs wording are missing from the shared front matter. Commit 16c6ea5 restored them two minutes after the records were written; the fresh comparison finds these sentences identical | `specs/_boilerplate/ipr.inc.md` lines 39 to 60; compare_published: Part 1 46 of 46, Part 9 36 of 36 modal sentences identical | Fixed in 576624d (rows marked "Resolved (16c6ea5)"); the web editions are unchanged |
| FR-09 | normative change (record) | `docs/reconciliation/part{01,05,07,08,09,10}/requirements.csv`, `additions.csv`; READMEs of Parts 5, 7, 9 | The committed comparison outputs still list R002 (address of the IPR policy) as "changed". Since the per-part `ipr_address` of `publication/parts.yaml`, the web editions print the published address, and the fresh comparison finds R002 identical. The counts in the READMEs are one "changed" too high (Part 5 "264 identical, 4 changed" is now 265 and 3; Part 7 "68 identical, 5 changed" is now 69 and 4; Part 9 "35 are identical" is now 36) | Fresh outputs in the reviewer's scratch folder; diff limited to the R002 row and the matching additions row | Hand-off (regenerate with `compare_published.py` and update the counts; not done here, because the files are tool outputs that the errata stream also uses) |
| FR-10 | placeholder | Published web editions: P1 Annex A (1 "Error! Reference source not found"), P5 4.3 and 5.7 (2 "Error! Reference", 7 "clause 0"), P6 4.3 (1 "clause 0") | Field-error text of the published PDFs, reproduced as published | Already errata items E-P1-1, E-P5-1 to E-P5-5, E-P6-8 in `c11/ERRATA-REVIEW.md` | Errata list (already listed); web editions not changed |
| FR-11 | placeholder | Issue boxes: P2 `#producer-reference-time`, `#template-variables`, `#explicit-addressing`; P4 `#presentation-delay`, `#live-to-vod-transition`, `#ll-adaptation-set`, `#ll-prft-linkage`; P11 `#specific-metadata-tracks`, `#mpd-patch`, `#mpd-anchors` | All 10 Issues correspond to questions open by decision: OQ-01, OQ-02, OQ-03, OQ-09, OQ-10, OQ-01 (Part 4 copy), OQ-07, OQ-17 (`@contentType` meta), OQ-15 (MPD Patch), OQ-16 (`#t=`). The P2 `#explicit-addressing`, P4 `#presentation-delay` and P4 `#ll-prft-linkage` Issues are replaced by recommendations T-07, T-12 and T-10, which are still pending | `OPEN-QUESTIONS.md` sections 1 and 2; `c11/EDITOR-REVIEW-PACKAGE.md` 2.6, 2.8, 2.10 | No defect at dc8c258 |
| FR-12 | placeholder | P11 `#mpd-anchors` (1), P13 (18) "to be verified" | Verification markers required by the rule "write 'clause to be verified'" | COMMON-BRIEF sources rule; `OPEN-QUESTIONS.md` section 5 | No defect |
| FR-13 | placeholder | `docs/editor-candidate/OPEN-QUESTIONS.md` summary table, rows OQ-16 and OQ-17 | The "interim rule" column still says "no text", while the detailed entries record Part 11 0.2 text (`#mpd-anchors`, `#restart`, `#url-parameters`, `#specific-metadata-tracks`) | Same file, sections OQ-16 and OQ-17, "Campaign 10 status" | Hand-off to the decisions stream (working document, not in the build) |
| FR-14 | contradiction | P2 `#clock-sync`; P4 `#live-sync-service`, `#ll-so-requirements` | Checked: the Part 4 low-latency list (`http-xsdate`, `http-iso`, `http-ntp`) is the Part 2 list with `http-ntp` admitted for low-latency services; the requirement of at least one UTCTiming is the same; P4-R064 (MPD without UTCTiming) is retired | P2-R026, P2-R137, P4-R063, P4-R083 | No defect |
| FR-15 | contradiction | P2 `#template-variables`; P4 `#ll-adaptation-set` | Checked: P2-R211 "should not contain both" (open) and P4-R101 "one of the two shall be present" agree with the interim rule of OQ-02 | OQ-02 | No defect |
| FR-16 | contradiction | P2 `#availability-time-offset`; P4 `#ll-chunked-as`, `#ll-segment-as`; P5 `#ad-if5-mpd-proxy-guidelines` | Checked: the bound on the effective `@availabilityTimeOffset` (P4-R260) applies to Low-Latency Chunked Adaptation Sets only; the Part 5 proxy setting of `@availabilityTimeOffset` on the BaseURL of an insertion Period to the opportunity duration is outside it and consistent with P2-R171 (one applying value per path) | P2-R169 to P2-R172, P4-R106, P4-R260, P4-R262 | No defect |
| FR-17 | contradiction | P2 `#index-segment-structure`; P3 `#ondemand-profile` | Checked: P3-R031 makes the Part 2 recommended `sidx` field values mandatory for the On-Demand Profile; the values are the same (`reference_type` 0, `starts_with_SAP` 1, `SAP_type` 1 or 2, `SAP_delta_time` 0) | P2-R192, P3-R018, P3-R031, P3-R033 | No defect |
| FR-18 | contradiction | Profile identifiers in Parts 1, 2, 3, 4, 13 | Checked: `http://www.dashif.org/guidelines/low-latency-live-v5` is spelled the same in P2 `#definitions`, P4 `#ll-so-general` and P13; `http://dashif.org/guidelines/dash-if-mixed` is the same in P1 Annex A, P2, P3 and P13, and the v4.3 spelling `dash-if-mixed-ondemand` appears only where P3-R037/P3-R038 deal with it | Grep of all `specs/` sources | No defect |
| FR-19 | contradiction | Part 12 statements against requirement text | Checked: every active statement cites an active requirement with the same fingerprint; no keyword-strength or severity mismatch; requirement and statement IDs cited in prose exist (retired ones are cited as retired or replaced, apart from FR-06 and FR-07) | Independent script over `check-catalogue.csv` and the four inventories | No defect apart from FR-03, FR-06, FR-07 |
| FR-20 | missing | Feature Inventory against the parts | Checked: all `P<n>#anchor` pointers and cross-part links in the build resolve; sampled records (clock synchronisation and schemes, availability time offset and complete, ServiceDescription and `Latency`, low-latency profile, events, trick modes, thumbnails, profiles) match the text of the parts they cite | `feature-inventory-review.py --check`; link script over the build | No defect |
| FR-21 | normative change | Published web editions, modal sentences | Checked: apart from R002 (FR-09), every "changed" sentence is recorded: Part 5 R164, R185, R233 (line breaks, caption form); Part 7 R020, R021 (`@schemIdUri` corrected, #117, recorded as correction), R024, R026 (line break); Part 8 R076 (line break); Part 10 R015, R072 (caption numbers). Parts 1, 6 and 9 are identical. No sentence is missing | Fresh `requirements.csv` per part; `differences.md` per part | No defect |
| FR-22 | normative change | Candidate parts, Campaign 11 changes (c76865f..dc8c258) | Checked: no keyword was added, removed or changed. The only new sentence is T-28 in P4 `#live-to-vod-offering` (no keyword), recorded in the Part 4 change history | `git diff c76865f dc8c258 -- specs/` | No defect |
| FR-23 | placeholder | Built HTML of all parts | Checked: no TODO, TBD, XXX, FIXME, `[[`, `]]`, empty clauses, links to missing anchors or missing images. One table with a single row (P5 SCTE-35 example) is as published | Scripts over the dc8c258 build | No defect |

## 3. Counts

| Category | Findings | Fixed | For the editor | Errata list | Hand-off | No defect |
|---|---|---|---|---|---|---|
| contradiction | 9 (FR-01 to FR-03, FR-14 to FR-19) | 0 | 3 | 0 | 0 | 6 |
| missing | 3 (FR-04, FR-07, FR-20) | 1 | 1 | 0 | 0 | 1 |
| normative change | 5 (FR-05, FR-08, FR-09, FR-21, FR-22) | 1 | 1 | 0 | 1 | 2 |
| placeholder | 6 (FR-06, FR-10 to FR-13, FR-23) | 1 | 0 | 1 | 1 | 3 |
| **Total** | **23** | **3** | **5** | **1** | **2** | **12** |

## 4. Changes on this branch

Commit 576624d (the report itself is a second commit):

- `specs/part12-conformance-reference-tools/01-conformance.inc.md`: FR-06 (example `P12-2-SEG-04`,
  which replaces `P12-4-XV-42`) and FR-07 (P4-R033 replaced by P4-R270, P4-R271). Prose only; the
  catalogue, ledger, crosswalk and inventories are unchanged after `sync`/`generate`.
- `docs/reconciliation/part01/differences.md` rows 1, 3, 4 and `docs/reconciliation/part09/differences.md`
  rows 2 to 4: FR-08.

No web edition of a published part, no keyword, value or scope was changed.

## 5. For the editor

### FR-01 Trick modes after live-to-VoD conversion

- **Where.** P4 `#live-to-vod-offering`, P4-R230 (shall, agreed, live2vod); P11
  `#trick-mode-live-to-vod`, P11-R016 (should, agreed, IOP v4.3 4.10).
- **Options.** (a) Part 4: scope P4-R230 to Representations whose live Segments are reused, so that
  re-packaged Trick-Mode Adaptation Sets may use indexed addressing; (b) Part 11: state that P11-R016
  applies only when the trick-mode Representations are re-packaged, and otherwise the Segments keep
  the live template; (c) keep both and add a Note naming the precedence.
- **Affected.** P4-R230, P11-R016; statements P12-4-XV-37 (template variable against the live MPD)
  and the Part 11 trick-mode statements.

### FR-02 New InbandEventStream in an MPD update

- **Where.** P10 `#inband-mpd-update` (published 5.0.0, cannot be changed in the web edition); P4
  `#live-mpd-update-constraints`, P4-R273 (shall, agreed, IOP v4.3 4.4.3.3).
- **Options.** (a) Part 4: add that an InbandEventStream may be added to an existing Period as Part 10
  permits (an exception to "functionally equivalent elements"); (b) read Part 10 as applying to new
  Periods only and record it as an enhancement for the next Part 10 version; (c) ask the ISO/IEC
  23009-1 question first (clause to be verified).
- **Affected.** P4-R273, Part 10 5.0.0 `#inband-mpd-update` items 2 and "Efficiency" item 3.

### FR-03 Class of 20 Part 4 statements

- **Where.** `tools/conformance/part12_catalogue.py` `classify()` and the 20 statements listed in
  the findings table.
- **Options.** (a) Use the Part 4 status (`disposition`) for the class, as P12
  `#conformance-check-classes` says: the 20 statements become editor-resolved (still normative), each
  needs its direction (most annotations name it in `depends_on`, for example `dir-E`, which
  `direction_of()` does not read) and a revision; (b) keep "agreed" and change the Part 4 status of
  the 19 requirements to agreed where the change was editorial; (c) leave as is and record the
  exception in Part 12.
- **Affected.** P4-R061, R083, R106, R113 to R115, R143, R156, R202, R213, R220, R232, R234, R241 to
  R243, R260, R261, R264; Part 12 class counts.

### FR-04 Thumbnails in on-demand content

- **Where.** P3 `#ondemand-profile` (P3-R016, P3-R017) and P11 `#thumbnail-tile-signalling` (P11-R022,
  P11-R023).
- **Options.** (a) Part 3 or Part 11 Note: a Thumbnail Tile Adaptation Set in content that claims the
  DASH-IF On-Demand Profile signals its own `@profiles` and is not part of the claim; (b) exempt
  Thumbnail Tile Adaptation Sets from P3-R016 explicitly; (c) defer to the next revision of Part 3.
- **Affected.** P3-R016, P3-R017, P11-R022, P11-R023; P3 and P11 validators.

### FR-05 Part 7 Annex A "Document Status"

- **Where.** P7 web edition `#document-status` (`specs/part07-video/07-video.inc.md` lines 486 to 503).
- **Options.** (a) Record it in `docs/reconciliation/part07/differences.md` as a deliberate
  informative addition of the web edition; (b) remove it, so that Annex A is the published change
  history only (the open issues stay in the issue tracker).
- **Affected.** Part 7 web edition; no requirement.

## 6. Hand-offs and not done

- FR-09: regenerate the comparison outputs of Parts 1, 5, 7, 8, 9, 10 with `compare_published.py`
  and update the counts in the READMEs of Parts 5, 7 and 9 (errata or publication stream).
- FR-13: update the summary rows OQ-16 and OQ-17 of `OPEN-QUESTIONS.md` (decisions stream).
- Not done: a word-by-word reading of every candidate clause (sampled by topic, see the method); the
  PDF renderings (publication stream); keyword changes made before Campaign 11 were not re-audited
  beyond the inventories.
