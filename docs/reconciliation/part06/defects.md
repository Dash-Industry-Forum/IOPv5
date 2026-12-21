# Part 6: defects in the published version 5.1.0

They were found during the comparison. This is not a complete review of the text. The last column says whether the draft still has the error.

| # | Place | Defect | In the draft |
|---|---|---|---|
| 1 | Executive summary | "In addition, to this, this part describes" | Clause missing |
| 2 | 2.1, 2.2 | "ETSI cannot guarantee their long-term validity", copied from an ETSI template; probably DASH-IF | Clause missing |
| 3 | 4.3 | "See clause 0 for more details." The clause does not exist. The draft links to 7.4 | Corrected |
| 4 | 7.3 | "in the same period of between periods" | Yes |
| 5 | 7.3, 8 | "MDP" instead of "MPD" | Corrected |
| 6 | 7.4 | "required required HDCP version" | Yes |
| 7 | 7.4 | "enfoce" instead of "enforce" | Yes |
| 8 | 7.4, example | `schemeIdUri=" urn:mpeg:dash:output-protection:hdcp:2020"` starts with a space | Yes |
| 9 | 9.3 | "one PSSH boxes per DRM" | Corrected |
| 10 | 10, example | The start tag `<ContentProtection … value="DRMNAME version"` has no closing `>`; the XML is not well-formed | Yes |
| 11 | 11.7 | "from the the `KID`" | Yes |
| 12 | Annex B | The date of 5.1.0 is 2025-12-08. `publication/parts.yaml` has 2025-12-09 | – |
