# How often could the matched draw choose a different exchange?

In the
[new book passages](README.md#can-we-trust-the-original-score-on-different-books),
the highest fifth by narrow share earned **30 strict approvals in 97 attempts**.
Matching the exact number of shared narrow frames gave 18.43 expected approvals.
The two rules had to choose the same 32 exchanges, accounting for nine approvals
on each side. This follow-up separates those cases from the ones where the
choice could change.

## What the comparison holds fixed

Each pair shared $c$ utterance frames with exactly two occupants. Its narrow
share was $c/(u+v-c)$, where $u$ and $v$ count the two words' appearances in
Tatoeba training text. The [replication](replication.md) selected 164 of 820
pairs by that share before looking for eligible PG-19 test passages. We keep
that selection fixed. A strict approval requires all four readers to judge that
the exchange preserved the assertion.

Group the eligible pairs by their exact value of $c$. Within one group let $n$
be the number of eligible pairs, $s$ the number selected and $h$ the number
strictly approved among all $n$. A uniform draw of $s$ pairs without replacement
expects $sh/n$ approvals. A full quota ($s=n$) forces the draw to keep every
pair. A zero quota leaves them all out. Only a partial quota allows a different
choice. We sum the expectations before rounding.

| Panel           | Quota   | Distinct counts | Eligible | Approved among eligible | Selected | Approved among selected | Expected in matched draw |
| --------------- | ------- | --------------: | -------: | ----------------------: | -------: | ----------------------: | -----------------------: |
| All             | Full    |              32 |       32 |                       9 |       32 |                       9 |                     9.00 |
| All             | Partial |              38 |      431 |                      41 |       65 |                      21 |                     9.43 |
| All             | Zero    |              41 |       72 |                       2 |        0 |                       0 |                     0.00 |
| All             | Total   |             111 |      535 |                      52 |       97 |                      30 |                    18.43 |
| Spelling screen | Full    |              16 |       18 |                       6 |       18 |                       6 |                     6.00 |
| Spelling screen | Partial |              22 |      233 |                      16 |       27 |                       6 |                     4.40 |
| Spelling screen | Zero    |              38 |       71 |                       2 |        0 |                       0 |                     0.00 |
| Spelling screen | Total   |              76 |      322 |                      24 |       45 |                      12 |                    10.40 |

The [spelling screen](../propose.py) applies to all six pairs of words in each
quartet. It excludes a common three-letter beginning or ending, one spelling
contained in order in another, or all but one letter of the longer spelling
matching in order. We recompute the quotas within the remaining quartets.

Among the 45 selected exchanges that passed the screen, **18 selections and six
of the 12 approvals were forced**. On the remaining 27, the share earned six
approvals against 4.40 expected. Removing forced choices leaves the absolute
advantage unchanged. The smaller advantage after screening gives limited
evidence for how much the normalization adds when spellings differ. The screen
also changes which words compete. The passages reuse books and quartets, and
readers from the same model family can share errors.

## Reproduce

Use the [replication files](README.md#reproduce) through the review packets.
From the repository root run

```sh
python3 -m ai.training.bridges.select.forced
```

The [script](forced.py) reads the frozen groups, predictions and donor passages.
It regenerates the display IDs and checks the archived [initial](initial.tsv)
and [review](review.tsv) grades against them. It uses the same
[matched draw](score.py) as the original comparison. No new reading or corpus
scan is needed.
