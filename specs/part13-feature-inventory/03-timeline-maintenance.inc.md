# DASH core feature timeline (ISO/IEC 23009-1 editions) # {#dash-core-feature-timeline}

This clause lists DASH features by the first edition of ISO/IEC 23009-1 whose published
MPD schema contains them, up to ISO/IEC 23009-1:2026 (6th edition). "Schema" in the
"Checked" column means that the edition was checked against the MPD schemas that MPEG
publishes for each edition ([DASHSchema](https://github.com/MPEGGroup/DASHSchema)); "via
2nd Amd 1" means that an amendment added the feature before that edition. The schemas are
not the edition texts, which have not been checked, and no clause numbers are given. The
timeline identifiers are those of the earlier seed inventory; the last column
gives the inventory record.

<table class="data">
  <thead>
    <tr>
      <th>Timeline ID</th>
      <th>Feature</th>
      <th>Edition introduced</th>
      <th>Checked</th>
      <th>Inventory record</th>
    </tr>
  </thead>
  <tbody>
    <tr><td><code>utc-timing</code></td><td>UTCTiming</td><td>3rd</td><td>Schema; via 2nd Amd 1</td><td><a href="#feature-utc-timing"><code>utc-timing</code></a></td></tr>
    <tr><td><code>preselections</code></td><td>Preselections</td><td>3rd</td><td>Schema</td><td><a href="#feature-preselection"><code>preselection</code></a></td></tr>
    <tr><td><code>random-access-signalling</code></td><td>RandomAccess signalling</td><td>3rd</td><td>Schema</td><td><a href="#feature-switching-signalling"><code>switching-signalling</code></a></td></tr>
    <tr><td><code>switching-signalling</code></td><td>Switching signalling</td><td>3rd</td><td>Schema</td><td><a href="#feature-switching-signalling"><code>switching-signalling</code></a></td></tr>
    <tr><td><code>labels-group-labels</code></td><td>Labels and Group Labels</td><td>3rd</td><td>Schema</td><td><a href="#feature-labels"><code>labels</code></a></td></tr>
    <tr><td><code>service-description</code></td><td>Service Description</td><td>4th</td><td>Schema</td><td><a href="#feature-service-description"><code>service-description</code></a></td></tr>
    <tr><td><code>initialization-set-group-presentation</code></td><td>Initialization Set / Group / Presentation</td><td>4th</td><td>Schema</td><td><a href="#feature-initialization-set"><code>initialization-set</code></a></td></tr>
    <tr><td><code>producer-reference-time</code></td><td>Producer Reference Time</td><td>4th</td><td>Schema</td><td><a href="#feature-producer-reference-time"><code>producer-reference-time</code></a></td></tr>
    <tr><td><code>leap-seconds</code></td><td>Leap seconds</td><td>4th</td><td>Schema</td><td><a href="#feature-leap-seconds"><code>leap-seconds</code></a></td></tr>
    <tr><td><code>content-popularity-rate</code></td><td>Content Popularity Rate</td><td>4th</td><td>Schema</td><td><a href="#feature-content-popularity-rate"><code>content-popularity-rate</code></a></td></tr>
    <tr><td><code>failover-content</code></td><td>Failover Content Signalling</td><td>4th</td><td>Schema</td><td><a href="#feature-failover-content"><code>failover-content</code></a></td></tr>
    <tr><td><code>availability-time-offset</code></td><td>Availability Time Offset</td><td>2nd/4th</td><td>Schema: 2nd. "4th" not checked</td><td><a href="#feature-availability-time-offset"><code>availability-time-offset</code></a></td></tr>
    <tr><td><code>mpd-content-protection</code></td><td>MPD/Period-level ContentProtection</td><td>5th</td><td>Schema</td><td><a href="#feature-mpd-level-content-protection"><code>mpd-level-content-protection</code></a></td></tr>
    <tr><td><code>mpd-patching</code></td><td>MPD Patching</td><td>5th</td><td>Schema; via 4th Amd 1</td><td><a href="#feature-mpd-patching"><code>mpd-patching</code></a></td></tr>
    <tr><td><code>resync</code></td><td>Resynchronization</td><td>5th</td><td>Schema; via 4th Amd 1</td><td><a href="#feature-resync"><code>resync</code></a></td></tr>
    <tr><td><code>extended-bandwidth</code></td><td>Extended / variable bitrate bandwidth signalling</td><td>5th</td><td>Schema</td><td><a href="#feature-extended-bandwidth"><code>extended-bandwidth</code></a></td></tr>
    <tr><td><code>output-protection</code></td><td>Output protection + robustness</td><td>5th</td><td>Schema; via 4th Amd 1</td><td><a href="#feature-output-protection"><code>output-protection</code></a>, <a href="#feature-robustness"><code>robustness</code></a></td></tr>
    <tr><td><code>container-profiles</code></td><td>Container profile signalling</td><td>5th</td><td>Schema</td><td><a href="#feature-container-profiles"><code>container-profiles</code></a></td></tr>
    <tr><td><code>content-steering</code></td><td>Content Steering</td><td>6th</td><td>Schema</td><td><a href="#feature-content-steering"><code>content-steering</code></a></td></tr>
    <tr><td><code>segment-sequences</code></td><td>Segment Sequences</td><td>6th</td><td>Schema</td><td><a href="#feature-segment-sequences"><code>segment-sequences</code></a></td></tr>
    <tr><td><code>duration-patterns</code></td><td>Duration Patterns</td><td>6th</td><td>Schema</td><td><a href="#feature-segment-timeline-extensions"><code>segment-timeline-extensions</code></a></td></tr>
    <tr><td><code>cmcd-reporting</code></td><td>CMCD reporting via Service Description</td><td>6th</td><td>Schema</td><td><a href="#feature-cmcd"><code>cmcd</code></a></td></tr>
    <tr><td><code>playback-restrictions</code></td><td>Event &amp; playback restrictions</td><td>6th</td><td>Schema</td><td><a href="#feature-playback-restrictions"><code>playback-restrictions</code></a></td></tr>
    <tr><td><code>request-params</code></td><td>Improved query parameters / header extensions</td><td>6th</td><td>Schema</td><td><a href="#feature-request-params"><code>request-params</code></a></td></tr>
    <tr><td><code>alternative-media-presentation</code></td><td>Alternative Media Presentations + insertion/replacement events</td><td>6th</td><td>Schema</td><td><a href="#feature-alternative-media-presentation"><code>alternative-media-presentation</code></a></td></tr>
    <tr><td><code>supplementary-video</code></td><td>Supplementary video services + descriptor</td><td>5th/6th</td><td>Not checked</td><td><a href="#feature-supplementary-video"><code>supplementary-video</code></a></td></tr>
    <tr><td><code>edrap-esr</code></td><td>Main and External Stream Representations (EDRAP/ESR)</td><td>6th</td><td>Not checked</td><td><a href="#feature-edrap-esr"><code>edrap-esr</code></a></td></tr>
  </tbody>
</table>

<div class="note" role="note">
  <p>Rows marked "Not checked" have no evidence in the schemas, and no row was checked
  against the edition texts. Segment-format and profile additions (for example the ISO
  BMFF Advanced Linear, List and Single-Period Static profiles), Addressable Resource Index
  (ARI) tracks, nonlinear playback and multi-key encryption are not in this table; they
  have inventory records without edition information.</p>
</div>

# Executable examples # {#executable-examples}

Executable examples are maintained separately from feature definitions and point back to
the features they cover. The registry is `tests/executable-examples.yaml`. Its feature
identifiers are the record identifiers of this inventory; the generator of the inventory
fails if one of them is unknown.

<table class="data">
  <thead>
    <tr>
      <th>Example ID</th>
      <th>Covered feature IDs</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><code>part04-ll-basic</code></td>
      <td><code>dynamic-mpd-live</code>, <code>low-latency-live</code>, <code>service-description-latency</code>, <code>cmaf-chunked-delivery</code>, <code>availability-time-offset</code></td>
    </tr>
    <tr>
      <td><code>part04-ll-ultra</code></td>
      <td><code>dynamic-mpd-live</code>, <code>low-latency-live</code>, <code>service-description-latency</code>, <code>cmaf-chunked-delivery</code>, <code>availability-time-offset</code></td>
    </tr>
    <tr>
      <td><code>part04-ll-segtimeline</code></td>
      <td><code>dynamic-mpd-live</code>, <code>low-latency-live</code>, <code>service-description-latency</code>, <code>cmaf-chunked-delivery</code>, <code>availability-time-offset</code>, <code>explicit-addressing</code></td>
    </tr>
    <tr>
      <td><code>part04-ll-utc</code></td>
      <td><code>dynamic-mpd-live</code>, <code>low-latency-live</code>, <code>service-description-latency</code>, <code>cmaf-chunked-delivery</code>, <code>availability-time-offset</code>, <code>utc-timing</code></td>
    </tr>
  </tbody>
</table>

The positive and negative example MPDs of Parts 2, 3, 4, 5 and 9 (in the
<code>examples</code> folder of each part) are tested by the repository validators; their
statements are counted in the "Part 12 statements" column of the inventory through the
Part 12 check catalogue.

# Maintenance workflow # {#maintenance-workflow}

This part is maintained as a living coverage and traceability document. The records and
the assignments are curated; everything else is generated and checked.

1. **When a part changes.** Change the feature records in
    `docs/editor-candidate/feature-inventory-review.py` when a part adds, moves or removes
    a feature, its home or its constraints. Record the change with a finding (`U()`, with
    the kind assignment, stale, claim, status, resolved or open) so that
    [[#consistency-review]] shows it. Give every new feature exactly one assignment: a
    home anchor (part), an external specification with its edition or "edition to be
    verified" (external), or a one-line rationale and, for a future enhancement, its
    target part. Do not copy requirements into this part; point to the owning clause.
2. **Regenerate.** Run `python docs/editor-candidate/feature-inventory-review.py`. It
    checks every anchor reference against the built sources of the parts and every
    assignment (missing home, external reference, target or rationale; status that does
    not fit the assignment), traces the requirement identifiers of Parts 2, 3, 4 and 11
    and the active Part 12 statements, and writes the review table
    `docs/editor-candidate/feature-inventory-review.csv`, the clauses [[#feature-inventory]]
    and [[#coverage-matrix]] of this part, the coverage check
    `docs/editor-candidate/feature-coverage-check.md`, and the matrix
    `docs/editor-candidate/c10/feature-coverage-matrix.csv` with its summary
    `feature-coverage-matrix.md`. With `--check` it fails if one of them is out of date
    (CI runs it); `--summary` prints the counts.
3. **Part 12.** Run `python tools/conformance/part12_catalogue.py sync` and `generate`,
    which read the review table, then the generator of step 2 again, until both
    `--check` and `part12_catalogue.py check` pass. Part 12 statement identifiers come
    from the append-only ledger of Part 12; they are never assigned here.
4. **Review the verdicts.** A feature that is "specified" has requirements but no active
    Part 12 statement: propose a statement to Part 12. A feature that is "informative"
    has a home without a requirement: confirm that this is intended. Features that are
    "not supported" or "future" are reviewed at each revision of their target part.
5. **Tests.** `python tests/test_feature_inventory.py` checks the invariants of the
    matrix (one assignment per feature, verdict counts, generated files up to date).
6. **Executable examples.** Link executable examples to feature identifiers with
    `covers_features` in `tests/executable-examples.yaml`, and validate their URLs with
    `python tools/validation/check_executable_examples.py tests/executable-examples.yaml`.
7. **Reference tools.** Use dash.js and livesim2 as support lenses, not as feature
    definitions. The dash.js sample catalog can be normalized with a sample extraction
    tool before it is compared.
8. **Editions.** Keep the edition lists of the seed inventory
    consistent with the MPD schemas (`tools/reconciliation/check_dash_editions.py`).
    External specifications marked "edition to be verified" or "clause to be verified"
    are verification tasks; replace the mark only after the edition or clause has been
    checked against the published document.

# External feature reviews # {#related-feature-reviews}

Other organizations review DASH features for their deployments; for example, DVB has
reviewed the additions to ISO/IEC 23009-1 from the 3rd edition onward. Such reviews are
inputs to this inventory. Their assessments are not DASH-IF positions and are not
reproduced here; the features they name have inventory records, mostly in
[[#inventory-later]] and with the status "not addressed".

# Open editorial issues # {#open-editorial-issues}

- The seed inventory uses the record identifiers but still holds its
    seed records and the edition list separately from this review; it could be generated
    from the review table.
- The open inconsistencies of [[#cross-part-inconsistencies]] and the coverage gaps of
    `docs/editor-candidate/feature-coverage-check.md` are to be resolved in the owning
    parts.
- The Part 11 requirements (P11-R001 to P11-R033) have Part 12 statements (P12-11-*,
    Part 12 revision 0.10); the Part 11 features are now "checked".
- The editions of CTA-5004 and of DVB-DASH, and the ISO/IEC 23009-1 clauses of the
    features assigned to ISO/IEC 23009-1, are to be verified.
- The reference-tool lens has not been checked against current dash.js and livesim2
    versions.

# Change History # {#change-history}

<table class="data">
  <caption>Part 13 change history.</caption>
  <thead><tr><th>Version<th>Date<th>Change
  <tbody>
    <tr><td>0.6<td>2026-12-26<td>Campaign 12 supplement, editor decision D3: Annexes Y and Z are not part of the published Part 1 version 5.0.0 and are no longer in its web edition. The references to Part 1 Annex Y go to the published clause 7 (<code>mpd-profiles</code>, <code>mpd-descriptors</code>), and the home of <code>mime-codecs</code> moves from Part 1 Annex Y.2.2 to Part 7 (the constraints are in the media parts); three "stale" findings record this.
    <tr><td>0.5<td>2026-12-26<td>Campaign 12: editor decisions implemented. Decision Q3: <code>content-type</code> and <code>timed-metadata</code> record <code>@contentType</code> <code>application</code> for timed metadata Adaptation Sets (technical correction of Part 10, not yet published); the inconsistency is resolved. The features whose open question became a note "ISO verification pending" name the note and its V-number instead of an Issue (<code>producer-reference-time</code>, <code>edit-lists</code>, <code>live-to-vod</code>, <code>template-variables</code>, <code>explicit-addressing</code>, <code>mpd-anchors</code>). Coverage matrix regenerated with the Part 12 classes of FR-03. Campaign 12 review fixes: the assignment "not supported in IOP v5" states that it is not a prohibition in MPEG-DASH (qualification B1-1); records and matrix regenerated with the Part 3 and Part 4 requirements and the Part 12 statements of the review fixes.
    <tr><td>0.4<td>2026-12-25<td>Coverage and traceability review at commit 34c82df (Part 2 0.5, Part 3 0.4, Part 4 0.7, Part 11 0.2, Part 12 0.9). Every feature has an assignment (IOP v5 part, external specification, not supported, future enhancement); the 26 features without a home and the six placeholder homes are assigned. Added the feature coverage matrix (requirement identifiers of Parts 2, 3, 4 and 11, Part 12 statements, coverage verdict), the consistency review of all records, the records <code>mpd-anchors</code> and <code>live-restart</code>, and the maintenance procedure. Consolidation: Scope, References and Terms clauses added (informative companion); workspace paths removed from the visible text; the Part 11 features are checked by the new Part 12 statements P12-11-*.
    <tr><td>0.3<td>2026-12-24<td>Review of the parts at commit 758338b (Part 2 0.4, Part 3 0.3, Part 4 0.6, Part 12 0.8). Homes moved to the new anchors (Timing Model, addressing, availability, gaps and clock synchronization in Part 2; live-to-ondemand in Part 3; robustness, live-to-VoD and MPD update constraints in Part 4). CMAF exceptions and exclusions follow Part 2. Part 12 statements counted without retired statements and with the catalogue feature identifiers. Inconsistencies marked resolved, open or new. Added the coverage check. Seed and executable-example identifiers aligned with the records.
    <tr><td>0.2<td>2026-12-24<td>Feature inventory review (editor direction A): one record for each DASH feature, with support status, home anchor, constraints, CMAF exceptions, coverage and Part 12 checks, generated from the review table. Corrected homes: MPD Patching, CMCD and Content Steering have no IOP v5 text; LCEVC is in Part 7. Added the list of cross-part inconsistencies. Removed the reproduction of an external feature review and the link to an external working document. Fixed the paths of the maintenance commands.
    <tr><td>0.1<td>2026-08-12<td>Initial seed inventory.
</table>
