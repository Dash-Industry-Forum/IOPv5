# Part 1: defects in the published version 5.0.0

The specification keeps these errors as published. Each one needs a decision by the editors or the Working Group. "To check" means that the point was not verified.

## Wrong or missing references

| No. | Clause | Published text | Problem |
|---|---|---|---|
| D1 | 5.3 | "For details, refer to DASH-IF IOP Part 10 [13]." | [13] is Part 6. Part 10 is not in the reference list |
| D2 | Annex A | "Error! Reference source not found." in the row of `http://dashif.org/guidelines/dash-if-main` | Name of the interoperability point is lost. By its identifier it is probably "DASH-IF IOP main"; to check in IOP v4.3 |
| D3 | Annex A | "the IOPs in Table A.1 and Extensions in A.2" | There is no table of extensions. The only table is called "Table 1" in its caption, not "Table A.1" |
| D4 | 5.2 | "explained in more details in Table 1" | The table that follows has no caption. The only table captioned "Table 1" is in Annex A |
| D5 | 6 | "DASH-IF Interoperability Points defined in earlier versions than v4.3 are maintained in Annex A." | Annex A also lists two points of version 4.3 |
| D6 | 5.1 | "In the content of the specification, and ISO BMFF/CMAF Packager is assumed. For details, refer to clause 5.2." | Garbled sentence ("context", "an"?). Clause 5.2 describes interfaces, not the packager; to check |
| D7 | 2.2 | [i.3] and [i.9] | The same document twice. Only [i.9] is cited. [i.1] to [i.6] are not cited in the text |

## Empty or inconsistent content

| No. | Clause | Problem |
|---|---|---|
| D8 | 3.1, 3.2 | "the following terms apply:" and "the following symbols apply:", but nothing follows |
| D9 | 3.3 | HTTP "HyperText Transport Protocol", ISO "International Standards Organization", MPEG "Moving Pictures Experts Group" and XML "eXtended Markup Language" are not the usual names. Used but not listed: CMAF, MPD, TLS, CDN, CPIX and others |
| D10 | 5.1, 5.2, 5.3 | Interface names differ. Table: "Playback-IF", "Ingest 1-IF", "Ingest 2-IF", "DASH-IOP-IF". Figure 1: "Playback-API", "Ingest 1 – IF", "Ingest2-IF". Figure 2: "Playback-API", "DASH-Interface" |
| D11 | 5.3 | Figure 2 shows "Download" and "Client Metadata", which the list below does not describe. "Metrics" in the figure is "Metrics Collection" in the list |
| D12 | 5.1 | In Figure 1 the labels at the Playback-API ("Content Decryption", "Media Playback") are partly covered. The figure was taken over as it is |
| D13 | 5.4.9 | Text copied from Part 9: "The present document defines the CMAF Media Profiles ... for text tracks". The present document is Part 1 |
| D14 | 2.1, Introduction, 5.4 | Titles of the parts differ: Part 12 "Conformance and Test Tools" and "Conformance and reference tools"; Part 2 "Core Functionalities" and "Core principles and CMAF mapping"; Part 5 "Ad insertion" and "Ad insertion and content replacement"; Part 4 "Live and low-latency live services" and "Live and low-latency services" |
| D15 | Annex A | The title does not say whether the annex is normative or informative |
| D16 | 2.2 | "ETSI cannot guarantee their long-term validity" is left over from the ETSI template. Clause 2.1 says DASH-IF |

## Outdated content

| No. | Clause | Problem |
|---|---|---|
| D17 | 5.4.7 | Part 7. Published: "Part 7 defines the CMAF Media Profiles and the DASH signalling for video tracks." This is still the scope sentence of Part 7 v5.1.0. The words "H.264/AVC, H.265/HEVC, and other video codecs" of issue [#115](https://github.com/Dash-Industry-Forum/IOPv5/issues/115) were in the earlier draft only. They are removed, see P6 in `proposals.md` |
| D18 | 5.4.8 | Part 8. The words match the scope of Part 8 v5.1.0. That scope now also lists the MPEG, Dolby and DTS formats |
| D19 | 5.5.1, 2.1 | "IETF recently obsoleted RFC 2616". RFC 7230 to 7234 and RFC 5246 have themselves been replaced, see section B of `proposals.md` |
| D20 | 1 | The issue tracker named is that of the older IOP repository. In the PDF the link goes to `https://github.com/Dash-Industry-Forum/DASH-IF-IOP`, without `/issues` |
| D21 | 5.2 | "HLS as defined by ISO SC29 WG 11 and IETF": WG 11 as the owner of MPEG DASH is outdated; to check. The three `dashif.org/guidelines#...` addresses were not tested |
| D22 | 2.1 | Editions "ISO/IEC 14496-12:2021" and "ISO/IEC 23000-19:2022": it is not confirmed that editions with these years exist. Part 6 v5.0.0 of the same year cites 14496-12:2020 and 23000-19:2020. The ISO catalogue refused automatic access, so this is to check |

## Language and typing errors

| No. | Clause | Published text |
|---|---|---|
| D23 | Introduction | "(ISO/IEC 2300-19 [3].": number should be 23000-19, and the closing bracket is missing |
| D24 | 4 | "Attributes may have assigned a status in the XML" |
| D25 | 5.1 | "as defined ISO/IEC 23000-19"; "caching DASH Resources"; "A client uses the MPD"; no full stop after "reference playback platform" |
| D26 | 5.2 | "Ingest 1-IF present the first, interface 1, CMAF ingest, is based on"; "in more details"; "parameters of DASH-based streaming service" |
| D27 | 5.3 | "More details are provided in the following" (sentence ends there); "A part of the DASH Player that access"; "client consumptions" |
| D28 | 5.4.6, 5.4.8 | "In addition, to this, this part"; "DASH-IOP v5" |
| D29 | 5.5.2, 5.5.3 | "HTTP Servers may also support the syntax using Annex E of 23009-1 using the syntax of the second example" |
| D30 | 5.5.4 | "A number of video transcoding proxies ... are already deployed on the wider Internet may silently transcode"; "prevent middleboxes to manipulate"; the quotation marks around no-transform do not match |
| D31 | 5.6, 6 | "how can it be used"; "as defined on clause 8"; "a client capability points" |
| D32 | Annex A | "from previous versions if DASH-IF IOP" ("of"?) |
| D33 | IPR | "maximum extent pe mitted". The shared IPR text has "permitted" |
| D34 | 4 | In "Element@attribute" the letter t of "Element" is not bold in the PDF. The HTML shows the whole name in bold |
