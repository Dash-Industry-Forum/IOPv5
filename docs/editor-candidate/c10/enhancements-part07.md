# Part 7: items deferred from the 5.1.1 errata candidate

Candidates for a later version of Part 7, or questions to the Part 7 editor. Not approved.

| ID | Source | Item | Why not an erratum |
|---|---|---|---|
| ENH-P7-1 | E-P7-1, feature `cmaf-video-profiles` | Clause 4 says video tracks "should" conform to CMAF media profiles and lists none (it points to the DASH-IF codec registry). Part 2 (editor's candidate) excludes non-CMAF video profiles. Whether "should" becomes "shall", and whether Part 7 lists the CMAF video media profiles itself | Changes a requirement and adds content. Editor (Campaign 12): the E-P7-1 clarification must not be used to make CMAF universally mandatory in IOP v5 |
| ENH-P7-2 | E-P7-2 | `#cmaf-track-definition`: "the ISO BMFF track defined in subclause 5.1 for the particular media profile" does not say which document's subclause 5.1 is meant (one of the two #111 "ask the author" cases) | The target cannot be determined from the published text; question to the Part 7 editor |
| ENH-P7-3 | issue #111 | The remaining #111 cases: the second "ask the author" case and "clause 6.4.3.3" in the Accessibility row of the MPD signalling table (CEA-608 scheme), which is not a clause of Part 7 | As ENH-P7-2 |
| ENH-P7-4 | 4 | "as outlined in draft DASH-IF v5.0.0, Part 2": Part 2 is cited as a draft of version 5.0.0 | Needs the Part 2 publication status; next version |

## Handoff to the coordinator (integration branch, not edited here)

Part 2 `#cmaf-exceptions`, exclusion `cmaf-video-profiles`, says "Part 7 defines only CMAF video media
profiles". Part 7 lists no profile (it points to the codec registry). Proposed wording, consistent
with E-P7-1: "<b>Non-CMAF video profiles of IOP v4.3</b> (`cmaf-video-profiles`); Part 7 does not
include them. This is a statement about the scope of Part 7, which specifies the video requirements;
this part adds no rule."
