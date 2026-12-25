# Part 6: defects in the published version 5.1.0

The text keeps these errors. They were found during the comparison; this is not a complete review.

| # | Place | Defect | Possible correction |
|---|---|---|---|
| 1 | Executive summary | "In addition, to this, this part describes" | "In addition to this, this part describes" |
| 2 | 2.1, 2.2 | "ETSI cannot guarantee their long-term validity", from an ETSI template | Probably "DASH-IF" |
| 3 | 4.2, 4.3 | "paltforms", "a devices", "ouputs", "outputing", "mechanims" | Correct the spelling |
| 4 | 4.3 | "See clause 0 for more details." The clause does not exist | Probably clause 7.4 |
| 5 | 7.3 | "in the same period of between periods" | "or between periods" |
| 6 | 7.3, 8 | "MDP" | "MPD" |
| 7 | 7.4 | "required required HDCP version"; "enfoce" | "required"; "enforce" |
| 8 | 7.4, example | `schemeIdUri=" urn:mpeg:dash:output-protection:hdcp:2020"` starts with a space | Remove the space |
| 9 | 7.5, example | `authzType=”acquire-license-1.0”` and `licenseType=”license-1.0”` use curly quotation marks; the XML is not well-formed | Straight quotation marks |
| 10 | 9.3 | "one PSSH boxes per DRM"; "theoritically"; "intialisation" | Correct the spelling |
| 11 | 10, example | The start tag `<ContentProtection … value="DRMNAME version"` has no closing `>`; the XML is not well-formed | Add `>` |
| 12 | 11.2 | "contraints" | "constraints" |
| 13 | 11.7 | "from the the `KID`" | "from the" |
| 14 | Annex B | The date of 5.1.0 is 2025-12-08. `publication/parts.yaml` has 2025-12-09 | Editor: 2025-12-08 confirmed (Campaign 12); catalogue corrected in candidate 5.1.1-draft.2 (E-P6-22) |
