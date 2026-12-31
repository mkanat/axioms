# Which exchanges will preserve the assertion?

A word can share many positions with another word while reversing its Meaning.
How much can we tell from the competition for these positions?

We ran two tests. [The first](plan.md) used existing judgments that the
investigator had not seen. [The second](replication.md) used new passages and
new masked judgments. We kept the 820 pairs selected in the
[original study](../plan.md). Thus the question is **when to trust one of those
pairs**. The investigator had access to the protocol, code, unlabeled counts and
the paper before freezing the first predictions.

A is the English Tatoeba training collection. B is the first 100 million tokens
of PG-19 training, through the end of the last book touched, and C is the
remaining training books. Each group contains four words that all appeared in
one position of an otherwise identical A utterance. The original procedure
paired them off using other utterances. In a book passage one member of a pair
is the donor. Replace it with its partner, then separately with each of the two
other choices.

An S means substantially the same message. O means direct opposition. “Related”
requires both initial readers to give S or to see close senses with a changed
claim. “Usable” requires both to accept the language and logic. These categories
overlap.

## Does each word prefer the other?

For each word, count the complete utterances in A that can take another word in
its place. Count distinct frames, omit the displayed one for all occupants, and
compare **every** observed alternative. A pair passes if each shares strictly
more frames with the other than with any rival. Run the comparison once on all
such frames and once on frames with exactly two occupants. The primary A rule
requires both. A tie means abstention.

We also tried requiring more than half of each word's other shared frames to
admit its partner (Majority), or requiring agreement from signed immediate
neighbors in other B books (A+B). For B agreement the same partner must come
first for both words among the other three candidates. We omitted the whole book
of the sampled use for all four. The A-only decision generalizes across
collections conditional on the original panel. B frequencies had already
affected panel eligibility. None of these decisions looks at the proposed
sentence to decide which sense is active.

