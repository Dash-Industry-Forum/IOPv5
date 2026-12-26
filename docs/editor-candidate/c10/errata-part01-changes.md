# Part 1 candidate 5.0.1-draft.1: editorial change list

Branch maintenance/part01-5.0.1-candidate, based on 87e50e9 (published-baseline working branch). Each row is an editorial correction of the web edition of the published DASH-IF IOP-1 V5.0.0 (2022-06); no requirement text and no modal keyword is changed. Defect numbers D1 to D34 refer to docs/reconciliation/part01/defects.md; E-P1-n to section 6 of docs/editor-candidate/OPEN-QUESTIONS.md on the integration branch. Not approved, not published. Document metadata: Document Status 'Candidate 5.0.1-draft.1', a change-history row in Annex X, and the source comment in 01-overview.inc.md. The Revision field stays 5.0.0, as in the Part 7 5.1.1 candidate; the template cover therefore still shows 'Unconfirmed Web Edition 5.0.0' (publication/parts.yaml), to be changed only at release.

| ID | Location | Kind | Old text | New text | Justification | Source evidence |
|---|---|---|---|---|---|---|
| E-P1-1 | Annex A, Table (row dash-if-main) | broken field reference | `<tr><td>Error! Reference source not found.<td><code>http://dashif.org/guidelines/dash-if-main</code>` | `<tr><td><b>DASH-IF IOP main</b><td><code>http://dashif.org/guidelines/dash-if-main</code>` | Word field error text printed instead of the name of the interoperability point. | IOP v4.3 Table 1 (DASH-IF-IOP-v4.3 public text, line 1323 of the local extraction): 'DASH-IF IOP main  http://dashif.org/guidelines/dash-if-main 3.0'. Part 1 defect D2. |
| E-P1-4a | 5.3 (DASH client), last paragraph | wrong citation | `For details, refer to DASH-IF IOP Part 10 [[!DASHIF-IOP5-PART6]].` | `For details, refer to DASH-IF IOP Part 10 [[!DASHIF-IOP5-PART10]].` | The sentence names Part 10 but cites reference [13], which is Part 6. | Published PDF p.11: 'refer to DASH-IF IOP Part 10 [13]'; [13] is 'DASH-IF IOP v5, Part 6' (PDF p.6). Part 1 defect D1. |
| E-P1-4b | 2.1 Normative references, new item 14 | wrong citation (reference entry needed by E-P1-4a) | `13. DASH-IF IOP v5, Part 6 “DASH-IF IOP: Content Protection and Security” [[!DASHIF-IOP5-PART6]]` | `13. DASH-IF IOP v5, Part 6 “DASH-IF IOP: Content Protection and Security” [[!DASHIF-IOP5-PART6]]<br>14. DASH-IF IOP v5, Part 10 “DASH-IF IOP: Events and Timed Metadata” [[!DASHIF-IOP5-PART10]]` | The corrected citation needs a reference entry; Part 10 was missing from the list. | Title as on the cover of DASH-IF IOP-10 V5.0.0: 'Part 10: Events and Timed Metadata'. |
| E-P1-4c | biblio block | wrong citation (bibliography data) | `"DASHIF-IOP5-PART6": {<br>    "href": "https://dashif.org/Guidelines/iop-v5/part06-content-protection.html",<br>    "title": "DASH-IF IOP v5, Part 6: Content Protection and Security",<br>    "publisher": "DASH Industry Forum"<br>  },` | `"DASHIF-IOP5-PART6": {<br>    "href": "https://dashif.org/Guidelines/iop-v5/part06-content-protection.html",<br>    "title": "DASH-IF IOP v5, Part 6: Content Protection and Security",<br>    "publisher": "DASH Industry Forum"<br>  },<br>  "DASHIF-IOP5-PART10": {<br>    "href": "https://dashif.org/Guidelines/iop-v5/part10-events.html",<br>    "title": "DASH-IF IOP v5, Part 10: Events and Timed Metadata",<br>    "publisher": "DASH Industry Forum"<br>  },` | Bibliography entry for the new reference. | URL pattern of the other part entries; Part 10 Shortname/URL in specs/part10-events/*.bs. |
| E-P1-6 | 2.2 Informative references, NOTE | template residue | `NOTE: While any hyperlinks included in this clause were valid at the time of publication, ETSI cannot guarantee their long-term validity.` | `NOTE: While any hyperlinks included in this clause were valid at the time of publication, DASH-IF cannot guarantee their long-term validity.` | ETSI template leftover; clause 2.1 of the same document says DASH-IF. | PDF p.6, clauses 2.1 and 2.2. Part 1 defect D16; same correction as in the Part 7 5.1.1 candidate. |
| E-P1-7 | Introduction, first paragraph | typing error (document number, bracket) | `(ISO/IEC 2300-19 [[!MPEGCMAF]].` | `(ISO/IEC 23000-19 [[!MPEGCMAF]]).` | CMAF is ISO/IEC 23000-19 (as in reference [3]); the closing bracket is missing. | Reference [3] of the same document. Part 1 defect D23. |
| E-P1-8 | 3.3 Abbreviations, HTTP | wrong expansion | `:: HyperText Transport Protocol` | `:: HyperText Transfer Protocol` | HTTP is the Hypertext Transfer Protocol. | Titles of RFC 7230 to RFC 7234, references [7] to [11] of the same document. Part 1 defect D9. |
| E-P1-9 | 3.3 Abbreviations, ISO | wrong expansion | `:: International Standards Organization` | `:: International Organization for Standardization` | Official name of ISO. | Name used by ISO itself (iso.org). Part 1 defect D9. |
| E-P1-10 | 3.3 Abbreviations, MPEG | wrong expansion | `:: Moving Pictures Experts Group` | `:: Moving Picture Experts Group` | Official name of MPEG. | Name used by MPEG (mpeg.org). Part 1 defect D9. |
| E-P1-11 | 3.3 Abbreviations, XML | wrong expansion | `:: eXtended Markup Language` | `:: Extensible Markup Language` | Official name of XML. | W3C Recommendation 'Extensible Markup Language (XML) 1.0'. Part 1 defect D9. |
| E-P1-12 | 5.1, architecture paragraph | typing error (missing word) | `and CMAF as defined ISO/IEC 23000-19 [[!MPEGCMAF]].` | `and CMAF as defined in ISO/IEC 23000-19 [[!MPEGCMAF]].` | Missing preposition. | Part 1 defect D25. |
| E-P1-13 | 5.1, ISO BMFF/CMAF Packager | typing errors | `In the content of the specification, and ISO BMFF/CMAF Packager is assumed.` | `In the context of the specification, an ISO BMFF/CMAF Packager is assumed.` | 'content' for 'context' and 'and' for 'an'; the sentence is otherwise unchanged (the reference to clause 5.2 is kept). | Part 1 defect D6. |
| E-P1-14 | 5.3, DASH Access Client | grammar (agreement) | `A part of the DASH Player that access and downloads` | `A part of the DASH Player that accesses and downloads` | Subject-verb agreement. | Part 1 defect D27. |
| E-P1-15 | 5.4.6 Part 6 | punctuation | `In addition, to this, this part describes` | `In addition to this, this part describes` | Misplaced comma. | Part 1 defect D28 (same defect as Part 6 defect 1). |
| E-P1-16 | 5.4.8 Part 8 | series name | `Part 8 of DASH-IOP v5 describes` | `Part 8 of DASH-IF IOP v5 describes` | Series name as used everywhere else in the document. | Part 1 defect D28. |
| E-P1-17 | 5.4.9 Part 9 | wrong self-reference | `The present document defines the CMAF Media Profiles and the DASH signalling for text tracks, including subtitles and captions as well as open captions and subtitles in video tracks. This work was derived from IOP v4.3 but does not contain non-CMAF profiles. The use of “sidecar” files is not covered in the present document.` | `Part 9 defines the CMAF Media Profiles and the DASH signalling for text tracks, including subtitles and captions as well as open captions and subtitles in video tracks. This work was derived from IOP v4.3 but does not contain non-CMAF profiles. The use of “sidecar” files is not covered in Part 9.` | Text copied from the scope of Part 9; 'the present document' is Part 1. The description of Part 9 is unchanged. | Scope of Part 9 v5.0.0; Part 1 defect D13. Pattern of 5.4.7 ('Part 7 defines ...'). |
| E-P1-18 | 6, first paragraph | preposition | `as defined on clause 8 of ISO/IEC 23009-1` | `as defined in clause 8 of ISO/IEC 23009-1` | Preposition. The clause number is unchanged (not verified against ISO/IEC 23009-1 by this candidate). | Part 1 defect D31. |
| E-P1-19 | 6, second list item | article/number | `- a client capability points that enable` | `- client capability points that enable` | Article with a plural noun. | Part 1 defect D31. |
| E-P1-20 | Annex A, first paragraph | typing error | `from previous versions if DASH-IF IOP.` | `from previous versions of DASH-IF IOP.` | 'if' for 'of'. | Part 1 defect D32. The dangling reference to 'Extensions in A.2' (D3) is not changed here; see enhancements-part01.md. |

## Campaign 12: editor confirmations (candidate 5.0.1-draft.2)

The editor approved the editorial correction items of the five maintenance candidates (Campaign 12,
Block C), subject to final fidelity and consistency verification. The 19 rows of 5.0.1-draft.1 are
unchanged; Part 1 has no item-specific confirmation.

Point for the editor (fidelity, not an erratum): like the web edition of 5.0.0, this candidate contains
Annex Y (DASH-IF Registries) and Annex Z (Document Status), informative annexes that the published 5.0.0 PDF
does not have (`docs/reconciliation/part01/differences.md`, rows 13 and 14). An editorial 5.0.1 would
then publish new informative text. See the Campaign 12 fidelity report on the integration line.

Metadata of 5.0.1-draft.2: Revision 5.0.1-draft.2 and catalogue status Working Draft on this branch, so the
cover, title and running header of every page mark the build as a draft; Document Status line; change-history row.

## Campaign 12 supplement, editor decision D3 (candidate 5.0.1-draft.3)

Editor decision D3 (supplement to ED-12): "Remove Annexes Y and Z from the reconstructed historical Part 1
edition and the editorial maintenance candidate #132, because they were not present in the published 5.0.0
PDF." Candidate 5.0.1-draft.3 therefore has the clauses and annexes of the published 5.0.0 only, with the 19
editorial rows of 5.0.1-draft.1 unchanged. The material of the two annexes is kept in the next technical
edition of Part 1 (development candidate 5.1.0-draft.N), not in an editorial 5.0.1.

| Change | Where |
|---|---|
| Annex Y (DASH-IF Registries, Y.1 to Y.4.3) and Annex Z (Document Status, Z.1 to Z.5.5) removed, with their source file `03-maintenance.inc.md` and its include | Part 1 |
| Bibliography entries DASHIF-IDENTIFIERS and DASHIF-CODECS removed (cited only by Annex Y) | `part01-overview.bs` |
| Document Status and Contributing lines no longer point to an Annex Z of this edition | `part01-overview.bs` |
| Revision 5.0.1-draft.3; change-history row in Annex X; source comment; catalogue comment | Part 1, `parts.yaml` |

Not changed on this branch: the Document Status and Contributing lines of the other parts (old layout
only) still name "Part 1, Annex Z"; the working branch corrects them (`campaign12/final-d34`), and this
branch stays limited to Part 1. Fidelity of the published clauses: unchanged (the 19 rows are the only
differences from the published text apart from the presentation-only ones).
