# Part 6: text that is not in the published version

This text was in the draft at commit 637da81 but is not in version 5.1.0. It is copied word for word, with its markup. It is not part of the specification. The Working Group decides whether any of it becomes a change proposal.

## P6-1 Note on DVB-DASH in the Scope

Place in the draft: Scope, after the first list. Source: no source named beyond ETSI TS 103 285.

~~~~text
Note: ETSI TS 103 285 [[DVBDASH]] (the "DVB-DASH" profile) defines its own content protection constraints for `cenc` protected content, including CENC signalling, key rotation, and HDCP output control. Alignment notes with DVB-DASH are provided in the relevant clauses below.
~~~~

## P6-2 Note on DVB-DASH and `cenc`

Place in the draft: end of 6.4, Content encryption. Source: no source named beyond ETSI TS 103 285. Contains a new "should".

~~~~text
Note: ETSI TS 103 285 [[DVBDASH]] requires protected content to use the `cenc` protection scheme exclusively; `cbcs`-only content is not guaranteed to be supported by a DVB-DASH client. Services that need to serve both DVB-DASH and non-DVB-DASH players should provide `cenc`-protected representations for DVB-DASH compatibility, using `cbcs` only as an additional, non-exclusive protection scheme per [[#Encryption]].
~~~~

## P6-3 Note on DVB-DASH and HDCP signalling

Place in the draft: 7.4, Signaling HDCP output control information, after the note on the highest HDCP version. Source: no source named beyond ETSI TS 103 285. Contains a new "should".

~~~~text
Note: ETSI TS 103 285 [[DVBDASH]] defines its own HDCP output-control signalling using an <b>`EssentialProperty`</b> or <b>`SupplementalProperty`</b> descriptor with `@schemeIdUri="urn:dvb:dash:hdcp:2017"` and `@value` equal to the minimum required HDCP version, predating the [[!MPEGDASH]] `OutputProtection` descriptor used in this clause. Services that need to remain compatible with DVB-DASH players should signal both the DVB-DASH-specific descriptor and the [[!MPEGDASH]] `OutputProtection` descriptor with equivalent values.
~~~~

Bibliography entry used only by these notes:

~~~~text
"DVBDASH": {
		"href": "https://www.etsi.org/standards-search",
		"title": "ETSI TS 103 285: MPEG-DASH Profile for Transport of ISO BMFF Based DVB Services over IP Based Networks",
		"publisher": "ETSI/DVB",
		"date": "2024"
	}
~~~~

## P6-4 Clause 12, "Migration Notes"

Internal work notes. For information only; they can be dropped.

~~~~text
# Migration Notes # {#migration-notes}

This Part 6 draft is seeded from the DASH-IF `Guidelines-Security` repository,
which is treated as the migration source for the current content-protection text.
The immediate objective is to preserve the existing technical chapter structure
and published content while aligning metadata, publication paths, and part-level
editorial management with the IOP v5 multi-part publication.

The standalone repository currently uses the DASH-IF specs builder container for
HTML publication and GitHub Pages deployment. Its publication workflow builds via
`make -f /tools/Makefile spec SRC=Guidelines-Security.bs.md NAME=Guidelines-Security`
in the shared DASH-IF container image. The published standalone site also exposes
an accompanying PDF output, indicating that PDF generation is likely provided by
that shared builder environment rather than a repository-local script alone. That
build path should be evaluated as an intermediate PDF option for Part 6 while
Metanorma remains under investigation as the preferred long-term PDF/DOC
generation path.
~~~~

## P6-5 "Open Issues and Work Items" and the change history of the draft

Internal work notes from the end of the draft. For information only. Many rows are out of date. The rows 5.0.0 and 5.1.0 are in Annex B of the specification. "Cross-part alignment" and "Conformance mapping" are still open.

~~~~text
# Open Issues and Work Items # {#open-issues}


<table class="data">
  <caption>Part 6 open issues and topics to progress.</caption>
  <thead><tr><th>Topic<th>Status<th>Next action
  <tbody>
        <tr><td>Source migration<td>In progress<td>Imported the current Guidelines-Security Bikeshed content and assets into the IOP Part 6 folder structure.
    <tr><td>Published v5.1.0 reconciliation<td>In progress<td>Use <code>rag/reports/reconcile-part06-content-protection.md</code> to reconcile this Bikeshed source clause-by-clause against the published Part 6 v5.1.0 document.
    <tr><td>Published-clause gap verification<td>Open<td>Targeted source search did not find ECCP / Enhanced Clear Key, certificate acquisition URL, HDCP output control, LAURL, ASURL, or CURL terms in the current Markdown source. Verify against the published document and migrate or explicitly defer these clauses.
    <tr><td>References and terminology mapping<td>Open<td>Cross-check published clauses 2 and 3 (references, terms, symbols, and abbreviations) against the Part 6 Bikeshed metadata, bibliography, and shared terminology conventions.
    <tr><td>Cross-part alignment<td>Open<td>Align terminology, references, and any duplicated guidance with Parts 1, 2, and 12.
        <tr><td>PDF publication path<td>In progress<td>The standalone Security workflow has been traced to the shared DASH-IF specs builder container; adapt that environment for Part 6 publication and confirm how the PDF artifact is emitted.

    <tr><td>Conformance mapping<td>Open<td>Identify validator/test-asset/reference-player expectations and link them to Part 12.

</table>

# Change History # {#change-history}

<table class="data">
  <caption>Part 6 change history.</caption>
  <thead><tr><th>Version<th>Date<th>Change
  <tbody>
    <tr><td>5.1.0<td>2025-12-08<td>Publication of version 5.1.0
    <tr><td>5.0.0<td>2022-01-04<td>Publication of version 5.0.0
        <tr><td>0.2<td>Imported<td>Imported the standalone Guidelines-Security Bikeshed chapters, bibliography, and image assets into the IOP v5 Part 6 structure.
    <tr><td>0.1<td>Initial<td>Created initial Bikeshed/Markdown shell for Part 6.

</table>
~~~~

## P6-6 Other drawings for the three figures

The specification now shows the published drawings, taken as vector graphics from the PDF. The drawings that the draft used before have other content. It is not known which set is newer. They stay in `specs/part06-content-protection` and no build shows them.

| Figure | Draft drawing | Source | What is different |
|---|---|---|---|
| 1 | `Images/DrmBigPicture.png` | `Diagrams/DrmBigPicture.wsd` | Extra frame "Data protected by DRM system" around media platform, DRM system and content keys. Labels "Provide encrypted segments/samples", "Activate / Provide licenses", "Get MPD / Get segments" |
| 2 | `Images/SoftwareComponents.png` | `Diagrams/SoftwareComponents.wsd` | Extra frame "Libraries" around the DASH client. "Solution-specific logic and configuration", "Media playback" |
| 3 | `Images/KeyHierarchy-NightlyUpdates.png` | `Images/KeyHierarchy-NightlyUpdates.graphml` | Title line, other colours and periods; "License request" as a box with an arrow |
