# Campaign 10: open technical questions, summary

Stream "questions", branch `campaign10/open-questions`, based on 04e76b2. Each question has its own
file in this folder, with the current text, the sources, the implementation evidence pinned to
commits, the classification and the exact proposed wording. OQ-15, OQ-16 and OQ-17 belong to the
Part 11 stream and are not covered here.

## Classes

- **(a)** specification ambiguity, or a gap in the MPEG text available to the editors;
- **(b)** explicit IOP design choice;
- **(c)** implementation defect;
- **(d)** editorial correction.

"Verification" means the point is settled by reading the licensed ISO text, which is a V task,
not a question for MPEG.

## Table

| Question | Class | Recommendation in one sentence | Who decides |
|---|---|---|---|
| OQ-01 `prft` time and edit lists | (a) | Keep P2-R183 ("should not", open) and ask MPEG; replacement text for both answers is prepared. | MPEG (M-1) |
| OQ-02 `$Time$` and `$Number$` together | (a), then (b) | Check the ISO template clause (V-08): if it forbids the combination, make P2-R211 "shall not" (agreed); otherwise keep "should not" as editor-resolved. Ask MPEG only if the text is unclear. | editor (V-08); MPEG only conditionally (M-3) |
| OQ-03 `@duration` with a SegmentTimeline | (b) | Raise P2-R212 to "shall not", class agreed, on the DASH-IF Timing Model; both validators already reject the combination. | editor |
| OQ-04 `@profiles` subset rule | (a) via verification | Check the ISO `@profiles` semantics (V-09): if confirmed, make P2-R215 "shall" (agreed); otherwise editor-resolved "should"; plus a Conformance Software substring-test defect (T-21). | editor (V-09) |
| OQ-05 Mixed identifier on each Adaptation Set | (b) | Require `dash-if-mixed` in the same `@profiles` as the structure identifier (P3-R028), because IOP v4.3 2.4.2 otherwise prunes every Adaptation Set from the mixed check. | editor |
| OQ-06 What `dash-if-ondemand` implies | (b) | State that the identifier also implies the IOP v4.3 3.2.4 presence rules unless Parts 7 to 9 say otherwise; this matches both tools and maps the 252 unmapped findings. | editor |
| OQ-07 `prft` flag values | settled by r8 for 0 and 24; (b) for 1; (a) for `application` | Use the agreed r8 correspondence (0 encoder, 24 captured), stop counting 1 as encoder, and keep a narrowed Issue on `application`. | editor; MPEG (M-2, low priority) |
| OQ-08 MPD- or Period-level ServiceDescription | verification, (b), (c) | Cite DVB-DASH 10.20.3 (MPD level for the whole presentation, Period level for that Period, precedence per ISO, V-11); recommend at most one unscoped description per level, and no MPD-level `Latency@referenceId` in multi-Period MPDs. | editor (V-11) |
| OQ-09 SPD against target latency | (b) | In low-latency mode at the live edge, follow `Latency@target`; otherwise follow SPD (r8 to DVB 10.20.4; DVB 10.9.2 and 10.20.1). | editor |
| OQ-10 Live MPD becoming static at the same URL | (b); residual (a) | Keep P4-R240, add IOP v4.3 4.6.4 as a source of step 3, and narrow the Issue to the ISO update constraints. | editor; MPEG (M-4, low priority) |
| OQ-11 ATO longer than a Segment | settled (r8); (b) for short Segments | P4-R260 already prevents early announcement; add a client "should not" that limits the ATO to the Segment's own duration (as GPAC does and DVB 4.2.9 implies). | editor |
| OQ-12 First Period without `@start`; never-updated live MPD | settled (IOP v4.3); (b) | Add "the first Period shall have `Period@start`" (agreed, IOP v4.3 Tables 8 and 13); keep P4-R017 and its Note. | editor |
| OQ-13 Low-latency client at a Period boundary | (b) | Continue latency control across the boundary; clients need not react to latency changes within a Period; services keep the ServiceDescription parameters the same across seamless boundaries (DVB 10.20.4, 11.18.3). | editor |
| OQ-14 Low-latency identifier | (b) | Keep `http://www.dashif.org/guidelines/low-latency-live-v5` exactly, because packagers and validators use it; prepare (do not submit) a registry entry; Part 1 erratum E-P1-3. | editor; Part 1 editor |
| OQ-18 "agreed" without a check | (b), policy | Keep "agreed"; make a check against the cited ISO edition a publication gate for the five specific restatements (P2-R111, R112, R189, R191, R197); delegations need no check. | editor |

## Counts

- 15 questions examined.
- Classes:
  - (a) remains for OQ-01, the conditional OQ-02, the `application` part of OQ-07 and the
    residual of OQ-10. These four are the MPEG package.
  - (b) applies to OQ-05, 06, 09, 10, 13, 14 and 18, and to parts of OQ-07, 08, 11 and 12.
  - Settled by agreed DASH-IF text: OQ-03 (Timing Model), OQ-07 0 and 24 (r8), OQ-11 main case
    (r8), OQ-12 part 1 (IOP v4.3).
  - Verification tasks (new): V-08 (OQ-02, OQ-03), V-09 (OQ-04), V-10 (OQ-07 14496-12 clause),
    V-11 (OQ-08).
  - (c), new tool-defect candidates, not filed:
    - T-21: Conformance `@profiles` substring test.
    - Conditional on the V results: the dashcheck `$Time$`+`$Number$` error (OQ-02); the dash.js and
      Shaka handling of Period-level ServiceDescriptions (OQ-08).
  - (d), applied: two Part 4 informative statements, in commit a1c5e20 (OQ-07, OQ-10).
- Questions that could close after the editor accepts the recommendation: OQ-03, 05, 06, 09, 11,
  12, 13, 14 and 18. After the V tasks: OQ-02, 04 and 08. Waiting for MPEG: OQ-01, OQ-07
  (`application` only), OQ-10 (residual).

## Not covered

- OQ-15, OQ-16, OQ-17: the Part 11 stream. Dependencies:
  - OQ-16 (restart, `#t=`) has no link to these answers.
  - OQ-15 (MPD Patch) interacts with OQ-10 only if Patch is used for the type change, which is out
    of this edition.
- No change was applied to any requirement. The recommendations need the editor's decision.
