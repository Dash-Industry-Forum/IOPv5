# Campaign 10, stream C (feature-coverage): report

Branch `campaign10/feature-coverage`, based on the integration head 34c82df (Part 11 0.2 and the open-question
recommendations). Commits are local; nothing was pushed. Part 13 moves to revision 0.4.

## 1. What changed

Commit: d470a32 (one commit).

- `docs/editor-candidate/feature-inventory-review.py`
  - **Assignments.** Every record now has exactly one assignment: `part`, `external`, `unsupported` or
    `future`. External records carry their specification (`ext`). Future records carry a target. Unsupported
    and future records carry a rationale.
  - **Check.** `check_dispositions()` enforces the assignment rules, and `--check` fails on any violation.
  - **Finding layer.** The campaign 10 review is applied as a layer of `U()` updates, one finding each, with
    the kinds assignment, stale, claim, status, resolved and open. The original records are unchanged, so each
    change can be traced.
  - **Part 11 requirements.** Part 11 requirements are traced: `INVENTORY_PARTS` = 2, 3, 4, 11; `OWN_ALL`
    covers the Part 11 clauses; `EXTRA_REQ` adds P11-R031.
  - **Agreement and verdict.** Each requirement gets an agreement class (agreed, editor-resolved or open),
    using the same reading as `part12_catalogue.py`. Each feature gets a coverage verdict: checked, specified,
    informative, by reference, not supported or future.
  - **New records.** Two records were added: `mpd-anchors` (temporal fragments) and `live-restart`. That
    brings the total to 184 features.
  - **New outputs.**
    - `docs/editor-candidate/c10/feature-coverage-matrix.csv`: one row per feature, with authority,
      requirement IDs, agreement, Part 12 statement IDs and classes, verdict, and target or rationale.
    - `docs/editor-candidate/c10/feature-coverage-matrix.md`: counts by assignment, verdict, category and part;
      the features not assigned to a part; the coverage gaps; and the findings by kind.
    - `specs/part13-feature-inventory/04-coverage-matrix.inc.md`: the Part 13 clauses `#coverage-matrix`,
      `#feature-assignments` and `#consistency-review`.
  - **Review table.** `feature-inventory-review.csv` gains the columns `assignment`, `authority` and
    `coverage_verdict`.
- Part 13 revision 0.4 (`.bs`, `01`, `03`):
  - The introduction now describes Part 13 as the living traceability document.
  - New "Assignment" field.
  - Status rule: a "should" counts as a restriction; a pure delegation does not.
  - Parts table: the Part 11 row is updated.
  - Extension table: the `cmcd`, `content-steering`, `mpd-patch` and `varsub` rows are updated.
  - Maintenance procedure rewritten, in eight steps.
  - Open editorial issues and change history updated.
- `tests/test_feature_inventory.py` (new, 8 tests) and a CI step in `.github/workflows/build.yml`. The tests
  check: one assignment per feature, the verdict rules, the matrix counts, that the IDs are known, that a
  missing rationale is rejected, and `--check`.
- Regenerated (by their tools, not by hand): `feature-inventory-review.csv`, `02-inventory-tables.inc.md`,
  `feature-coverage-check.md`, `docs/reconciliation/part12/feature-coverage.csv`, and Part 12
  `02-catalogue-crosswalk.inc.md` (A.4 now counts 184 features).
- **Sync loop.** `part12_catalogue.py` sync/generate and the review script were alternated; both were stable
  from the second pass. `part12_catalogue.py check`: 0 problems.

## 2. The 26 features without an authoritative home (task 1)

