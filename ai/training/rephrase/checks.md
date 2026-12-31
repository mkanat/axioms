# How far does an exchange travel?

See [the central experiment](README.md) for the learning rule, English links and
independent judgments. These checks ask which parts carry the result.

## Repeated changes

The 6,997 direct sources with a short nonempty alternative participate in 3,800
links. Of those links, free exchange reproduced the other endpoint in both
directions for 1,981, one direction for 180 and neither direction for 1,639.
Sharing a link with many possible answers can make this harder than getting any
one of them right.

[Give both directions equal weight](breadth.py). First average the two
directions of each link. Then either weight all links equally, average within
each connected component and weight components equally, or average within each
distinct exchange of intervals, ignoring direction, and weight those exchanges
equally.

| Reference | Rule                             | By link | By component | By distinct exchange |
| --------- | -------------------------------- | ------: | -----------: | -------------------: |
| Direct    | Count after capitalization check |  10.05% |       10.84% |                0.88% |
| Direct    | Free exchange                    |  54.50% |       57.00% |               15.34% |
| Indirect  | Count after capitalization check |   7.17% |        7.80% |                0.49% |
| Indirect  | Free exchange                    |  13.36% |       15.99% |                5.53% |

Of 957 distinct direct exchanges, only 185 had any success. Of 3,595 distinct
indirect exchanges, 279 did. For example, changing `should have` and `should've`
accounts for 394 correct direct source IDs. The breadth check is important even
with disjoint components.

## Who wrote the training text?

CK owns 597,886 of the training rows. We removed them all. As a size control we
also took the same number of rows at every token length as in the reduced set,
drawing by a hash of the English ID from the original training data. This kept
370,783 rows by CK. Each smaller corpus contains 1,037,744 utterances and
9,708,593 tokens. We repeated discovery and generation from scratch on
[both selections](partition.py).

| Check on the same test sources                 |   Full | Matched size | No CK in training |
| ---------------------------------------------- | -----: | -----------: | ----------------: |
| Free exchange, direct, 6,997                   |  4,142 |        3,938 |             2,932 |
| Free exchange, indirect, 9,131                 |  1,629 |        1,566 |             1,579 |
| Combined, direct, 20,399                       | 15,279 |       14,858 |            11,081 |
| Combined, indirect, 12,369                     |  1,862 |        1,797 |             1,758 |
| Combined, direct links between CK rows, 14,339 | 11,554 |       11,254 |             7,892 |

Removing one contributor costs far more direct matches than removing the same
number of rows of the same lengths. The number of training frames witnessing
optional `that` fell from 65,604 to 10,911, compared with 25,068 in the size
control. With all rows restored, the combined rule recovers 1,927 of 3,449
direct sources when we restrict links to **different known contributors**.
Earlier [summary output](summary.py) also reports a looser cross-owner count
that treats an absent owner as its own label.

## Can a family of spellings teach a new exchange?

[Transfer changes](methods.md#let-word-positions-teach-changes-of-letters) from
at least two other beginnings. For instance, `everybody` and `everyone` can
support the `body` to `one` change for another beginning. We found 25,569
possible transfers between forms seen separately at least three times each. For
2,674 of them, changing the whole interval in a training utterance would already
give another training utterance.

| Proposal                                                      | Direct, 6,997 | Indirect, 9,131 |
| ------------------------------------------------------------- | ------------: | --------------: |
| Most shared frames on other beginnings                        |           606 |             156 |
| Highest mean coverage on other beginnings                     |         2,707 |             423 |
| Also require the replacement between these neighbors          |         2,823 |             651 |
| Highest mean coverage, forbid any observed whole-row exchange |             0 |               4 |

Mean coverage did well when other beginnings exhibited the same change, yet
almost all its hits were already witnessed directly elsewhere. Even without
using the tested beginning to score the change, transfer tended to propose
familiar pairs. The third rule found one direct hit with no prior whole frame,
expanding `snow's` to `snow has`. The four indirect hits on the last line
changed the number of `German` or the tense of `cause`. Their acceptance by the
reference illustrates its limits. [Position audit](audit.py)

## Can the result of one change license another?

Consider three linked utterances by CH. Starting from
[“They told everybody they were tired.”](https://tatoeba.org/en/sentences/show/7445294),
the program changed `everybody` to
[`everyone`](https://tatoeba.org/en/sentences/show/7445299). These two Masses
share 1,118 complete frames. Now a new gap has endpoints `everyone` and `they`.
We observed 46 training sites with both the empty gap and the gap filled by
`that`. The program wrote
[“They told everyone that they were tired.”](https://tatoeba.org/en/sentences/show/7445251)
The version that kept the original positions chose to insert `feeling` before
`tired` instead.

Using the broader optional inventory, take the best first exchange, protect it
and choose a second on the revised text. Compare with choosing that second
exchange on the original and shifting its location mechanically. Both versions
are asked for two changes everywhere they can make them, including where the
first answer alone was already a match.

| Reference                                   | Sources | Revisit positions | Freeze positions | Revisit only | Freeze only |
| ------------------------------------------- | ------: | ----------------: | ---------------: | -----------: | ----------: |
| All direct                                  |  20,399 |               776 |              765 |           17 |           6 |
| All indirect                                |  12,369 |               155 |              159 |           13 |          17 |
| Direct alternatives outside one-step form   |   1,868 |               416 |              416 |            4 |           4 |
| Indirect alternatives outside one-step form |   4,040 |                84 |               85 |            3 |           4 |

The last two rows require matching a reference whose minimal exchange exceeds
three positions on a side or includes punctuation. A single change cannot
produce these references. Double changes helped there. Recomputing the positions
produced little additional advantage. Nine of the 17 direct gains on the first
line follow the same `everybody` to `everyone that` pattern. Two of the 202,708
second revisions across all test inputs returned to the original wording.
Neither earns credit.

Stopping is a separate problem. Make the second change only for coverage of at
least one quarter. This revises 2,423 of the 203,203 test utterances, recovers
49 direct answers the first change missed and loses 1,017 the first change got
right. Against indirect links, it gains 16 and loses one. A genuine rewrite can
match a single-step reference after one edit and lose that match after two. The
[blind reading](README.md#can-readers-still-recognize-the-assertion) also found
eleven strict losses after a second strong change.

Utterances are adapted from the linked
[Tatoeba contributors](https://tatoeba.org/en/downloads) under
[CC BY 2.0 FR](https://creativecommons.org/licenses/by/2.0/fr/).
