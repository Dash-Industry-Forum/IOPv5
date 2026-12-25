# DASH-IF identifier registry: update proposal for IOP v5 (E4)

Status: proposal for review, 2026-12-25 (Campaign 12, coordination stream). **Nothing has been
submitted.** Preparing this proposal does not authorize a change of the official registry
(instruction 7 E4). No identifier semantics are changed: every entry below repeats the meaning that
the cited specification already gives.

## 1. The existing registry (checked read-only)

| Item | Finding |
|---|---|
| Authoritative source | GitHub repository `Dash-Industry-Forum/Identifiers`, branch `master`, head 4975cdc6dbdae1e4fd23026b7a317976319696d9 (2026-12-15). Its README calls it the "DASH-IF Identifier Catalogue" and says that it "does not act as a registration authority" |
| Rendering | https://dashif.org/identifiers/profiles/ (the website is rebuilt from the CSV files on each commit; the page content matched the CSV files on 2026-12-25) |
| Relevant file | `csv/profiles-interoperability-points.csv` (blob a6666283); also `csv/profiles-profiles.csv` (MPEG profiles) and `csv/profiles-extensions.csv` |
| Record format | one line per identifier, exactly five fields: `identifier|specification|url|section|comment` |
| Procedure | a pull request against the CSV file from a fork (README, "Submission process"). An older issue-based request form was used until 2016 (for example issue #19, "DASH-IF IOP main") |
| The four identifiers of this proposal | **none is listed** (CSV files and rendered page, 2026-12-25). No issue or PR in the repository mentions them (searched `ondemand`, `mixed`, `low-latency`, `IOP v5`) |

### 1.1 URI spelling discrepancy in the existing entries

The registry lists the earlier DASH-IF interoperability points with `https://`, for example
`https://dashif.org/guidelines/dash-if-main` and `https://dashif.org/guidelines/dash264`. The
specifications that define them use `http://`: DASH-IF IOP v4.3 Table 2 (public text) and the
published IOP v5 Part 1 Annex A list `http://dashif.org/guidelines/dash-if-main`, and the 2016
registration request (issue #19) also used `http://`. The `https://` form is present since the
first commit of the CSV files (4af7da3, 2019-12-11), so it is a conversion at that time, not a
change of meaning.

Because `@profiles` values are compared as strings, `https://dashif.org/guidelines/dash-if-main`
and `http://dashif.org/guidelines/dash-if-main` are different identifiers to a client.

**Proposal (separate item R-0, not part of the IOP v5 additions):** ask the registry maintainers
in an issue whether the `https://` spelling of the nineteen DASH-IF entries (the seven DASH-IF
interoperability points and the twelve `https://dashif.org/guidelines/dashif#…` extensions) is
intended. IOP v4.3 writes the extensions with `http://` as well (for example
`http://dashif.org/guidelines/dashif#ec-3`), as does the published IOP v5 Part 8. If not, correct the spelling to what the
defining specification says. Do not change them in the same PR as the additions, and do not change
them without the maintainers' agreement.

## 2. The four identifiers

Spellings are taken from the defining text and kept exactly, including the scheme and `www.`.

| # | Identifier (exact) | Defined by | Legacy meaning | IOP v5 treatment | Aliases | Registry status |
|---|---|---|---|---|---|---|
| 1 | `http://dashif.org/guidelines/dash-if-ondemand` | DASH-IF IOP v4.3, clause 3.10.3 (Table 2: version 4.3, clause 3.10.3) | DASH-IF On-Demand profile: the ISO BMFF On Demand profile with the IOP v4.3 constraints of 3.10.3 and the presence requirements of 3.2.4 | Kept with its IOP v4.3 meaning (editor decision Q1, alternative B): content signalling it is subject to IOP v4.3 3.10.3 and 3.2.4, unless a media-specific IOP v5 part specifies otherwise for its media type. IOP v5 Part 3 `#ondemand-profile`; Part 1 Annex A | none | not listed |
| 2 | `http://dashif.org/guidelines/dash-if-mixed` | DASH-IF IOP v4.3, Table 2 (version 4.3, clause 3.10.4) | DASH-IF mixed on-demand content: several Periods, each with on-demand or live-profile Segment structures | Kept (recommendation 2.7, mixed-profile signalling). IOP v5 Part 3 `#mixed-on-demand`; Part 1 Annex A | `http://dashif.org/guidelines/dash-if-mixed-ondemand`: the spelling of IOP v4.3 clause 3.10.4 itself. IOP v5 Part 3: content should not signal it; clients treat it as equivalent (P3-R038). Proposed as an alias line with that comment, so that it is discoverable but not recommended | not listed |
| 3 | `http://www.dashif.org/guidelines/low-latency-live-v5` | DASH-IF CR "Low-latency Modes for DASH" r8, clause 9.X.4.1; IOP v5 Part 4 `#ll-so-general` | none earlier: introduced by r8 | Kept exactly, including `www.`; compared as a string; no variant without `www.` is defined (recommendation 2.15) | none; explicitly no `http://dashif.org/...` variant | not listed |
| 4 | `http://dashif.org/guidelines/gap-free-v5` | IOP v5 Part 2 `#gap-free-constraints` (development candidate) | none earlier: new in IOP v5 | Proposed: an MPD that signals it shall conform to the gap-free constraint set (no gaps in any Representation, no early terminated Period) | none | not listed; **identifier not yet approved** (Part 2 is a development candidate) |

Notes:

- Items 1 and 2 are on the **published** list of IOP v5 Part 1 Annex A (v5.0.0), with version 4.3.
  The Part 1 erratum candidates E-P1-2 and E-P1-3 (maintenance line) add the v4.3 alias remark and
  the low-latency identifier to that annex; they are independent of the registry.
- The DASH-IF Conformance Software, livesim2 and GPAC already use item 3 with `www.`
  (Campaign 11 records); the registry entry documents existing practice.
- Item 4 changes if the profiles stream or the Part 2 editor changes the identifier or the name
  "constraint set"/"profile" before approval. Register it only after Part 2 is approved for
  publication.

## 3. Proposed registry lines

Target file: `csv/profiles-interoperability-points.csv`. Format as in the README. The `url` field
uses absolute addresses, because the relative `/identifiers/references#…` anchors of the older
entries are maintained by the website and no IOP v5 anchor exists there yet. The IOP v5 addresses
use the permanent base `https://dashif.org/IOPv5/` (decision D6); the exact page path is to be
filled in when the part is published.

```text
http://dashif.org/guidelines/dash-if-ondemand|DASH-IF IOP v4.3; kept in DASH-IF IOP v5 Part 3|https://dashif.org/guidelines/earlier-versions/|section 3.10.3|DASH-IF On-Demand profile. Content signalling it follows IOP v4.3 clauses 3.10.3 and 3.2.4, unless a media-specific IOP v5 part specifies otherwise for its media type. IOP v5 keeps the identifier with its IOP v4.3 meaning.
http://dashif.org/guidelines/dash-if-mixed|DASH-IF IOP v4.3; kept in DASH-IF IOP v5 Part 3|https://dashif.org/guidelines/earlier-versions/|section 3.10.4|DASH-IF mixed on-demand content: static content with several Periods, each offered with on-demand or live-profile Segment structures (IOP v4.3 clause 3.10.4). IOP v5 keeps the identifier with its IOP v4.3 meaning.
http://dashif.org/guidelines/dash-if-mixed-ondemand|DASH-IF IOP v4.3|https://dashif.org/guidelines/earlier-versions/|section 3.10.4|Spelling used in the text of IOP v4.3 clause 3.10.4 for http://dashif.org/guidelines/dash-if-mixed. Content should signal http://dashif.org/guidelines/dash-if-mixed; clients treat both as equivalent (IOP v5 Part 3).
http://www.dashif.org/guidelines/low-latency-live-v5|DASH-IF IOP v5 Part 4 (from DASH-IF CR Low-latency Modes for DASH r8)|<Part 4 address under https://dashif.org/IOPv5/>|section 5.5.1|DASH-IF Low-Latency Service Offering. The identifier is used exactly as written, including www.; no variant without www. is defined.
http://dashif.org/guidelines/gap-free-v5|DASH-IF IOP v5 Part 2|<Part 2 address under https://dashif.org/IOPv5/>|<clause of #gap-free-constraints>|Gap-free constraint set: every Representation provides segment references for the entire time span of each Period, without gaps; no early terminated Period.
```

Placeholders in angle brackets are filled when the part is published. The IOP v4.3 address is the
"earlier versions" page that the IOP v5 parts cite for IOP v4.3; confirm it before submission (the address used by the earlier
entries is the relative anchor `/identifiers/references#dash264`; the maintainers may prefer a new
anchor for IOP v4.3 and v5). The clause number 5.5.1 of Part 4 is taken from the Campaign 11
decision record (`#ll-so-general`); confirm it against the published numbering.

Status vocabulary for the review: **ready** (meaning and specification fixed), **after
publication** (meaning fixed, specification address pending), **after approval** (identifier
itself not yet approved).

| Line | Status | Earliest submission |
|---|---|---|
| dash-if-ondemand | ready | now (meaning from published IOP v4.3; Q1 decided) |
| dash-if-mixed | ready | now (as above; 2.7 decided) |
| dash-if-mixed-ondemand (alias) | ready | together with dash-if-mixed |
| low-latency-live-v5 | after publication | when Part 4 is published; or now with the r8 reference, if the editor prefers to document existing practice first |
| gap-free-v5 | after approval | after Part 2 is approved for publication |

## 4. Registration procedure

1. Editor (or delegate) reviews this proposal and decides the timing per line (table above).
2. Issue R-0 (URI spelling of the existing entries) is opened in `Dash-Industry-Forum/Identifiers`
   first, or not at all; it does not block the additions.
3. A fork of `Dash-Industry-Forum/Identifiers`, one commit adding the "ready" lines to
   `csv/profiles-interoperability-points.csv`, and a pull request whose description cites the
   defining clauses. The PR is reviewed and merged by the registry maintainers, not by the IOP v5
   editors. The merge triggers the website rebuild (README, "For maintainer").
4. Later lines follow in separate PRs when their status becomes "ready".
5. After each merge, record the PR link in the decision register and check the rendered page.

## 5. Not proposed

- No change of meaning of any identifier, existing or new.
- No `https://` or `www.`-less variants of the new identifiers.
- No entry for IOP v5 parts as a whole: IOP v5 has no single interoperability-point identifier.
