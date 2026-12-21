# Part 8: remaining differences from the published version 5.1.0

Every word, number and table cell of the PDF from the foreword to Annex B was compared with the built HTML. These are the differences that remain. There is no agreed change and no new proposal in the text.

## Lines marked "changed" in requirements.csv

| Line | Clause | Class | Reason |
|---|---|---|---|
| R006, R009, R023 | 4.2, 4.3.2 | editorial | The table number is replaced by a link with the table title; see below. |
| R068 | Table 5-6 | editorial | The identifier ending in "2012" is broken over two lines in the PDF ("20" and "12"). |

No line is "missing". The lines in `additions.csv` are the same four sentences.

`clauses.csv` shows 91% for 3.1 and 78% for 3.3. All terms are in the HTML. The comparison tool drops them: it removes every element whose class contains "dfn-panel", and Bikeshed gives defined terms the class "dfn-paneled".

## Table numbers

The published numbers have the form 4-1. The template numbers tables from 1 without a break. The text therefore refers to a table by its title, with a link.

| Published | Generated | Title | Anchor |
|---|---|---|---|
| Table 4-1 | Table 1 | CMAF Audio Profiles | `#t-cmaf-audio-profiles` |
| Table 4-2 | Table 2 | Additional Audio Profiles | `#t-additional-audio-profiles` |
| Table 4-3 | Table 3 | Audio MPD elements and attributes | `#t-audio-mpd` |
| Table 4-4 | Table 4 | Elements and attributes for NGA Preselections | `#t-nga-preselections` |
| Table 4-5 | Table 5 | NGA Preselection experience signalling | `#t-nga-experience` |
| Table 5-1 | Table 6 | MPEG 4 AAC stereo profiles and ISO BMFF encapsulation | `#t-aac-stereo` |
| Table 5-2 | Table 7 | MPEG-4 AAC multichannel profiles and ISO BMFF encapsulation | `#t-aac-multichannel` |
| Table 5-3 | Table 8 | Dolby profiles and ISO BMFF encapsulation | `#t-dolby` |
| Table 5-4 | Table 9 | AC-4 element and attribute settings | `#t-ac4-mpd` |
| Table 5-5 | Table 10 | DTS profiles and ISO BMFF encapsulation | `#t-dts` |
| Table 5-6 | Table 11 | DTS-HD element and attribute settings | `#t-dts-hd-mpd` |
| Table 5-7 | Table 12 | DTS-UHD element and attribute settings | `#t-dts-uhd-mpd` |
| Table 5-8 | Table 13 | MPEG-H Audio elements and attributes settings | `#t-mpegh-mpd` |
| Table 5-9 | Table 14 | MPEG-H profiles and ISO BMFF encapsulation | `#t-mpegh` |
| Table 5-10 | Table 15 | MPEG-D USAC profile and ISO BMFF encapsulation | `#t-usac` |

The tables in Annex A and Annex B have no caption in the PDF and none here.

## Other editorial differences

* 5.3.4.2: the second dash before "b_language_indicator" is removed.
* 5.5.4: missing spaces are added after `mpegh3daConfig()` and `MHAConfigurationBox()`. In several places a space is added before a reference number.
* 2.1: the space after the opening quotation mark in [11], [13], [14] and [15] is removed. The list numbers replace [1] to [19]; the reference link follows the title.
* 3.1: the terms are a definition list. The dash between term and definition is dropped.
* 5.3.4.2 and 5.2.2: bitstream field names are in code format; the PDF has normal type.
* Table 5-4: the header row, repeated after the page break in the PDF, is there once.
* Annex B: the empty last row of the table is dropped.
* 4.1 and 6: links to clauses show the clause title after the number.

## Differences in the shared IPR text

The clauses "Intellectual Property Rights" and "Modal verbs terminology" come from the shared file `specs/_boilerplate/ipr.inc.md`. They are not the exact words of the published Part 8:

* **Lost by mistake, needs a decision:** this paragraph of the published disclaimer is not in the shared text: "Note that technologies included in this document and for which no test and conformance material is provided, are only published as candidate technologies, and may be removed if no test material is provided before releasing a new version of this guidelines document. For the availability of test material, please check https://www.dashif.org."
* The shared text has a note on IPR declarations that the published version does not have.
* The published text refers to "clause 3.2 of the ETSI Drafting Rules"; the shared text does not name the clause.
* Small differences in punctuation. The typing error "pe mitted" is not in the shared text.
* The foreword stands after the modal verbs, not before them, because the shared text is one block.
