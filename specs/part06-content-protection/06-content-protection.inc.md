<!--
  Part 6: Content Protection and Security.
  Annexes. The text of all parts of the document follows DASH-IF IOP-6 V5.1.0, published
  2025-12: https://github.com/user-attachments/files/24056674/DASH-IF-IOPv5.1.0-Part6.pdf
  Errors of the published text are kept; see docs/reconciliation/part06/defects.md.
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
</table>
