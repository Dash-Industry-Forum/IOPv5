# Change History # {#change-history}

<table class="data">
  <caption>Part 4 change history.</caption>
  <thead>
    <tr>
      <th>Version
      <th>Date
      <th>Change
  <tbody>
    <tr>
      <td>0.1
      <td>Initial
      <td>Skeleton created in IOPv5 authoring workspace.
    <tr>
      <td>0.2
      <td>Initial
      <td>Migrated Low-Latency Live Services clause (§6) from the agreed Part 4 draft.
    <tr>
      <td>0.3
      <td>Initial
      <td>Migrated Live Services clause from v4.3, aligned to the current MPEG-DASH (ISO/IEC 23009-1) edition.
    <tr>
      <td>0.4
      <td>2026-12-21
      <td>Restored requirements of the change request "Low-Latency Modes for DASH", r8, in the Low-Latency Live Services clause.
    <tr>
      <td>0.5
      <td>2026-12-24
      <td>Editor's candidate (editor directions C, D, E and G): live-specific provisions of the DASH-IF Timing Model and IOP v4.3 (live edge, MPD update constraints, last Segment signalling, time synchronization, robust operation) restored; general timing rules referenced in Part 2; live-to-VoD procedure from the DASH-IF feature "Conversion of Live Services to VoD"; r8 contradictions resolved; availability rules for chunked delivery, presentation latency computation, ProducerReferenceTime placement and linkage, service description placement, latency control and failover specified.
    <tr>
      <td>0.6
      <td>2026-12-24
      <td>Reconciled with Part 2 revision 0.4: the general definitions of availability, the availability window, the effective availability time offset, chunked availability and the common ProducerReferenceTime and <code>prft</code> rules are referenced in Part 2 instead of restated; placeholder references to Part 2 replaced by its clauses; Representation-level availability attributes follow the Part 2 rule; <code>MPD@timeShiftBufferDepth</code> kept as the live-specific availability-window constraint; LeapSecondInformation required unless the presentation does not remain accessible across a possible leap second (DASH-IF Timing Model); duration agreement and clock synchronization referenced in Part 2; ProducerReferenceTime mapping differences reported as warnings pending the tolerance decision.
    <tr>
      <td>0.7
      <td>2026-12-24
      <td>Corrections after an independent technical review: live-edge rule on the adjusted Segment availability start time; Period end derivation without extension by MPD updates; the IOP v4.3 publication deadlines for ending the presentation and adding a Period restored; removal limit stated for the end of the MPD timeline; IOP v4.3 MPD@id and Representation equivalence update constraints restored; same-URL live-to-VoD transition conditions; live-to-VoD Period durations computed on the MPD timeline (live2vod formula corrected); UTCTiming "shall" limited to dynamic MPDs; Date header rule without the UTCTiming condition; time shift buffer rule for element-level <code>@timeShiftBufferDepth</code>; <code>ServiceDescription@id</code> required; availability attributes on the Adaptation Set level or above, including the low-latency BaseURL; <code>prft</code> flags correspondence marked as implementation-derived; unsourced ServiceDescription precedence rule removed; legacy latency anchor with the leap-second offset; FFmpeg examples marked where the MPD needs correction; low-latency service term linked to Part 2; validator and examples corrected and extended.
    <tr>
      <td>0.7.1
      <td>Editorial (structure)
      <td>Clause 2 lists the normative and informative references cited in this part; the one-sentence clause "Live Services" before the change history removed, so that the live services are clause 4; Change History moved to the end; paths of the authoring workspace removed from the visible text; in the live-to-VoD content offering, a sentence states the <code><b>Period</b>@start</code> values that follow from the Period durations when <code><b>Period</b>@start</code> is used (campaign 11, T-28). No requirement changed.
    <tr>
      <td>0.7.1 (campaign 11)
      <td>2026-12-25
      <td>Recommendations of the campaign 11 editor review package (<code>docs/editor-candidate/c11/EDITOR-REVIEW-PACKAGE.md</code>, category 2), to apply on the editor's acceptance; the revision number changes when the candidate goes to WG review: the <code>prft</code> <code>flags</code> correspond to <code>@type</code> as in r8 (0 for <code>encoder</code>, 24 for <code>captured</code>); 1 no longer counts as <code>encoder</code>; the Issue is narrowed to <code>application</code> (OQ-07); IOP v4.3 clause 4.6.4 added as a source of step 3 of the transition at the same MPD URL, and the Issue narrowed to the ISO/IEC 23009-1 update constraints (OQ-10); the low-latency identifier is used exactly as written in r8, including <code>www.</code> (OQ-14); the first Period of a dynamic MPD shall have <code>Period@start</code> (IOP v4.3 Tables 8 and 13; OQ-12); in low-latency mode at the live edge the client follows <code>Latency@target</code>, otherwise <code>MPD@suggestedPresentationDelay</code> (DVB-DASH 10.9.2, 10.20.1; OQ-09); a client applies the effective <code>@availabilityTimeOffset</code> to a Segment only up to the duration of that Segment (DVB-DASH 4.2.9; OQ-11); a <b>ServiceDescription</b> of the MPD applies to the whole Media Presentation and one of a Period to that Period, and at most one without <b>Scope</b> (and one per <b>Scope</b>) should be present at each level (DVB-DASH 10.20.3; OQ-08 items 1 and 2), checked by <code>P4_LL_SERVICE_DESCRIPTION_AMBIGUOUS</code>; at a Period boundary the client should continue latency control and may apply the new Period's parameters from its start (DVB-DASH 10.20.4), and services should keep the <b>ServiceDescription</b> parameters the same across a seamless boundary (DVB-DASH 11.18.3; OQ-13).<!-- c11-end -->
    <tr>
      <td>0.8
      <td>2026-12-25
      <td>Campaign 12: editor decisions implemented. Multi-Period latency signalling (decision Q2, refined alternative B): in a Media Presentation with more than one Period, an MPD-level <code>Latency@referenceId</code> should not be present unless the time mapping of the identified <b>ProducerReferenceTime</b> applies throughout; the recommendation for <code>Latency@referenceId</code> with several <code>@type</code> values does not apply in that case; without an applicable reference the client uses the <b>ProducerReferenceTime</b> of the current Period (new P4-R284, P4-R285; warning <code>P4_LL_LATENCY_REFERENCE_MULTI_PERIOD</code> with two per-rule examples). <b>ServiceDescription</b> levels named, one per distinct <b>Scope</b> (2.9). <code>Latency@target</code> is the target of latency control, not necessarily the initial playback position (2.10). The <code>@availabilityTimeOffset</code> request limit is worded on the Segment availability start times of Part 2 (2.12). Latency control at Period boundaries with discontinuous mappings and intended parameter changes (2.14). <code>prft</code> flags: other values are not declared invalid (2.8). Live-to-VoD: the template-variable requirement applies to Representations whose live Segments are reused; repackaged trick-mode Representations follow Part 11 (FR-01). An MPD update may add an <b>InbandEventStream</b> element to an existing Period, as in published Part 10 (new P4-R283; FR-02). The Issues on <code>prft</code> flags, <code>prft</code> media time and edit lists, and the MPD update that makes the MPD static are replaced by notes "ISO verification pending" (V-10, V-20, V-22), and notes are added for ServiceDescription precedence (V-11), the MPEG-DASH update constraints (V-21), the first <code>Period@start</code> (V-23) and the <code>Latency@referenceId</code> selection semantics (V-24); this part has no Issues left. Campaign 12 review fixes: P4-R258 requires the presence of the <code>prft</code> boxes only, and the correspondence of their <code>flags</code> to <code>@type</code> (r8) is the new recommendation P4-R286 with the note V-10 (2.8); P4-R250 names the Period-level exception of 2.14, and the client text no longer says that a service uses the MPD level only (Q2, 2.14); the notes V-24 and V-11 follow the requirements they concern (P4-R284, P4-R279); the general use of <code>MPD@suggestedPresentationDelay</code> refers to the low-latency exception (2.10); the note on dynamic MPDs without a known end states that "not supported by this Part" is not a prohibition in MPEG-DASH and refers to P4-R276 and V-23.
    <tr>
      <td>0.9
      <td>2026-12-26
      <td>Campaign 12, editor decision ED-12 supplement D5 (availability time offsets are additive, not overwritten): the low-latency rules use the effective availability time offset of Part 2 revision 0.7, which adds the contributions of the segment information and of the <b>BaseURL</b> elements of a delivery path; P4-R262 no longer recommends one element per path for <code>@availabilityTimeOffset</code> (it keeps the recommendation for <code>@availabilityTimeComplete</code>); a note on additive offsets and the P4-R260 bounds in <code>#ll-chunked-as</code>; the availability window and the live-edge rule refer to the delivery path; a note on removing every contribution when a live MPD is converted to a static MPD (<code>#live-to-vod-offering</code>). After review: P4-R175 and P4-R260 carry the notes "ISO verification pending" V-55 to V-57 and P4-R261 the note V-58; the effective <code>@availabilityTimeOffset</code> of the live-edge and live timing rules is that of the delivery path used.
</table>
