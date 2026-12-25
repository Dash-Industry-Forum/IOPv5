<!--
  Part 6: Content Protection and Security.
  Annexes. The text of all parts of the document follows DASH-IF IOP-6 V5.1.0, published
  2025-12: https://github.com/user-attachments/files/24056674/DASH-IF-IOPv5.1.0-Part6.pdf
  Candidate 5.1.1-draft.1 corrects the editorial errata 1 to 13 of
  docs/reconciliation/part06/defects.md (change list:
  docs/editor-candidate/c10/errata-part06-changes.md). Candidate 5.1.1-draft.2 resolves defect 14:
  the catalogue date of 5.1.0 is 2025-12-08, as in Annex B (editor confirmation, Campaign 12).
-->

<h2 class="no-num" id="XMLSchema">Annex A (normative): XML schema for DASH-IF MPD extensions</h2>
The namespace for the DASH-IF <b>`MPD`</b> extensions defined in this document is `https://dashif.org/CPS`. This document refers to this namespace using the dashif prefix. The schema of the DASH-IF <b>`MPD`</b> extensions is provided on the dashif.org site. It is reproduced below for convenience, the electronic file is the authoritative source.

```xml
<?xml version="1.0" encoding="UTF-8"?>
<xs:schema xmlns:xs="http://www.w3.org/2001/XMLSchema" xmlns:dashif="https://dashif.org/CPS"
	targetNamespace="https://dashif.org/CPS" elementFormDefault="qualified"
	attributeFormDefault="unqualified">
	<xs:element name="Laurl" type="dashif:LaurlType"/>
	<xs:element name="Certurl" type="dashif:CerturlType"/>
	<xs:element name="Authzurl" type="dashif:AuthzurlType"/>
	<xs:complexType name="LaurlType">
		<xs:simpleContent>
			<xs:extension base="xs:anyURI">
				<xs:attribute name="licenseType" type="xs:string" use="optional"/>
				<xs:anyAttribute namespace="##other" processContents="strict"/>
			</xs:extension>
		</xs:simpleContent>
	</xs:complexType>
	<xs:complexType name="CerturlType">
		<xs:simpleContent>
			<xs:extension base="xs:anyURI">
				<xs:attribute name="certType" type="xs:string" use="optional"/>
				<xs:anyAttribute namespace="##other" processContents="strict"/>
			</xs:extension>
		</xs:simpleContent>
	</xs:complexType>
	<xs:complexType name="AuthzurlType">
		<xs:simpleContent>
			<xs:extension base="xs:anyURI">
				<xs:attribute name="authzType" type="xs:string" use="optional"/>
				<xs:anyAttribute namespace="##other" processContents="strict"/>
			</xs:extension>
		</xs:simpleContent>
	</xs:complexType>
</xs:schema>
```

<h2 class="no-num" id="change-history">Annex B (informative): Change History</h2>

<table class="data">
  <caption>Part 6 Content Protection - Change History</caption>
  <thead><tr><th>Date<th>Version<th>Information about changes
  <tbody>
    <tr>
      <td>2022-01-04
      <td>5.0.0
      <td>Publication of version 5.0.0
    <tr>
      <td>2025-12-08
      <td>5.1.0
      <td>Publication of version 5.1.0
    <tr>
      <td>(candidate)
      <td>5.1.1-draft.1
      <td>Editorial corrections, no change to any requirement (candidate, not approved):
        <ul>
          <li>“DASH-IF” instead of “ETSI” in the notes on hyperlinks in clause 2,
          <li>“clause 0” in 4.3 replaced by a link to 7.4,
          <li>XML examples in 7.4, 7.5 and 10 made well-formed (space in a scheme URI, curly quotation marks, missing “&gt;”),
          <li>spelling and typing errors in the executive summary, 4.2, 4.3, 7.3, 7.4, 8, 9.3, 11.2 and 11.7
        </ul>
    <tr>
      <td>(candidate)
      <td>5.1.1-draft.2
      <td>As 5.1.1-draft.1. The editorial corrections are approved by the editor (Campaign 12). The publication date of version 5.1.0 is 2025-12-08, as in this change history; the document catalogue said 2025-12-09 (defect 14). No text change
</table>
