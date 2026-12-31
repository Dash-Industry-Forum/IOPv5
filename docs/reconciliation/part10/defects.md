# Part 10: errors in the published version 5.0.0

All of them are still in the text. They are recorded here for the Working Group. Nothing was checked against ISO/IEC 23009-1, 14496-12, 23000-19 or 23001-18; where that is needed, the entry says so.

## Technical or normative

| No. | Clause | Problem |
|---|---|---|
| D01 | 6.1 | "Inband Events signalled by DASHEventMessagesBoxes with a `scheme_id_uri` and value announced in the MPD by a corresponding InbandEventStream element may be ignored by a DASH client." This contradicts 6.2.3.2 (boxes *without* a corresponding InbandEventStream may be ignored) and 6.2.5 (only listed boxes are parsed). Probably "not announced" was meant |
| D02 | Executive summary, 1, 4 | They promise a timing model, a client processing model, a reference architecture, the dispatch modes, a sample or reference API, and event schemes described as examples. The document has none of these: clause 5 only refers to ISO/IEC 23009-1, A.13, and clause 11 is a link. The dispatch modes are used in 6.2.1 without a definition |
| D03 | 7.1, 7.2.8 | `<!CDATA` and `!CDATA` are not XML syntax. The XML form is `<![CDATA[ ... ]]>` |
| D04 | 7.2.8 | "message_data fields of the MPD": `message_data` is the field of the inband box; the MPD attribute is called `@messageData` in 7.1 and 7.2.9. "the message data or value of the MPD event" is unclear in the same way |
| D05 | 7.2.8 | The list of characters that break XML ("<>,/ tab, newline …") includes characters that are allowed in XML text, and does not include "&" |
| D06 | 7.1 and Table 7-1 | `@timescale`: the list says "should be set, otherwise it is inferred to be 1", the table says "Shall be set to the timescale of ...". `@presentationTimeOffset`: "can be used", default 0, against "Shall be set to a value that would align ..." |
| D07 | 9.2.6 | "to detect duplicated ISO/IEC 23001-18 spanning multiple samples" makes no sense. A word such as "events" was probably replaced by the number of the standard |
| D08 | 9.2.5, Example 9-1, Example 9-2 | `@value` is "the list of white space separated metadata scheme id URI and value pairs". Both examples give URIs without values. It is not clear how a reader separates URI and value, or how a missing value is written |
| D09 | 9.2.5 | "shall be signalled as follows" introduces a list that mixes "shall", "should", "may", "optional" and items without a verb (4 to 7 and 10). It is open whether the items without a verb are requirements |
| D10 | 7.2.3, 8 | They use "the equivalency rules". The document defines equivalence only for inband events (Table 6-2, `emsg.id`), not for MPD events and not between the two kinds |
| D11 | 1, 6.2.2.2, 6.2.2.3, 6.2.5 (NOTE), 7.2.8, 7.2.10 | "must" is used six times, see the list below. The document itself says that "must" is not allowed. It is open whether "shall" was meant |
| D12 | 6.1 (NOTE) | A requirement in a note: "InbandEventStream shall not carry the InbandEventStream@presentationTimeOffset attribute" |
| D13 | Table 6-2 | `presentation_time` and `presentation_time_delta` both "shall be set". The table does not say that each of them belongs to one version of the box only |
| D14 | Tables 6-1 and 7-1 | The captions say "Recommended usage of optional ... attributes", the cells have requirements with "shall", also for `@schemeIdUri` |
| D15 | 6.2.3.3 | Second paragraph: words are missing at the start ("DASHEventMessageBox version 1, the equivalent event instances ..."), probably "When using". "can have the same event_duration" gives no rule |
| D16 | 6.2.2.3 | "duration field" is `event_duration` elsewhere. Item 1 "can" and item 2 "must" are introduced as "recommendations" |
| D17 | 7.2.7 | "256 kb – 1MB": kilobit or kilobyte, and two spellings of units in one range |

"must" in the text: 1 ("must receive this data"), 6.2.2.2 ("must be adjusted"), 6.2.2.3 ("must have a different presentation_time_delta"), 6.2.5 NOTE ("must be indicated in MPD"), 7.2.8 ("must signal the namespace"), 7.2.10 ("must be used").

## References and structure

| No. | Clause | Problem |
|---|---|---|
| D18 | Introduction | Item 8 "Audio (this document)". This is Part 10 |
| D19 | 2.2 | The NOTE says that ETSI, not DASH-IF, cannot guarantee the links |
| D20 | 2.1 | [1]: "5th Edition" is inside the quoted title. [4]: the closing quotation mark is missing |
| D21 | 2.2 | [i.2] SCTE 214-1 is never cited |
| D22 | 3.1 | The only term, "ABR encoder", is not used in the text |
| D23 | 3.2 | Empty clause: "the following symbols apply:" and no symbol |
| D24 | 3.3 | ABR, API, EPT, ISOBMFF and URI are used but not listed. HTTP is listed but used only in names |
| D25 | 5 | "the following clauses which are optional" introduces one clause |
| D26 | 6.1 | "DASHEventMessageBox 5.10.3.3": "clause" is missing |
| D27 | "Tables" list | Tables 7-1 and 10-1 are missing. The numbers are written in three ways: "6-1", "7- 1", "10 - 1" |
| D28 | "Examples" list | "Exampl 9- 1", "Exampl 9- 2" |
| D29 | 9.3 | "As mentioned": it was not mentioned before |
| D30 | Annex A | The last table row is empty |
| D31 | 5, 6.1, 7.1, 9.1, 10 | References to clauses of other standards (A.13, A.13.11, 5.10.2.2, 5.10.3.3, 5.10.4, 5.10.4.5, 5.10.4.6; 14496-12 clause 12.3) were copied, not checked |

## Language and typing

| Clause | Text |
|---|---|
| Disclaimer | "pe mitted" (not in the shared IPR text) |
| 1 | "The scope ... is the timing and processing of the DASH event and timed metadata track timing"; "timed sensitive" |
| 4 | "building interactive application"; "application build using these features" |
| 6.1 | "DASHEventMessagesBoxes"; "a possibly different in timescale" |
| 6.2.1 | "to match event time the to actual presentation time"; "may trigger a callback to a server or tracker and the triggering of the event" |
| 6.2.3.1 | "while enables the processing" |
| 6.2.6 | "should to be signalled" |
| 7.1 | "13haracteristics" (for "characteristics"); "dispatchmode" |
| 7.2.4.2 | "cross Period" |
| 7.2.6 | "in-advance offset insert an Event"; "wall clocktime"; "‘W- the advance offset’"; "does not hold , as" |
| 7.2.10 | Full stop at the end of the title; "impact of the size"; "time metadata tracks" |
| 9.1 | "Timed metadata representation carry tracks"; "similarly (i.e. as in media)" |
| 9.2.1 | "i.e. on at the presentation time" |
| 9.2.2 | "is relative the Period@start" |
| 9.2.5 | "”meta”" with a wrong opening quotation mark |
| 9.2.6 | "EventMessageEmtpyBox" (for "Empty"); "ISO-BMFF" beside "ISOBMFF" |
| 10 | "Table 10-1 show"; "supportd"; "Refenrece" |
| Several | "signalling" and "signaling"; "event_duration", "Period@start" and others with and without code font |
