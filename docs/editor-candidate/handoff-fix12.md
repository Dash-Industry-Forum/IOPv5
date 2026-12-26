# Handoff: Part 12 review fixes (0.9) to the other parts and to the campaign owner

Branch `integration/fix-p12`. Nothing here was changed in another part; each item needs its owner.

## Part 4

- Remove the keyword markup of the 27 informative sentences (P4-R001, R002, R003, R011, R012, R032, R071, R074,
  R078, R126, R138, R147, R159 to R173), or mark them informative in the inventory. Until then Part 12 classes them
  experimental (`class_override`, R12-16). After the change, run `part12_catalogue.py sync`.
- Validator: `P4_LL_LEAP_SECOND_INFORMATION_MISSING` runs only for low-latency MPDs; P4-R208 applies to every dynamic
  presentation (check gap of P12-4-MPD-62; repeated from `handoff-p12.md`).
- Validator: `P4_LL_PRFT_WALL_CLOCK_TIME_FORMAT` checks P2-R179 (time zone present); Part 12 now counts it for
  P12-2-MPD-67. P4-R254 (UTC recommended) has no check.

## Part 2 and Part 4

- D-T-05 stays open (coordinator decision Q5). P12-4-XV-42 is experimental while it is open; once the item is decided,
  change the annotation of P2-R183 and run `sync`.

## Campaign owner

- Campaign 9 `COMPARISON.md` says the files were served with LF line endings; the served files of the snapshot are
  CRLF (179 of 179). Part 12 records both hashes (`vectors.csv`: `sha256` LF basis, `served_sha256`).
- Campaign 9 marks 177 rows of `coverage-both.csv` `not-assessed` (statements without a catalogue mapping at
  c8ea0a8). A next campaign should assess them, and the 56 statements added or revised since c8ea0a8.
- Question 8 of the review (campaign 8 `coverage-both.csv` and `comparison-results.csv` disagree for P12-4-MPD-04,
  -09, -32, -35, P12-2-MPD-43, -54) remains for the owner.

## Part 13

- Regenerated on this branch (`feature-inventory-review.py`): the Part 5, 7, 8 and 9 statements now carry feature IDs.
</content>
</invoke>
