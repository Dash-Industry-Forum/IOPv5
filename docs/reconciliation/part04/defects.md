# Part 4: errors found

## A. Errors in change request r8

| Clause | Error | Consequence |
|---|---|---|
| 9.X.5, item 4 | PTA is 0 in item 4a.iii, but `@presentationTimeOffset` in item 4b and in the example | Not restored, P2 |
| 9.X.4.5, item 5b, and Table 3 | `@availabilityTimeComplete` is `FALSE` in one place and `TRUE` in the other | Not restored, P1 |
| 9.X.4.5, item 5 | The attributes are placed on `AdaptationSet` and `Representation`; Table 3 has `SegmentBase` | P1 |
| 9.X.6.2.3 | Flags 8 and 16 mean encoding time and also capture time | P10 |
| 9.X.6.2.3 | WCA = WC + (PT – PTO): wrong sign, no timescale | P10 |
| 9.X.4.3, item 3 | "$Number$ and $Time$"; other places say "or" | Restored as in r8, P3 |
| 9.X.4.4, item 3 | `@availabilityTimeComplete` named twice | P11 |
| 9.X.4.2, item 1 | `Latency` may contain "one of" `@max` and `@min`; Table 3 and the example MPD use both | Restored as in r8 |
| 9.X.4.2, item 1, and 9.X.6.2.7, Table 3 | `PlaybackRate` and `PlaybackSpeed` for the same element. Item 5d of 9.X.5 says "playback speed element" | `PlaybackRate` and item 5d restored as in r8 |
| 9.X.6.2.3 | EDL is "Encoding+Distribution Latency", but "Encoder-Display Latency" in 9.X.1 | Restored as in r8 |
| 9.X.6.2.1 | Range of the MPD start time: `max_variation/100*DUR` at one end, `max_variation*DUR` at the other | Not restored, P9 |
| 9.X.6.2.2.2 | Decode order "P12 B10 B9 B10": the last one should be B11 | Not in the draft |
| 9.X.6.3.7 | Scheme `http-xsiso`; the list in 9.X.4.2 has `http-xsdate` and `http-iso` | Not in the draft |
| 9.X.6.3.7 | Bandwidths in the text (200000, 300000) and in the MPD (350000, 245000) differ. The Resync element is in the fourth Representation, the text says the third. That Representation does not have the lowest bandwidth, as item 7b of 9.X.4.5 requires | Correct before it is used, P9 |
| 9.X.4.1, 9.X.4.3, 9.X.6.4, Table 3 | Wrong references: 9.X.3.6, 9.X.3.4, 9.X.3.5, 4.X.4.3.2, 9.X.6.2.7 (for Resync) | Links in the draft go to the right clause |
| 9.X.4.2, 9.X.6.2.5 | Robustness is in clause 4.4 or in clause 4.8 | P5 |
| 9.X.5, item 10 | Refers to 9.X.7 for failover; 9.X.7 says nothing about it | Restored as in r8, P5 |
| References | [X6] is used twice, [X7] is missing | Citations removed |

## B. Errors in the informative examples (corrected as an editor proposal, P8)

The examples in the clauses "FFmpeg Command-Line Examples" and "livesim2 Low-Latency Configuration" were added later. They are informative.

| Place | Error |
|---|---|
| livesim2, Examples 1 to 6, note at the end, "Recommended Configurations" | Availability time offset of 7 s, 4 s or 10 s; "approximately 2× the target latency". r8 requires a value smaller than the maximum segment duration, which is 2 s in the examples. r8 recommends segment duration minus chunk duration: 1.5 s for Example 1, 1.8 s for Example 2 |
| livesim2, Example 2 | Segments of 2 s with a target latency of 2 s. For more than one Representation, r8 asks for less than the target latency (`shall`) or for a Resync Representation |
| livesim2, Example 5 | `utc_direct` is "Required". The restored rule allows only `http-xsdate`, `http-iso` and `http-ntp` (P7) |
| FFmpeg, Example 6 | Audio: Segments of 2.0 s without chunks, target latency 3.5 s. This is 57 %; the limit is 50 % (`shall not`) |
| FFmpeg, Example 4 | Segments of 1.0 s, target latency 3.0 s. This is 33 %; the recommended limit is 30 % |
| FFmpeg, Example 3 | Three Representations, Segments of 2.0 s, target latency 4.0 s. r8 recommends less than half |
| FFmpeg, "Key Parameter Trade-offs" | "Target Latency should be 2–3× the segment duration". For Segment Adaptation Sets, 30 % means at least 3.3× |
| FFmpeg, all examples | `https://time.akamai.com/?iso`; r8 uses `?iso&ms` for the millisecond precision that the restored rule requires |
| Clause "Fast Switching Adaptation Sets" | The figure shows an "Addressable Resync Representation". r8 has no such term; the issue above the figure says so too |

The table lists the errors as found. Status 2026-12-23: the livesim2 and FFmpeg items are
corrected as an editor proposal (question P8); the figure item is not.

- **livesim2.** Offsets set to Segment duration minus chunk duration (`ato_1.5`, `ato_1.8`,
  `ato_1`); Example 2 uses `ltgt_2500`; `utc_direct` replaced by `utc_httpisoms`. Every changed
  URL returned an MPD (HTTP 200, `application/dash+xml`).
- **FFmpeg.** Every command line in "FFmpeg Command-Line Examples" was run as written with
  FFmpeg 9.0.1, once as shown and once in real time to inspect the dynamic MPD. Further errors
  found by running them and corrected:
  - FFmpeg writes the UTC timing URL without XML escaping: with `?iso&ms` the MPD is not well
    formed, so the examples give `&amp;`.
  - Segments of 1.5 s at 25 frames per second with a GOP of 25 frames come out as 2 s
    Segments; Examples 1, 3 and 6 now use 30 frames per second and a GOP of 45 frames.
  - Example 2 claimed `$Time$` addressing but produced `$Number$`; it now sets
    `-media_seg_name`.
  - Example 4 ("no chunking") still carries `@availabilityTimeComplete="false"`, which
    FFmpeg writes with `-ldash 1`; the text now says so.
  - FFmpeg puts ProducerReferenceTime in the Representation, not in the Adaptation Set; the text
    says so, and this is an open question for the Working Group.
  The skeleton in "Example: FFmpeg Configuration" is illustrative (placeholders) and was not run.
  `tests/ll_dash_smoketest.bat` was corrected in the same way and run.

## C. Reports and tools

- `rag/reports/reconcile-low-latency-r8-r9.md` says that r8 uses clause numbers 6.4.x and r9 uses 9.X. The public PDF of r8 uses 9.X. So the report may have compared another file. Its statement that r8 and r9 have the same requirements should be checked again when r9 is available.
- `docs/publication/reconciliation-matrix.md` says that r8 requires (`shall`) chunks that do not overlap. This is true for one option only, see `README.md`.
- `tools/validation/validate_part4_live_mpd.py` gives a warning for a missing `UTCTiming`. For the low-latency profile, the restored rule makes it an error.
- `compare_published.py` joins a heading or the next list entry to a sentence in several places of this PDF. The entries were corrected by hand in `requirements-r8.csv`.
