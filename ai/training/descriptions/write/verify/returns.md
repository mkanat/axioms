# What happened on the way back?

The [inverse construction](coordinates.md) gives an admissible return for each
exchange. The [follow-up](coordinates.py) checks whether an independent
application of the greedy choice recovers that particular return. Each changed
proposal is one training page contributing a changed description to one
paragraph. Repeated pages can occur across paragraphs. Use the maximum-width
rows to interpret effects on votes. They are a subset of the retained rows.

Use the [same threshold](../decisions.md) throughout. Each exchanged Collection
has one to five Masses. Its two immediate neighbors must agree between
paragraphs and the two flanks must supply at least **four agreements in total**,
counting Start or End when reached together. Neither exchanged Collection may
occur anywhere in the other paragraph.

| Population                                   | Changed | Exact positions | Words alone | Competing choice spoiled return | Only additional choices spoiled return |
| -------------------------------------------- | ------: | --------------: | ----------: | ------------------------------: | -------------------------------------: |
| [Pilot, retained](coordinates-pilot.txt)     |   4,833 |           4,757 |           0 |                              75 |                                      1 |
| Pilot, maximum width                         |   1,513 |           1,499 |           0 |                              14 |                                      0 |
| [Development, retained](coordinates-dev.txt) | 466,653 |         454,635 |           0 |                          11,610 |                                    408 |
| Development, maximum width                   | 111,763 |         109,089 |           0 |                           2,567 |                                    107 |

All 488,153 development placements had their computed inverses available. When
the greedy choice recovered the words it always recovered the very same
positions in these observations. The synthetic examples show why this agreement
cannot be assumed in general.

The cases with additional choices retained every required inverse and also
changed one or more disjoint parts of the description. Those with a competing
choice lost at least one required inverse. A restoration of just the words can
also involve a competitor, as shown in
[the crossed example](coordinates.md#how-the-words-can-return-via-other-positions).

## Where competition came from

For each displaced inverse, identify the first selected exchange that occupied
one of its positions. Read priority from the strongest agreement downward. If
the flanks tie, a difference in total width or new width decides. If both tie,
the earlier positions decide. Several individual exchanges can lose inside one
changed proposal.

| Population                 | Greater flank agreement | Width tie break | Position tie break |
| -------------------------- | ----------------------: | --------------: | -----------------: |
| Pilot, retained            |                      38 |              37 |                  0 |
| Pilot, maximum width       |                      12 |               2 |                  0 |
| Development, retained      |                   8,049 |           3,328 |                333 |
| Development, maximum width |                   1,809 |             652 |                127 |

Among development proposals, 19,734 of 21,132 with multiple placements recovered
the exact positions. Among proposals with at least one change of width, 222,128
of 231,372 did. These two subsets overlap. Some choices can recur many times on
related materials, so these are observations about the proposals in the
experiment.

Each linked record gives these breakdowns. The field `different_extent` counts
restorations of words alone where the offsets or widths of the description
exchanges changed. In the other word-only restorations the description intervals
agreed and some paragraph occurrence differed.

## Consequences for writing

A changed proposal can lose the vote. Even a different winning choice does not
establish that the resulting description is correct. The interpreter
reconstructs all three original ledgers and checks their digests after issuing
the stricter vote from blank. The pilot produced the same 1,000 whole
descriptions under both return rules. It differed from the unrestricted movement
rule on two paragraphs.

Of 71,624 development paragraphs, 18,825 had at least one change among
maximum-width supporters. Requiring the exact return changed **264 blank
answers** compared with accepting all placements under the four-agreement rule
(`repeated`). It differed from using unchanged descriptions (`shared`) on 9,950
paragraphs. It changed **zero** answers compared with requiring the original
description to return (`reciprocal`). The 21 paragraphs without supporters used
the same literal fallback.

The `coordinates` and `reciprocal` answer files matched byte for byte. Each
digest covers page number, opening, terminal state, complete case-folded reply
and line ending. See [all answer digests](answers.sha256).

| Partition   | Blank replies | SHA-256 of either return rule                                      |
| ----------- | ------------: | ------------------------------------------------------------------ |
| Pilot       |         1,000 | `08ae83822c7063d29af74c1098fba1065a4e3531f1b1de940c7696ebd3704cff` |
| Development |        71,624 | `f4be95ba41dabdb8785394827f6fa90096b458e2c90fa17cd9172d10599a0f83` |
