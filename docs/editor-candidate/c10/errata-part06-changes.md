# Part 6 candidate 5.1.1-draft.1: editorial change list

Branch maintenance/part06-5.1.1-candidate, based on 87e50e9. Each row is an editorial correction of the web edition of the published DASH-IF IOP-6 V5.1.0 (2025-12), file specs/part06-content-protection/01-spec-text.inc.md; no requirement text and no modal keyword is changed (spelling inside two requirement sentences, E-P6-12 and E-P6-16, leaves the modal verb and its object unchanged). Defect numbers refer to docs/reconciliation/part06/defects.md (defect 14, the publication date, is left to the editor). The disposition of the six reconciliation notes is in part06-reconciliation-notes.md. Not approved, not published. Revision stays 5.1.0 (Part 7 5.1.1 pattern).

| ID | Location | Kind | Old text | New text | Justification | Source evidence |
|---|---|---|---|---|---|---|
| E-P6-1 | Executive summary | punctuation | `In addition, to this, this part describes` | `In addition to this, this part describes` | Misplaced comma. | Part 6 defect 1; same as Part 1 D28. |
| E-P6-2 | 2.1 Normative references, NOTE | template residue | `were valid at the time of publication, ETSI cannot guarantee their long-term validity.` | `were valid at the time of publication, DASH-IF cannot guarantee their long-term validity.` | ETSI template leftover. | Part 6 defect 2; Part 7 5.1.1 precedent. |
| E-P6-3 | 2.2 Informative references, NOTE | template residue | `were valid at the time of publication, ETSI cannot guarantee their long term validity.` | `were valid at the time of publication, DASH-IF cannot guarantee their long term validity.` | As E-P6-2. | Part 6 defect 2. |
| E-P6-4 | 4.2 | spelling | `On some paltforms,` | `On some platforms,` | Spelling. | Part 6 defect 3. |
| E-P6-5 | 4.3 | spelling and grammar | `There can be many different ouputs on a devices,` | `There can be many different outputs on a device,` | Spelling; article/number. | Part 6 defect 3. |
| E-P6-6 | 4.3 | spelling | `not allow outputing content.` | `not allow outputting content.` | Spelling. | Part 6 defect 3. |
| E-P6-7 | 4.3 | spelling | `if no protection mechanims exist,` | `if no protection mechanisms exist,` | Spelling. | Part 6 defect 3. |
| E-P6-8 | 4.3, end | broken cross-reference | `See clause 0 for more details.` | `See clause [[#SignalingHDCP]] for more details.` | 'clause 0' is a broken Word cross-reference. The sentence before it ('DASH allows announcing the expected output protection') is the subject of 7.4 'Signaling HDCP output control information', the only clause on output protection signalling. | PDF 5.1.0 TOC and clause 7.4. Part 6 defect 4. |
| E-P6-9 | 7.3 | typing errors | `either in the same period of between periods` | `either in the same period or between periods` | 'of' for 'or'. | Part 6 defect 5. |
| E-P6-10 | 7.3 and 8 | typing error (abbreviation) | `the MDP,` | `the MPD,` | MPD. | Part 6 defect 6. |
| E-P6-11 | 7.4 | typing errors | `different required required HDCP version.` | `different required HDCP version.` | Repeated word. | Part 6 defect 7. |
| E-P6-12 | 7.4 | spelling | `shall</span> enfoce HDCP 1.4` | `shall</span> enforce HDCP 1.4` | Spelling; the 'shall' is unchanged. | Part 6 defect 7. |
| E-P6-13 | 7.4, example | mistyped identifier | `schemeIdUri=" urn:mpeg:dash:output-protection:hdcp:2020"` | `schemeIdUri="urn:mpeg:dash:output-protection:hdcp:2020"` | Leading space in the scheme URI of the example; the text of 7.4 and the other descriptor of the same example have no space. | 7.4 text and line above in the example. Part 6 defect 8. |
| E-P6-14 | 7.5, example | XML not well-formed (curly quotes) | `<dashif:Authzurl authzType=”acquire-license-1.0”>` | `<dashif:Authzurl authzType="acquire-license-1.0">` | Curly quotation marks make the XML example not well-formed. | PDF 5.1.0 p.20 example. Part 6 defect 9. |
| E-P6-15 | 7.5, example | XML not well-formed (curly quotes) | `<dashif:Laurl licenseType=”license-1.0”>` | `<dashif:Laurl licenseType="license-1.0">` | As E-P6-14. | Part 6 defect 9. |
| E-P6-16 | 9.3 | grammar | `have one `PSSH` boxes per DRM` | `have one `PSSH` box per DRM` | Number agreement; the 'may' is unchanged. | Part 6 defect 10; the next bullet of the same list says 'one PSSH box per DRM'. |
| E-P6-17 | 9.3 | spelling | `can theoritically happen` | `can theoretically happen` | Spelling. | Part 6 defect 10. |
| E-P6-18 | 9.3 | spelling | `or the intialisation segment` | `or the initialisation segment` | Spelling. | Part 6 defect 10. |
| E-P6-19 | 10, example | XML not well-formed (missing >) | `value="DRMNAME version"<br>	<dashif:Laurl>` | `value="DRMNAME version"><br>	<dashif:Laurl>` | The start tag of ContentProtection is not closed. | Part 6 defect 11. |
| E-P6-20 | 11.2 | spelling | `Additional contraints for encryption` | `Additional constraints for encryption` | Spelling. | Part 6 defect 12. |
| E-P6-21 | 11.7 | repeated word | `from the the `KID`` | `from the `KID`` | Repeated word. | Part 6 defect 13. |

## Campaign 12: editor confirmations (candidate 5.1.1-draft.2)

The editor approved the editorial correction items of the five maintenance candidates (Campaign 12,
Block C), subject to final fidelity and consistency verification, and confirmed the publication date of
version 5.1.0. Rows E-P6-1 to E-P6-21 are unchanged. Added:

| ID | Location | Kind | Old text | New text | Justification | Source evidence |
|---|---|---|---|---|---|---|
| E-P6-22 | `publication/parts.yaml`, Part 6, `published.date` (cover line "Latest published version") | catalogue date | `date: 2025-12-09` | `date: 2025-12-08` | The change history of the document (Annex B) dates the publication of 5.1.0 2025-12-08; the editor confirmed this date (Campaign 12, Block C). The cover designation "(2025-12)" and the PDF are unchanged | Part 6 defect 14; Annex B of the published 5.1.0 PDF |

Metadata of 5.1.1-draft.2: Revision 5.1.1-draft.2 and catalogue status Working Draft on this branch, so the
cover, title and running header of every page mark the build as a draft; Document Status line; change-history row.
