# Part 5: errors in the published version 5.0.0

These points are in the published text. They are kept in the specification and recorded here for the Working Group. "Probably" marks an interpretation.

## Wrong or broken references

| # | Clause | Published text | Problem |
|---|---|---|---|
| D1 | 4.3, Table 1, IF-0 | "Error! Reference source not found." | Broken reference after the clause number |
| D2 | 5.7.2, Table 5, slate `@duration` | "see clause 0Error! Reference source not found.." | Broken reference |
| D3 | 5.7.1; 5.7.2, Table 5 (several rows) | "clause 0" | No such clause. Probably 5.7.3 |
| D4 | 5.1.2 | "In Figure 3", "Figure 3 shows a live broadcast" | Figure 3 is the abstracted media model. The broadcast is Figure 2 |
| D5 | 5.5.2 | The SCTE-35 example "is shown in Table 2" | It is Table 3 |
| D6 | 5.7.2, Table 5, `AdaptationSet` (ad and slate) | "For more details on how Adaptation Sets are added, please refer to Table 3" | Table 3 is the SCTE-35 example. The intended target is unclear |
| D7 | 5.3 | "clause 8.2.2" | Not in this document |
| D8 | 5.6.4.1, 5.6.4.2, 5.6.4.3 | The DASH-IF ad content format "as defined in clause 5.6.7" | The format is defined in 5.6.5. 5.6.7 (IF-4c) only refers to it |
| D9 | 5.2 | "ISO/IEC 23001-9 [1]" | Reference [1] is ISO/IEC 23009-1 |
| D10 | 5.2 | "IF-1a" for the media and again for the metadata | The second is probably IF-1b, as in Table 1 |
| D11 | 5.6.5, Table 4, `CommonAttributesElements` | "For details, see subclause" | The number is missing |
| D12 | 5.4, 5.6.5 | MovieLabs ContentID URN with reference [9] | [9] is the EIDR ID format |
| D13 | 5.7.3, step 4 | "see issue 4b" | Probably step 4 b |

## Errors that affect the technical meaning

| # | Clause | Published text | Problem |
|---|---|---|---|
| D14 | 5.4 / 5.7.2, Table 5 | `@initializationRefId` / `@initializationSetRef` | Two names, probably for the same attribute. To be checked against ISO/IEC 23009-1 |
| D15 | 5.4 | `@mininumUpdatePeriod` | Typing error in an attribute name |
| D16 | 5.7.2, Table 5 | `AssetIdentifer` | Typing error in an element name |
| D17 | 5.7.2, Table 5, `Latency@target` | Use "0" | Table 2 has "O" (optional) |
| D18 | 5.7.2, Table 5, ad content Period: `EventStream`, `AdaptationSet` | "re-used from the remote slate content Period" | Probably the ad content Period |
| D19 | 5.7.2, Table 5, last main content Period | "The information from the Ad content Period is reused" | Probably the main content Period |
| D20 | 5.7.2, Table 5, `InitializationSet` | "it must set the @inAllPeriods … is set to false" | Broken sentence with a requirement |
| D21 | 5.4, DASH-IF asset scheme | The first bullet has only the URI | "@schemeIdUri to" is missing. 5.6.5 has it |
| D22 | 5.6.4.2 | Space after `profiles='` in the `@type` value | Probably a typing error in a value that is compared |
| D23 | 5.6.5 | "shall follow the semantics in" and a separate bullet "Table 4." | One sentence split into two bullets |
| D24 | 5.7.4, item 6 d | "into the playback buffer CMAF Header switching" | Words are missing (compare items 2 and 4) |
| D25 | 5.5.1 | "either:" with three bullets, the second ends with "and" | The second and third bullet probably belong together as one option |
| D26 | 5.7.1 | The numbered list starts at 3) | Items may be missing, or the numbering is wrong |
| D27 | 5.3 | "Splice Signalling" | 5.2 calls the option "Splice Point Signalling" |
| D28 | Figure 5 | Bottom row: Fragments #1, #2, #4, #5, #5, #5, #5; label "DASH Segment #.1.2.3" | Wrong labels |
| D29 | Figures 1 and 7 | The slate arrow points to the slate server in Figure 1 and into the MPD manipulator in Figure 7 | Different directions |
| D30 | 5.6.5, Table 4 | `@mediaPresentationDuration` shall not be present, `Period@duration` shall be present | Observation only, no clear error |

## Modal verbs and status

| # | Clause | Problem |
|---|---|---|
| D31 | 5.5.1, 5.6.2.2, 5.6.4.1, 5.7.2 (Table 5), 5.7.3, 5.8.1, 5.9.2, 5.9.4, 5.10.3 | "must" or "MUST" is used. The clause "Modal verbs terminology" does not allow it. It is open which cases mean `shall` |
| D32 | 5.1.1 | "shall be considered informational" uses a requirement for a statement about the text |
| D33 | 5.7.1 | The note says that the assumptions "are not a requirement", but the list before it contains `shall` |

## Terms and references

| # | Clause | Problem |
|---|---|---|
| D34 | 3.1 | "DASH ad resolver" is defined twice, with different text |
| D35 | 3.2 | The clause "Symbols" is empty |
| D36 | 2.2 | "ISO/IEC 1318-1", probably 13818-1 |
| D37 | 2.1, 3.3 | "IEDR" for EIDR; "ANST/SCTE 130-3" for ANSI/SCTE; "Society of Motion Picture and Technology Engineers" for the first SMPTE reference and in 3.3 |
| D38 | Annex A, cover | Date 2021-11-30 in Annex A, 2021-11 on the cover. `publication/parts.yaml` has 2021-11-29 |

## Language

"Consume Technology Association" (3.3), "may removed" and "being doing" (5.7.3), "can used" (5.7.1), "built on to of" (5.7.2), "content an ad content" (Table 5), "devices a basic callback" (5.8.2), "optionally synthesis" (5.5.2), "well-formated" (3.1), "IAB Lab Tech", "tsplice,i. and provide" and a sentence without its bullet, "Each CMAF Fragment generates one DASH Segment" (5.4).
