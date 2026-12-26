# Draft: Working Group review notice for the IOP v5 editor's candidate (PR #131)

Draft for the IOPv5 editor, Campaign 12 (E5). **Not sent.** The editor fills in the placeholders in
angle brackets and sends it through the usual DASH-IF Working Group channel.

---

**Subject:** DASH-IF IOP v5: review of the editor's candidate for Parts 2, 3, 4, 11 and 12 (PR #131), comments by <DEADLINE>

Dear members of the DASH-IF IOP Working Group,

The editor's candidate of the DASH-IF Interoperability Guidelines, Version 5 (IOP v5) is ready for
Working Group review:

https://github.com/Dash-Industry-Forum/IOPv5/pull/131

**Review period:** from <START DATE> to **<DEADLINE>**.

### What the candidate is

- Development candidates of **Part 2** (core principles, CMAF and timing), **Part 3** (on-demand),
  **Part 4** (live and low-latency services), **Part 11** (additional technologies) and **Part 12**
  (conformance and reference tools), with the informative **Part 13** feature inventory as a
  companion.
- It implements the editor decisions of the Campaign 11 decision document (Q1 to Q10,
  recommendations 2.1 to 2.38, review findings FR-01 to FR-05) as approved by the editor, including:
  the DASH-IF on-demand profile kept with its IOP v4.3 meaning (Q1); multi-Period latency signalling
  (Q2); the timed metadata `@contentType` correction for Part 10 (Q3, in the Part 10 maintenance
  line); the DASH-IF Timing Model and the live-to-VoD document migrated into Parts 2 and 4.
- It supersedes the earlier draft PRs #125 (Part 2), #127 (Part 4), #128 (Part 3) and #129 (Part 12).
  Their discussions stay where they are.
- It is **not** a publication. Parts 2, 3, 4, 11 and 12 remain development candidates until the
  editor and DASH-IF approve them separately. The published Parts 1 and 5 to 10 are unchanged;
  their editorial corrections are prepared separately as maintenance candidates
  (Part 1 5.0.1, Part 5 5.0.1, Part 6 5.1.1, Part 7 5.1.1, Part 10 5.0.1).

### How to review

1. Read the rendered preview: <PREVIEW LINK: HTML and PDF of all thirteen documents>.
2. Start with the decision register and the executive review: <LINK TO EXECUTIVE REVIEW>.
3. Comment on PR #131: use a line comment on the source file (`specs/partNN-*/…inc.md`) for a
   specific sentence, and a general PR comment for broader points. One topic per comment helps.
4. Each requirement has a stable identifier (for example P2-R211, P4-R258) and a source-agreement
   status (agreed, editor-resolved, open). Please cite the identifier.
5. The Part 12 catalogue lists each conformance statement with its class (agreed, editor-resolved,
   experimental). Experimental checks never fail content.

### Settled decisions

The editor decisions listed above are settled. Comments that point out an error, an inconsistency
or an implementation problem with them are welcome; the review does not reopen the decisions
themselves.

### Open items: ISO verification pending

A number of statements depend on the text of ISO/IEC 23009-1, ISO/IEC 14496-12 or ISO/IEC 23000-19
that has **not yet been checked against the standard**. They are visibly marked in the text with a
note "ISO verification pending (V-NN)", which states the claim and the interim treatment. Their
source-agreement status does not mean that the ISO claim was checked. None of them has been made
stricter than before, and no conformance check fails content on an unverified ISO claim.

The main ones:

| V | Question | Affects |
|---|---|---|
| V-08 | `$Time$` with `$Number$` in one template; `SegmentTemplate@duration` with a SegmentTimeline | Part 2 template variables and explicit addressing |
| V-09 | Whether the `@profiles` subset relation is a requirement | Part 2 multi-Period profile signalling; Part 3 mixed on-demand |
| V-10 | Meaning of the `prft` `flags` values | Part 4 producer reference time linkage |
| V-11 | Precedence of MPD-level and Period-level ServiceDescription | Part 4 low-latency client behaviour |
| V-01 | ISO clause numbers marked "number unchecked"; five ISO restatements in Part 2 | Parts 2, 3, 4 |
| V-14, V-20 to V-24 | `#t=` anchors; `prft` and edit lists; MPD update constraints; first-Period start; ProducerReferenceTime selection | Parts 2, 4, 11 |

The full list, with the edition each check needs, is in
`docs/editor-candidate/c12/ISO-VERIFICATION-REPORT.md`. Members with access to these standards are
welcome to comment on any of them. Checking them against the standard is a gate before
publication, not before this review.

A small number of questions may go to MPEG after the ISO check (draft in
`docs/editor-candidate/c12/MPEG-CLARIFICATION-PACKAGE.md`); nothing has been sent.

### After the review

The editor resolves the comments, completes the ISO checks, and then asks for approval of the
parts for publication. Publication on the new site (`https://dashif.org/IOPv5/`) is a separate,
approved step.

Thank you for your review.

<NAME>, IOP v5 editor
