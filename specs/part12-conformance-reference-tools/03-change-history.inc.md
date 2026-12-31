<h2 class="no-num" id="change-history">Annex B (informative): Change History</h2>

<table class="data">
  <caption>Part 12 change history.</caption>
  <thead>
    <tr><th>Version<th>Date<th>Change
  <tbody>
    <tr>
      <td>0.1
      <td>Initial
      <td>Migrated from the Part 12 draft; reference-tool sections updated to current dash.js and the second-generation livesim2 (CMAF Ingest, SGAI, stateless URL parameters).
    <tr>
      <td>0.2
      <td>Reconciliation
      <td>Added initial Part 9 text-track conformance mapping for CMAF text profiles, text/video Adaptation Set signalling, CTA 608/708, IMSC1, chunks/gaps, and client selection.
    <tr>
      <td>0.3
      <td>Reconciliation
      <td>Added initial Part 5 ad-insertion conformance mapping covering IF-3 through IF-9 validator, dash.js, livesim2, and test-asset expectations.
    <tr>
      <td>0.4
      <td>Reconciliation
      <td>Added initial Part 2 core CMAF and timing model conformance mapping (10 features: Period timing, segment addressing, clock sync, availability window, MPD updates, period connectivity, timing constraints, forbidden techniques, segment loss, stand-alone text). Added initial Part 4 live service conformance mapping (5 features: dynamic service requirements, MPD snapshot validity, segment-based updates, UTCTiming, live client joining).
    <tr>
      <td>0.5
      <td>Reconciliation
      <td>Added initial Part 3 on-demand service conformance mapping (6 features: static presentation requirements, determinable duration, full period coverage, on-demand profile, wall-clock-independent availability, multi-Period on-demand).
    <tr>
      <td>0.6
      <td>Reconciliation
      <td>Added initial Part 7 video conformance mapping (6 features: adaptation set signalling, color space, H.264/AVC, H.265/HEVC, Codec Registry compliance, scan type). Added initial Part 8 audio conformance mapping (5 features: adaptation set signalling, HE-AACv2, E-AC-3/AC-4 AudioChannelConfiguration, MPEG-H 3D Audio, Codec Registry compliance).
    <tr>
      <td>0.7
      <td>Proposal (not agreed)
      <td>Editors' proposals PC-P12-01 to PC-P12-04: check classes and agreement status; check catalogue and statement identifiers; coverage of the Part 2, 3 and 4 candidate checks by the Conformance Validator (59d220bc), by agreement status, with candidate mappings separated from executed checks; description of the validator as reviewed. Proof of concept in `tools/conformance/`.
    <tr>
      <td>0.7.1
      <td>Editorial (example fix)
      <td>The <code>valid-*</code> example MPDs of Parts 2, 3 and 4 made schema-valid (5th and 6th edition): integer <code>AdaptationSet@id</code> and <code>ServiceDescription@id</code>, <code>UTCTiming</code> after <code>Period</code>, <code>MPD@publishTime</code> added to the live example. Validator outcomes unchanged. Note on schema validity versus IOP results added.
    <tr>
      <td>0.8
      <td>Editor's candidate (direction H)
      <td>Clause 3, conformance framework: statement model with stable IDs and revisions, conformance classes (agreed, editor-resolved, experimental), severity, specification editions, test vectors with SHA-256, executable checks, crosswalk to the DASH-IF Conformance Software and dashcheck, result vocabulary, reporting, maintenance. Replaces the proposals PC-P12-01 to PC-P12-04. Statement catalogue updated to Part 2 0.3, Part 3 0.3 and Part 4 0.5 (new, retired and changed requirement IDs); feature-level statements for Parts 5, 7, 8 and 9; dashcheck added to the tools; mapping tables updated to the editor's candidates. Annex A generated from the catalogue and the campaign 8 data. Followed by the Part 2 0.4 and Part 4 0.6 reconciliation: retired Part 4 IDs replaced by their Part 2 statements; producer reference time comparison settled by Part 2 (MPD-only checks warn beyond a 2 ms bound); `@availabilityTimeOffset` checks normative under P2-R171; LeapSecondInformation check gap recorded.
    <tr>
      <td>0.9
      <td>Editor's candidate (direction H; review fixes)
      <td>Independent review of Part 12 (R12-01 to R12-25) applied. Identifier ledger and the rule that a retired statement stays retired (P12-3-SEG-02 to -05 retired; P3-R031 checked by the new P12-3-SEG-10 to -13). Classes: agreed text changed in substance by an editor direction is editor-resolved (22 requirements of Parts 2, 3 and 4 reclassified through their annotations); informative Part 4 sentences with keyword markup and statements on the open item D-T-05 are experimental. Severity per check, and statements that mix shall and should split. Part 12 maps tool findings to outcomes (check table, mapping full, part or related; approximate methods give warn; every validator code linked; Part 5 and Part 9 validators linked to their feature-level statements). Verdict "incomplete" for reports with normative statements not run or inconclusive; report contents defined (catalogue revision, input SHA-256, editions, summary per class). Proof of concept: on-demand profile gating, not-run and inconclusive outcomes, three new vectors. One hash basis for vectors; positive vectors registered. Per-campaign snapshots; tool crosswalk on campaign 9 (commit c8ea0a8), with campaign evidence used only for statements whose revision has not changed. Edition rows generated from the parts (Part 2 0.5, Part 3 0.4, Part 4 0.7); feature traces for the statements of Parts 5, 7, 8 and 9.
    <tr>
      <td>0.10
      <td>Editor's candidate (direction H; campaign 10)
      <td>Conformance Software mapping of the 136 statements that campaign 9 left unassessed (code reading of 59d220b). Real-media test vectors (40: 13 conforming, 27 with one documented defect each) for on-demand indexing, live addressing, Segment timing, multi-Period, live-to-VoD conversion, low latency with prft and edit lists, from a byte-deterministic generator; registered with the SHA-256 of their MPD and media. Campaign 10 (221 repository MPDs of 4ff3942 and the media vectors, Conformance Software 59d220b, dashcheck 3904445) imported: every active statement assessed at its current revision. Tool descriptions updated with the Segment-level evidence. Consolidation of campaign 10: 33 statements P12-11-* for the requirements of Part 11 revision 0.2 (25 agreed, 7 editor-resolved, 1 experimental), validator codes of Part 11 linked or excluded with a reason; References clause added; workspace paths removed from the visible text; Annex A designated informative; Change History moved to Annex B.
    <tr>
      <td>0.11
      <td>Editor's candidate (campaign 11)
      <td>Campaign 11 (242 repository MPDs of 0aa71d4, the 21 Part 11 examples included, and 52 real-media vectors; Conformance Software 59d220b, dashcheck 3904445) imported: the 33 statements P12-11-* assessed at their current revision. Part 11 real-media vectors: Thumbnail Tile Adaptation Sets with JPEG and PNG tiles, Trick-Mode Adaptation Sets and a timed metadata track; media vector generator revisions 2 and 3 (the unintended <code>lmsg</code> brand in every live packaging, the drift of both video Representations, <code>MPD@maxSegmentDuration</code> of the thumbnail vectors). Reference checks of template-addressed Segments (<code>tools/conformance/check_template_segments.py</code>) for the Segment and cross checks that neither external tool performs: <code>prft</code>, <code>lmsg</code>, Segment alignment, live-to-VoD URLs, trick-mode alignment and <code>@codingDependency</code>, Thumbnail Tile format, size and <code>@bandwidth</code>. Tool descriptions updated with the Part 11 results (the Conformance Software writes no report for an MPD with thumbnail tiles when Segment checks run; the dashcheck thumbnail rule does not run for IOP v5 profile identifiers).
    <tr>
      <td>0.11.1 (campaign 11)
      <td>Recommendations of the campaign 11 editor review package (category 2), to apply on the editor's acceptance
      <td>Clause on conformance classes: a restatement of ISO/IEC 23009-1 stays agreed, and a specific claim about the content of the standard is checked against the cited edition before publication (OQ-18). New statements of Parts 2, 3 and 4 from the accepted recommendations (P12-2-MPD-91, P12-3-MPD-23, P12-4-MPD-86, P12-4-MPD-87, P12-4-CLI-76 to P12-4-CLI-79, P12-4-XV-48); P12-2-MPD-86 at revision 2 (OQ-03).
    <tr>
      <td>0.12
      <td>2026-12-26
      <td>Campaign 12: editor decisions implemented. FR-03: the class of a statement follows the status of its requirement in its part (Part 4 and Part 11 record it as disposition); the 20 statements of the 19 Part 4 requirements P4-R061, R083, R106, R113 to R115, R143, R156, R202, R213, R220, R232, R234, R241 to R243, R260, R261 and R264 are editor-resolved, each with its direction and a new revision; a class change is a new statement revision, and earlier revision notes are kept. Qualification B1-2: new subclause [[#iso-verification-pending]]; the tool reads the notes "ISO verification pending (V-NN)" of Parts 2, 3, 4 and 11, records them per statement (column <code>iso_verification</code>, column ISO of Annex A, <code>iso-pending.csv</code>), and holds experimental a statement that could fail on an unverified ISO claim alone. Decision Q3: new experimental statement P12-10-MPD-01 (timed metadata <code>@contentType</code> <code>application</code>; experimental until the corrected Part 10 is published), edition IOP5-P10 and subclause [[#tools-part10-timed-metadata-conformance]]; the timed metadata media vectors are its negative and positive vectors. Recommendation 2.17: identifier audit (no identifier names two distinct checks; P12-2-MPD-86 and P12-4-MPD-86 are distinct statements of Parts 2 and 4). The editions table no longer states the part revisions by hand. Campaign 12 review fixes: new statements P12-3-MAN-03 (P3-R044, IOP v4.3 clause 3.10.3), P12-3-MPD-26 (P3-R045, the <code>@profiles</code> of a Thumbnail Tile Adaptation Set; experimental, V-09) and P12-4-XV-50 (P4-R286, the <code>prft</code> <code>flags</code> correspondence; a warning, V-10); P12-4-XV-43 checks the presence of <code>prft</code> boxes only and stays editor-resolved; P12-3-MPD-24 reports the absence of <code>@audioSamplingRate</code> or <b>AudioChannelConfiguration</b> alone as a warning (open question on Part 8); held experimental by new notes "ISO verification pending": P12-2-MPD-59 (V-40), P12-2-CLI-04 (V-41), P12-2-XV-15 (V-42) and P12-2-XV-25 (V-10); P12-4-MPD-74 is editor-resolved again, since the note V-24 now follows P4-R284 only. The tool keeps the revision notes of earlier revisions when a requirement text changes. Identifier audit: P12-3-XV-01 is one statement that covers two requirements (P3-R017 and P3-R021), not two checks with one identifier.
    <tr>
      <td>0.13
      <td>2026-12-26
      <td>Campaign 12 final editor decisions D1 and D2 (supplement to editor decision ED-12), statement catalogue updated to Part 3 0.6 and Part 11 0.4. D1: P12-3-MPD-24 no longer maps the warning for the absence of <code>@audioSamplingRate</code> or <b>AudioChannelConfiguration</b>, which Part 8 makes optional; its absence is not a finding, and the findings of the Conformance Software (Schematron RD5.x) and dashcheck on it are recorded as tool divergence. D2: P12-3-MPD-26 is retired with P3-R045, so no check fails content on the profile signalling of a Thumbnail Tile Adaptation Set; P12-3-MPD-25 (P3-R043) records the pending verification V-50 and keeps its class.<br>Campaign 12, editor decision ED-12 supplement D5 (availability time offsets are additive, not overwritten): P2-R171 retired with its statement P12-2-MPD-59; new experimental client statement of P2-R217 (ISO verification pending V-55 to V-59), to which the new validator codes <code>P2_AVAILABILITY_TIME_OFFSET_READING</code> and <code>P4_AVAILABILITY_TIME_OFFSET_READING</code> (findings that depend on the unverified combination details) count; <code>P2_AVAILABILITY_TIME_OFFSET_MULTIPLE</code> is an informative observation of no statement. One shared computation of the effective availability time offset for both repository validators; regression vectors for the cases 1 to 7 of the decision. The clause on the effective <code>@availabilityTimeOffset</code> and the low-latency and forbidden-techniques rows of the test asset tables updated. After review: the candidate readings cover V-56, V-57 and V-58 (96 combinations), so a finding that depends on any of them is a reading warning; the availability values are compared for each delivery path; P12-2-MPD-57, P12-2-MPD-61 and P12-4-XV-27 are held experimental (ISO verification pending V-55 to V-58, qualification B1-2).
</table>