| Feature | Assignment | Authority, target or rationale | Status |
|---|---|---|---|
| `mpd-program-information` | part | P5#ad-if2-content-preparation | constrained |
| `mpd-metrics` | unsupported | IOP v5 defines no metrics reporting with the MPD Metrics element; client data reporting is by CMCD (P11#cmcd). | not addressed |
| `period-bitstream-switching` | future | Part 2 next revision: migrate or drop IOP v4.3 3.2.10 (Bitstream Switching Adaptation Sets) for CMAF switching sets; IOP v4.3 3.2.10 permits @bitstreamSwitching true with constraints; IOP v5 has no text and CMAF switching sets do not need it. | not addressed |
| `period-subset` | unsupported | No DASH-IF use case; IOP v4.3 has no Subset text; clients are not expected to restrict combinations by Subset. | not addressed |
| `rating-viewpoint` | part | P7#recommendations-for-track-selection | supported |
| `group` | external | ISO/IEC 23009-1, AdaptationSet@group (clause to be verified) | supported |
| `switching-signalling` | unsupported | Switching points follow from the CMAF switching set and SAP signalling (P2#mapping-considerations); no DASH-IF use case for the elements. | not addressed |
| `extended-bandwidth` | future | Part 2 next revision: decide with the bandwidth rule (P2#bandwidth-signalling); Variable-bitrate signalling interacts with the @bandwidth rule of Part 2; no DASH-IF text yet. | not addressed |
| `media-stream-structure` | unsupported | Not needed for CMAF switching sets (P2#mapping-considerations); no DASH-IF use case. | not addressed |
| `content-popularity-rate` | unsupported | No DASH-IF use case for client-side popularity hints in this edition. | not addressed |
| `supplementary-video` | future | Part 7 next edition (video), if a DASH-IF use case is brought; Later-edition video descriptor without a DASH-IF use case or text; edition of introduction not checked. | not addressed |
| `index-range-exact` | unsupported | Indexed addressing in IOP v5 uses SegmentBase@indexRange on the CMAF track file (P2#indexed-addressing); RepresentationIndex and @indexRangeExact have no DASH-IF use case. | not addressed |
| `failover-content` | part | P2#segment-addressing-features | excluded |
| `mpd-patching` | external | ISO/IEC 23009-1, MPD Patch (PatchLocation, patch document; clause to be verified) (pointer P11#mpd-patch) | constrained |
| `playback-restrictions` | future | Part 4 next revision (ServiceDescription, P4#ll-service-description); 6th-edition ServiceDescription element; no DASH-IF text or use case agreed. | not addressed |
| `multi-key` | future | Part 6 next edition (content protection); Later-edition feature; the published Part 6 assumes one content key per Adaptation Set (P6#Encryption), so support needs a Part 6 change. | not addressed |
| `alternative-media-presentation` | future | Part 5 next edition (server-guided ad insertion); 6th-edition alternative MPD events are the candidate signalling of server-guided ad insertion, which Part 5 lists as under study. | not addressed |
| `base-url-service-location` | external | ETSI TS 103 998 V1.1.1 (Content Steering), clause 5.2; ISO/IEC 23009-1 BaseURL@serviceLocation (pointer P11#content-steering) | supported |
| `request-params` | external | ISO/IEC 23009-1, flexible insertion of URL parameters (urn:mpeg:dash:urlparam:2014; RequestParam in the 2026 edition; clause to be verified) (pointer P11#url-parameters) | constrained |
| `cmcd` | external | CTA-5004, Common Media Client Data (edition to be verified); MPD ClientDataReporting in ISO/IEC 23009-1, 2026 edition (pointer P11#cmcd) | supported |
| `content-steering` | external | ETSI TS 103 998 V1.1.1 (Content Steering for DASH), clauses 5.2 and 7 (pointer P11#content-steering) | supported |
| `varsub` | external | ISO/IEC 23009-1, flexible insertion of URL parameters (clause to be verified) (pointer P11#url-parameters) | constrained |
| `mpd-chaining` | unsupported | DASH-IF ad insertion and content replacement use multi-Period MPDs and remote Periods (P5#ad-architectures); no use case for MPD chaining. | not addressed |
| `ari-tracks` | future | Part 4 next revision (low-latency adaptation), when a DASH-IF use case and tool support exist; 6th-edition track type for rate adaptation; no DASH-IF text, tool support not reviewed. | not addressed |
| `nonlinear-playback` | unsupported | No DASH-IF use case for interactive storylines in this edition. | not addressed |
| `edrap-esr` | future | Part 4 next revision, with fast switching (P4#ll-fast-switching); EDRAP/ESR address fast tune-in and random access, the topic of P4#ll-fast-switching (not specified in this edition). | not addressed |

The six placeholder or informative homes were assigned too:
- `trick-mode-attributes` → part, P11#trick-mode-adaptation-sets.
- `thumbnails` → part, P11#thumbnail-tile-signalling.
- `ll-multicast` → future, Part 4.
- `fast-switching` → future, Part 4 (L3D, EDRAP/ESR).
- `ad-insertion-sgai` → future, Part 5.
- `mpd-size-limits` → external, ETSI TS 103 285 (DVB-DASH), clause to be verified.

**Editions.**
- ETSI TS 103 998 V1.1.1 is the version that Part 11 cites.
- The CTA-5004 edition, the DVB-DASH clause and every ISO/IEC 23009-1 clause are marked "to be verified".
  No clause number was guessed.

## 3. Consistency of all records (task 2)

Every record was checked against the sources at 34c82df. Four read-only reviewers each took a quarter of the
records, quoted the source text as evidence, and I spot-checked their findings before applying them.

- 85 findings were recorded in Part 13 `#consistency-review`:
  - assignment: 30
  - claim: 24
  - status: 21
  - stale: 5
  - resolved: 2
  - open: 3
- 55 findings (all except the assignments) were fixed in Part 13. They include:
  - stale "placeholder" and "not covered" claims (Part 11 0.2, Part 4 0.7);
  - wrong modal strength (for example `mpd-profiles`, `role`, `availability-time-offset`,
    `service-description`, `explicit-addressing`);
  - status "supported" where a part adds shall or should rules (for example Part 6 robustness, output
    protection, key rotation, ECCP; audio codecs; `period-connectivity`; `presentation-time-offset`);
  - the `utc-timing` and `request-params` inconsistencies, which are now resolved.
- Open inconsistencies: 10 (7 found in this review), each with an action in another part (section 4).
- Every Pn#anchor resolves (the generator fails otherwise). No other part was edited, and no anchor fix was
  needed.
- **Part 12 coverage.** 128 features are "checked" (at least one active statement). 33 are "specified" with
  no statement: Part 6 (12, no statements by design so far), Part 11 (7), Parts 1, 5, 7, 8 and 10. The
  features homed in Parts 2 to 4 without a statement are `mpd-availability-end-time` and `mpd-min-buffer-time`
  (both informative).

## 4. Matrix counts (task 3)

- **Assignment (184 features):**
  - part: 156
  - external: 9
  - unsupported: 8
  - future: 11
- **Verdict:**
  - checked: 128
  - specified: 33
  - informative: 2
  - by reference: 2
  - not supported: 8
  - future: 11
- **Requirements:** 466 of the 466 active requirements of Parts 2, 3, 4 and 11 are traced to a feature.
- By category and by part: `docs/editor-candidate/c10/feature-coverage-matrix.md`.

## 5. Handoffs (not edited here)

- **Part 1 (published):**
  - The low-latency identifier is not listed or registered. This is E-P1-3 (OQ-14).
  - The DASH-IF ad content identifier is not listed in Annex A.
  - E-P1-5 (Part 11 scope) can now close: P11#scope and P11#url-parameters cover query and token mechanisms.
- **Part 2:**
  - State the alignment and SAP signalling for CMAF switching sets once (still not in revision 0.5).
  - Add general xlink rules.
  - Decide on bitstream switching: IOP v4.3 3.2.10 has text and IOP v5 has none.
  - Decide on `ExtendedBandwidth`.
  - P2#template-variables says "Part 4 requires `$Number$` or `$Time$`", but P4#ll-adaptation-set allows only
    `$Number$` with `@duration`. The wording should be made precise.
  - OQ-02 and OQ-03 (open-question stream).
- **Part 4:**
  - Decide which of the suggested presentation delay and `Latency@target` takes precedence (Issue in
    P4#presentation-delay, OQ-09).
  - Decide whether the update to static is subject to the MPD update constraints (Issue in
    P4#live-to-vod-transition, OQ-10).
  - Decide on an MPD-level against a Period-level ServiceDescription (OQ-08).
  - Future targets: `playback-restrictions`, `ari-tracks`, `edrap-esr`, `ll-multicast`, `fast-switching`.
- **Part 5 (published):** the ad content identifier is "may be annotated" in one place and "should contain"
  in another (P5#ad-if4d-ad-content-storage). Future target: `alternative-media-presentation` and
  `ad-insertion-sgai`.
- **Part 6 (published):** decide on MPD- and Period-level ContentProtection placement. `@ref`/`@refId` at
  Adaptation Set level is already permitted. Future target: `multi-key`.
- **Part 7 (published):** E-P7-1 is already prepared on the maintenance branch (`cmaf-video-profiles`).
- **Part 10 (published):** `@contentType="meta"` is not allowed by the 2022 and 2026 MPD schemas (Issue in
  P11#specific-metadata-tracks). This is an erratum or next-edition candidate, possibly with an MPEG question.
- **Part 12:**
  - Allocate `P12-11-*` statements for P11-R001 to P11-R033 (`part11-to-part12-handoff.md`). This turns 7
    "specified" Part 11 features into "checked".
  - Add `NO_STATEMENT` reasons for `mpd-availability-end-time` and `mpd-min-buffer-time`; Annex A.4 still
    shows "()".
  - Move `P12_FEATURES` and `EXTRA_REQ`, which now includes P11-R031, into `feature_ids`.
- **Verification tasks:**
  - the CTA-5004 edition;
  - the DVB-DASH MPD-limit clause;
  - the ISO/IEC 23009-1 clauses of `group`, `mpd-patching`, `request-params`, `varsub` and `mpd-anchors`.

## 6. Gates

`gates.sh` (15 gates mirroring `.github/workflows/build.yml`), outdir a local scratch folder: all 15 rc=0 (workflows, release_gate, restore, links, inventory_check, inventory_tests, part02_inventory, build, build_template, mpd, poc, schema, mcp, part12_catalogue, part13_inventory). After a final wording change in `01-feature-inventory.inc.md`, the Part 13 strict build (plain and template), `check_links.py`, `--check` and `tests/test_feature_inventory.py` (8 tests) were rerun: all pass.

Part 13 PDF: `part13-feature-inventory-0.4.pdf` in the campaign 10 asset folder (outside the repository) (40 pages, template build; SHA-256 in `SHA256SUMS` there). Not visually reviewed page by page (no PDF renderer available); the wide matrix tables should be checked in the publication review.

## 7. Open items and decisions for the editor

- **Assignments.** The assignments of the 26 features are editor's-candidate proposals. Decision points:
  - "unsupported" for `mpd-metrics`, `period-subset`, `switching-signalling`, `media-stream-structure`,
    `content-popularity-rate`, `index-range-exact`, `mpd-chaining` and `nonlinear-playback`;
  - `group` as external, used with its ISO/IEC 23009-1 meaning.
- **Status rule.** A "should" now counts as constrained, and a pure delegation counts as supported. This
  changed 21 statuses, including the audio codec profiles and Part 6.
- **`varsub` and `request-params`.** Both are kept as separate records with the same authority, so the IDs stay
  stable. Merging them is an editor choice.
- **Not done:**
  - No Part 12 statements were added; IDs come from the ledger and belong to the Part 12 stream.
  - `handoff-p13.md` was not rewritten. Section 5 above supersedes its open items.