These are testable choices built on the [paper's](../../../symbols.md) alignment
of observed positions and change of origin. The paper leaves the comparison rule
open. The judgments below only score the predictions.

## First test on the frozen readings

A has two selected exchanges in each of 410 groups. B supplies one new donor
passage in 400 groups. The same change needs two S readings in A. In B the
strict count requires [four S readings](../meaning.md), including two further
judgments of complete sentences and force.

| Rule                        | A both S / kept | B both S / kept | B strict / kept | B strict retained / 21 |
| --------------------------- | --------------: | --------------: | --------------: | ---------------------: |
| All pairs                   |       204 / 820 |        66 / 400 |        21 / 400 |                     21 |
| A                           |        61 / 134 |         23 / 74 |         12 / 74 |                     12 |
| A+B                         |         36 / 91 |         15 / 48 |          9 / 48 |                      9 |
| All frames alone            |        67 / 154 |         25 / 82 |         13 / 82 |                     13 |
| Two-occupant frames alone   |        88 / 208 |        31 / 109 |        14 / 109 |                     14 |
| Majority                    |         18 / 24 |          7 / 13 |          6 / 13 |                      6 |
| B agreement alone           |        95 / 382 |        45 / 193 |        16 / 193 |                     16 |
| A with B direction reversed |         15 / 40 |          5 / 24 |          1 / 24 |                      1 |

A returned 12 strict successes per 410 possible groups. The other two recipients
produced none in the same 74 passages. Among those 74 exchanges, 35 had two S in
the original utterance and 12 of the 35 passed strict B review. The other 39
produced no strict successes. Across all 400 displays, all 21 strict successes
came from the 95 pairs with two original S.

The **original narrow share** is a stronger control. For a pair sharing $c$
two-occupant frames with A occurrence totals $u$ and $v$, take $c/(u+v-c)$. Rank
individual pairs, keeping exactly the same number of opportunities as the A rule
in each domain. Fractional scores split a tie at the cutoff. The last row gives
the expected result of drawing the same number as A at every exact value of $c$.

| Choice at matched coverage     | A both S / 134 | B strict / 74 |
| ------------------------------ | -------------: | ------------: |
| Reciprocal A rule              |             61 |            12 |
| Original narrow share          |             80 |            15 |
| Two-occupant count             |          47.33 |             6 |
| All shared frames              |             40 |             5 |
| Similar frequency              |             20 |             2 |
| Fewest combined occurrences    |             38 |             7 |
| Spelling                       |          45.44 |          9.83 |
| Signed B overlap               |             38 |             9 |
| Reversed B overlap             |             31 |             5 |
| Match every two-occupant count |          48.41 |          7.69 |

At 48 and 13 book decisions the original share ties A+B and Majority with 9 and
6 strict approvals. In groups passing the original spelling screen, A gives 4
strict successes out of 42, the share gives 3, and Majority gives 1 out of 4.
Only 7 of all 240 such uses pass strict review. A looks better than raw counts
and the full pool, but the predicted advantage over all the controls failed.

### Do the transferred positions turn up?

The C confirmations entered only after the predictions and reading scores. Count
appearances in at least two C books, separately for each sign. The other two
assignments use exactly the same donors and offers.

| Rule     | +1 found / offered | Other two, mean at +1 | Reversed sign in C | −1 found / offered |
| -------- | -----------------: | --------------------: | -----------------: | -----------------: |
| All      |      3,173 / 6,801 |                 2,124 |              1,812 |      3,311 / 7,001 |
| A        |        672 / 1,158 |                   323 |                339 |        680 / 1,149 |
| A+B      |          525 / 803 |                 221.5 |                253 |          535 / 785 |
| Majority |          146 / 196 |                    61 |                 65 |          134 / 193 |

At the first two reduced +1 budgets, ranking offers by signed B overlap alone
gives 729.10 and 525.25 hits. About half the 400 **specific** +1 positions used
for the B readings appeared in two or more C books (189). Only 16 of those 189
also had strict preservation in the B passage. Among A's 74 decisions those
counts are 41 and 10. For A+B they are 33 and 8 out of 48. These are separate
events. No one judged whether a C author used the words in the same sense.

## Can we trust the original score on different books?

After the first test we [specified](replication.md) a new comparison on PG-19
test. Before extracting any sentences we took the highest fifth of the original
narrow shares. The cutoff admitted 164 of 820 with no tie. We chose this budget
after the first test. The selection still uses A alone after the panel is fixed.
We did not replace a missing opportunity. Every pair previously read in B must
now work in the opposite direction. We selected the donor of each remaining pair
by a digest.

| Eligible after each condition                  | Pairs | Reversed | Highest fifth |
| ---------------------------------------------- | ----: | -------: | ------------: |
| Invited                                        |   820 |      400 |           164 |
| Donor appears in test                          |   817 |      398 |           164 |
| Outside the 41 flagged books                   |   815 |      398 |           163 |
| Meets the display limits                       |   781 |      382 |           153 |
| Only one occurrence from the group             |   780 |      381 |           153 |
| Suitable alphabetic follower                   |   762 |      373 |           150 |
| Follower unseen at +1 with all four in A and B |   537 |      274 |            98 |
| Distinct donor passage                         |   535 |      272 |            97 |

Among 3,812 possible occurrences we retained 535 from 364 groups in 55 books. A
separate scan of the raw A and B tokens confirmed the absence of all 2,140
adjacencies including the donors. These test books lie outside the training
books used for both B and C. The broad overlap exclusion used the repository's
earlier comparison with the whole training split. The study tests new uses of
the same vocabulary. Unlike B, the new donor position need occur only once.

Each of 36 fresh agent sessions saw one masked packet. Every edit was judged
twice in opposite presentation orders, with no reader seeing two edits from the
same group. The [initial readers](initial.md) agreed on 1,383 of 1,605 items. We
hid all 130 double S among 130 others for a further [strict review](review.md)
by 12 fresh sessions. The strict readings agreed on 225 of 260 comparisons. None
of the 130 additional comparisons received two strict S grades.

| Rule                          | Invited | Eligible | Usable | Related | Both S | Both O | All four S | Other edits, all four S |
| ----------------------------- | ------: | -------: | -----: | ------: | -----: | -----: | ---------: | ----------------------: |
| All pairs                     |     820 |      535 |    355 |     209 |    101 |     32 |         52 |               7 / 1,070 |
| Highest fifth by narrow share |     164 |       97 |     83 |      66 |     44 |      3 |         30 |                 1 / 194 |
| A                             |     134 |       91 |     74 |      52 |     31 |      6 |         21 |                 1 / 182 |
| A+B                           |      91 |       64 |     57 |      42 |     23 |      6 |         17 |                 0 / 128 |
| Majority                      |      24 |       17 |     13 |      10 |      9 |      1 |          8 |                  1 / 34 |

**The original narrow share replicated.** Its highest fifth retained 30 of the
52 strict successes, with 30.9% success on eligible passages and 18.3% per
invited pair. The other 438 passages gave 22 strict successes (5.0%). Even
within the fifth, 67 of 97 eligible changes failed the strict test. Both initial
readers marked three exchanges as opposed, including _older_ and _younger_.

For each control we first spent the same 164 invitations. We also ranked the 535
eligible passages to compare at the same 97 decisions. With fractional ties the
last row is the expected result of drawing the original fifth's quota separately
within every narrow-count stratum.

| Ranking                        | Eligible from 164 | Strict out of 164 | Strict at 97 decisions |
| ------------------------------ | ----------------: | ----------------: | ---------------------: |
| Original narrow share          |                97 |                30 |                     30 |
| Two-occupant count             |            137.67 |                21 |                     13 |
| All shared frames              |            131.33 |                14 |                     10 |
| Similar frequency              |               114 |                 5 |                      5 |
| Fewest combined occurrences    |              57.5 |                 7 |                     12 |
| Spelling                       |               101 |                21 |                     21 |
| Signed B overlap               |               120 |                17 |                     17 |
| Reversed B overlap             |               113 |                14 |                     11 |
| Match every two-occupant count |            113.36 |             18.86 |                  18.43 |

The original share at 91, 64 and 17 decisions also gives 30, 25 and 10 strict
approvals, exceeding the respective 21, 17 and 8 of A, A+B and Majority. In the
490 spelling-separated pairs, the original fifth invited 76, found passages for
45 and gave 12 strict successes against 0 of 90 alternative edits. Matching the
narrow counts on those 45 passages gives 10.4 expected successes. This smaller
difference matters when judging how much the normalization adds.

The 535 passages come from only 55 books. One of them supplied 86. As a
sensitivity check after sampling, we omitted each contributing book in turn
without filling missing slots. The original fifth's strict rate ranged from
28.0% to 32.6%, against 8.7% to 10.0% across the eligible panel. This is a check
for dependence on one book.

### Do the exchanges work both ways?

Of the 400 previously read pairs, 272 had a new eligible use with the donor and
recipient reversed. Only 13 of the original 21 strict successes had such an
opportunity.

| Strict in B | Strict on reversal | Failed on reversal | No new use |
| ----------- | -----------------: | -----------------: | ---------: |
| Yes         |                 11 |                  2 |          8 |
| No          |                 16 |                243 |        120 |

**Eleven pairs passed in both directions** on different passages, 11 of 272
available or 11 of 400 originally considered. Ten of those 11 are in the
original fifth (51 available from 80 invited in this subset). The other 263
fresh passages used pairs without a previous B judgment. They produced 25 strict
approvals, including 13 of the 46 passages in the original fifth.

- Three repeated successes pass the spelling screen, _allow / permit_, _lately /
  recently_ and _rescued / saved_. Group 389 changed _recently_ to _lately_ in a
  report of an avowed intention, then _lately_ to _recently_ in a description of
  an engraving.
- Group 22 passed from _difficult_ to _hard_ in “the difficult art of states”.
  Reversal in “hard consistence” failed. Group 89 passed from _obvious_ to
  _clear_ in “obvious typographical errors”. Reversal in “clear cylindrical ...
  cells” failed. Both failures come from the same test book, pg45313.
- In 50 of 52 strict successes the pair also had two S judgments in A. But only
  50 of the 127 pairs with such a judgment succeeded here. In the highest fifth,
  all 30 strict successes came from the 55 pairs with two S in A. No earlier
  grades selected these exchanges.

Book choice, author, sense and direction can all change together. The reviewers
are sessions of the same model family and can share errors. For example, all
four B readings accepted a change from the noun _practice_ to _practise_ in
group 72, a questionable spelling in that use. We kept the assigned grades.
Concentrated exchanges can help identify candidates, but these tests leave many
cases where the words' particular Meanings change the answer.

## Reproduce

Run the [bridge preparation](../README.md#reproduce) through the initial probe,
using the same Tatoeba and PG-19 files. The separate confirmation probe is
needed only for the C check. From the repository root run

```sh
python3 -m ai.training.bridges.select.predict
sha256sum -c ai/training/bridges/select/before.sha256
python3 -m ai.training.bridges.select.score
python3 -m ai.training.bridges.probe --confirm
python3 -m ai.training.bridges.select.positions
python3 -m ai.training.bridges.select.fresh
python3 -m ai.training.bridges.select.readers initial
sha256sum -c ai/training/bridges/select/fresh.sha256
python3 -m ai.training.bridges.select.readers review
sha256sum -c ai/training/bridges/select/review.sha256
python3 -m ai.training.bridges.select.audit
python3 -m ai.training.bridges.select.replicate
python3 -m unittest discover -s ai/training/bridges/select
```

The frozen `predictions.tsv` preserves its original column order. Use
`predict.load()` to read it. The heading `reflected` occurs twice, first for the
numeric overlap and then for the binary decision. The positional loader checks
both. A dictionary keyed by headings would lose the score.

The [initial](initial.tsv) and [strict](review.tsv) judgments contain the
display ID and two grades. Scoring recomputes the IDs from the actual texts. The
reader commands recreate the packets in `tmp/symbols/bridges/select/readers/`.
During collection, a fresh session received only its rubric and one packet. It
returned an ID and a single grade per line in the same order in a corresponding
`.ratings` file. The optional `--gather` flag recreates the archived decisions
from these local responses. No new readings are required for replay.

We verified the frozen predictions and displays by digest. The repository
formatter later rewrapped three Markdown files and changed the Markdown emphasis
delimiters around “same use” in the first plan. We checked that the words were
unchanged. The manifests use the formatted digests. The original SHA-256 digests
were

| File                        | Before formatting                                                  |
| --------------------------- | ------------------------------------------------------------------ |
| First plan                  | `5dd35f79ad66c95f97b756f1d3e4aafb5f4658e82611c44c24bf37361ae2806f` |
| Replication plan            | `0d7968de625bdb341e1b177444df52a47992aab9a7cb916f956c3bd1c13d215e` |
| Strict reading instructions | `64a7d24eb42dd08c6ae8a7c454d98c76842087a512dd2f542b7460c5591b2fef` |

Digests check identity on replay. The sequence of access to the ratings is a
report of procedure.
