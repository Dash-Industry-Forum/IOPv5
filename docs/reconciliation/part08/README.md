# Part 8 (Audio): comparison with the published version 5.1.0

## Result

`specs/part08-audio/` now has the complete text of DASH-IF IOP-8 V5.1.0 (2024-03). It replaces the draft 0.3, which came from an older draft and contradicted the published version in places.

| | Published PDF | HTML |
|---|---|---|
| Clauses with the same number and title | 55 | 55 |
| Sentences with modal verbs | 137 | 136 identical, 1 changed (editorial), 0 missing (Campaign 12) |
| Tables | 17 (15 with caption) | 17 (15 with caption) |
| Figures | 0 | 0 |
| Code or XML examples in blocks | 0 | 0 |
| Short examples inside table cells | 3 | 3 |

The comparison tool counts 61 clauses, because it includes the clauses without a number.

## Sources

* Published version 5.1.0: https://dash-industry-forum.github.io/docs/IOP-Guidelines/DASH-IF-IOP-Part8-v5.1.0.pdf
* Version 5.0.0, only to see what changed: https://dash-industry-forum.github.io/docs/IOP-Guidelines/DASH-IF-IOP-Part8-v5.0.0.pdf

## Files

* `differences.md`: the remaining differences and the table numbers
* `defects.md`: 41 errors of the published text; they are kept in the specification
* `proposals.md`: text of the earlier draft that is not in the published version
* `clauses.csv`, `requirements.csv`, `additions.csv`, `figures.csv`: output of the comparison tool. The six lines "check" in `figures.csv` are sentences that mention a table, not captions.

## Removed anchors

| Anchor | Suggested target |
|---|---|
| `#codec-registry`, `#codec-registry-overview`, `#codec-registry-usage`, `#dash-if-codec-registry` | `#media-profiles` |
| `#codecs-general` | `#codecs` |
| `#codecs-truehd`, `#codecs-mpeg-surround` | `#t-additional-audio-profiles` |
| `#audio-adaptation-set` | `#audio-constraints` |
| `#open-issues` | none |
| `#biblio-dashif-codecs`, `#biblio-dashif-identifiers` | none |

All other anchors of clauses are kept. `#audio-constraints` is now clause 4.2, `#codecs` is clause 5, `#terms` is clause 3.1 and `#change-history` is Annex B.

## Open

* `publication/parts.yaml` does not yet have `template: true` for Part 8. Until then a build with `--template` numbers the clauses one higher, because the IPR text is counted. The comparison here was made with the template switched on for Part 8 in a local build.
* The paragraph on candidate technologies is not in the shared IPR text (see `differences.md`).
* The editor of Part 8 has not confirmed the comparison. The PDF names no editor.
* The content of the referenced standards was not checked.
* Reference entries without an address, because none was confirmed: DASH-IF IOP-2 V5.0.0, the Audio Amendment 1.1, and all ISO/IEC standards except 23009-1 and 23000-19. The addresses of these two were taken from Part 7; iso.org refused an automatic check. The ETSI, IETF and IOP v4.3 addresses answered.
