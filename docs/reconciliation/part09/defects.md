# Part 9: defects in the published version 5.0.0

The text keeps these errors. Clause numbers are those of the PDF.

| # | Place | Defect | Possible correction |
|---|---|---|---|
| 1 | Tables 2 and 3 | "ISO/IEC 23009-1 [1]", seven times. [1] is IOP Part 2 | [2]. The same sentence in Table 3 uses [2] correctly once |
| 2 | Table 2, `Accessibility` and `Role` | `@schemIdUri` | `@schemeIdUri` |
| 3 | Table 2, `@mimeType` | "one of the `@mimeTypes` values" | "`@mimeType` values" |
| 4 | Table 2, `Role` | "then then default" | "then the default" |
| 5 | Table 2, `@lang` | "DASH , clause 8.12.4.3" without a reference; "setting. ." | Reference to ISO/IEC 23009-1; one full stop |
| 6 | Table 2, `@codecs` | Calls the attribute an "element" | "attribute" |
| 7 | 5.1.1 | "additionally Adaptation Sets shall comply"; "differ by at least by one" | Remove the double words |
| 8 | Table 1 | Two empty rows between "IMSC1 Image" and "WebVTT" | Remove them, or check whether entries were lost |
| 9 | Table 1 and clause 4 | Table 1 is a "comprehensive list of the text media profiles", but CTA 608/708 has "n/a" for `@mimeType`, and Table 2 says `@mimeType` "shall be set to one of" the values in Table 1 | Say that Table 2 does not apply to CTA 608/708 |
| 10 | 2.1, [1] | Title of Part 2: "Core principles and core mapping". The Introduction says "Core principles and CMAF mapping" | Use the title of Part 2 |
| 11 | 3.2 | "the following symbols apply:" and no symbols | "Void." |
| 12 | 3.3 | ISO is "International Standards Organization" | "International Organization for Standardization" |
| 13 | 4 | "so is referred to “CTA-608/708”" | "referred to as" |
| 14 | 5.1.2.1 | CTA 608/708 captions can be carried "either by open subtitles or open captions where the text is coded into the video pixels, or …". Text in pixels is not CTA 608/708 | Working Group |
| 15 | Table 3 | `Accessibility` for CTA 608/708 is "used as defined in ISO/IEC 23009-1 [2] 5.8.5.5", which the document also names for the DASH role scheme; clause 5.1.2.2 uses the SCTE scheme | Working Group |
| 16 | 5.1.3 | "Even a short segment duration, encoders still shall conform to the IMSC1 Hypothetical Render Model (HRM) in IMSC1[i.6], and applied inter-segment." The sentence is not complete. It is also a requirement that uses an informative reference | Working Group |
| 17 | 5.2, item 1 | "Essential Descriptor" | Probably `EssentialProperty` |
| 18 | 5.2, item 3 | "any Adaptation Set from the selection where … is excluded from the selection" | Remove the first "from the selection" |
| 19 | 5.2, item 5 | "the ones … is chosen" | "are chosen" |
| 20 | 4, 5.1.1 | ISO/IEC 14496-30 and ISO/IEC 23009-1 are named several times without a reference number | Add [3] and [2] |

Not checked: the clause and table numbers of ISO/IEC 23009-1, ISO/IEC 23000-19 and SCTE 214-1, because these documents were not used.
