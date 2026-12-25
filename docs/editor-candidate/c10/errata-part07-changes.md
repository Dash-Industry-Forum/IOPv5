# Part 7 candidate 5.1.1-draft.2: editorial change list (addition to 5.1.1-draft.1)

Branch maintenance/part07-5.1.1-candidate. 5.1.1-draft.1 (commit e42111d, not approved) holds the corrections listed in its commit message: four of the seven clause-reference cases of issue #111, 'Void.' (#113), 'IOP v5' (#114), 'DASH-IF' for 'ETSI', and two bibliography data fixes. 5.1.1-draft.2 adds the row below. No requirement text and no modal keyword is changed. Not approved, not published.

| ID | Location | Kind | Old text | New text | Justification | Source evidence |
|---|---|---|---|---|---|---|
| E-P7-1 | 4 CMAF Media Profiles, last paragraph | informative pointer contradicting the scope | `Additional non-CMAF video profiles can be found in DASH-IF IOP v4.3 [[DASHIF-IOP4_3]].` | `Non-CMAF video profiles, such as those of DASH-IF IOP v4.3 [[DASHIF-IOP4_3]], are not part of the present document.` | The informative sentence reads as if the v4.3 non-CMAF profiles were an addition to Part 7, while the scope of the same document says that it 'does not contain non-CMAF profiles'; IOP v5 Part 2 lists them as excluded (cmaf-video-profiles). The new sentence says what the scope says and keeps the pointer to v4.3. No requirement and no modal keyword changes; the 'should' of the first paragraph of clause 4 is not touched. | Part 7 v5.1.0 scope and clause 4 (PDF p.5 and p.8); OPEN-QUESTIONS section 4 (settled: 'Part 7 erratum E-P7-1', Direction A); feature-inventory-review 3.3 (cmaf-video-profiles). |

## Campaign 12: editor confirmations (candidate 5.1.1-draft.3)

The editor approved the editorial correction items of the five maintenance candidates (Campaign 12,
Block C), subject to final fidelity and consistency verification. For Part 7 the editor confirmed explicitly:

| Row | Confirmation | State on this branch |
|---|---|---|
| E-P7-d1.6 | HDR references to their intended clauses: the `urn:dvb:dash:hdr-dmi` row points to the **dynamic metadata signalling** clause | Applied: link to `#signalling-for-presence-of-hdr-dynamic-mapping-information` (5.4.3) |
| E-P7-d1.9, E-P7-d1.10 | Same confirmation: the capability-discovery clauses 6.3.1 and 6.3.2 point to the **source metadata** clause | Applied: links to `#source-metadata-signalling-for-hdr-video` (5.4.2). The "confirm the target" point of the Campaign 11 review (section 2.3) is closed |
| E-P7-1 | The clarification that legacy non-CMAF video profiles are not specified by Part 7 is kept; it does not make CMAF universally mandatory | Applied as in 5.1.1-draft.2. The "should" of clause 4 is unchanged; ENH-P7-1 stays an enhancement |

Not changed: the remaining "ask the author" case of issue #111 in 5.4.3 ("In addition to parameters in
clause 5.5.1", target 5.4.1 or 5.4.2) stays in ENH-P7-3; the editor's confirmation names the clause
distinction, not this target.

Also in 5.1.1-draft.3 (not an erratum row; editor decision FR-05): Annex A has only the change history, as in
the published PDF. The "Document Status" subclause of the web edition, which the published 5.1.0 does not
contain, was removed; its open topics are in `docs/governance/part07-work-items.md`. Metadata: Revision
5.1.1-draft.3 and catalogue status Working Draft on this branch (draft marks on the cover and every page);
Document Status line; change-history row. The 13 rows of 5.1.1-draft.1 and draft.2 are unchanged.
