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
