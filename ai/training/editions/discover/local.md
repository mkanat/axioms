# What did the aligned words mean here?

The [passage comparison](README.md) has an external answer key. A book, chapter
and verse number give us no comparable answer key for words within a passage. We
checked two kinds of proposed word correspondence in a separate
[blind reading](reading.md). Both use **correct, unique first choices** from the
main Gap rule and remove overlap flags.

## One Mass, two uses

In the first [training pass](plan.md), aligned words bracketed the following
intervals. We saw the words and their positions. Addresses were restored for
inspection afterwards. The examples use folded tokens from
[Hooke's Bible in Basic English and Young's Literal Translation](../../corpus/editions/README.md).
Brackets mark the two collections between consecutive aligned origins.

| Restored reference | BBE                               | YLT                              |
| ------------------ | --------------------------------- | -------------------------------- |
| Matthew 22:44      | `lord [be seated] at`             | `lord [sit] at`                  |
| 1 Kings 1:46       | `solomon [is seated] on`          | `solomon [hath sat] on`          |
| Luke 22:55         | `and [they were seated] together` | `and [having sat down] together` |

The Mass `seated` appeared in 171 BBE training passages. In YLT, `sit` appeared
in 77 and `sat` in 47. Of the proposed passage pairs, 21 supported the first
link in a common interval and eight the second. The support fractions are 21/248
and 8/218. Both links survive because the rule can accept a partner favored from
either side.

John 6:10 is in a new book. The first `seated` occurs in an instruction, the
second in a description of those already seated. The path uses these positions,
starting at zero after projection.

| BBE            | YLT         | Weight |
| -------------- | ----------- | -----: |
| `seated` at 6  | `sit` at 7  |      8 |
| `seated` at 17 | `sat` at 20 |      8 |

The second possibility has **less** training support. If the second `seated`
must take the earlier `sit`, the other agreements cannot all be retained in
order. The best alignment gives up 32 units out of 80. Two readers marked the
second `seated` directly corresponding to `sat`. Two others judged it related to
`sit` but in a different use. Literal order already found this passage. The
learning here concerns how to place words within it.

## How we chose the comparisons

Each panel has 64 different passages. A selected BBE word x has a chosen YLT
counterpart y and an alternative z in the same passage. All comparisons exclude
common spellings across the two sides for those words and simple similarities of
spelling. The two partners earn equal individual weight for x. Sampling used a
fixed digest order with caps on repeated words and triples. The
[selection procedure](reading.md) was frozen before opening the test answers.

- **Competing** requires that both partners were already learned. Forcing the
  alternative occurrence must reduce the best total after fully realigning both
  sides of it. In 33 of the 64 cases the chosen pair has no more training
  support by the normalized fraction than the alternative.
- **Recovered** requires no literal share of first place. In this panel z
  belongs to another learned alignment in the same passage. The writer had never
  accepted x with z. This is an easier comparison for local meaning.

Sixteen AI readers from the same model family worked in separate fresh sessions.
Each received the [rubric](rubric.md) and one packet of 32 displays. They saw
the two passages with just one marked occurrence on each side. No address, rule,
score, other displayed alternative or other reader's response was supplied. Each
displayed pair received two ratings. Four different readers therefore examined
each source occurrence. There was no adjudication. One packet (`c413f845fbe9`)
initially lacked a letter. Its reader returned an indexed response restoring
that letter. The other 31 matched the original order.

## Results

Both readers must give M to count a direct correspondence. The broader count
accepts M or P from each reader, including correspondences in an expression. In
every row below no passage qualified on both sides. The middle row is a subset
of the first.

| Panel                            | Cases | Direct chosen | Direct alternative | Including expressions chosen | Including expressions alternative |
| -------------------------------- | ----: | ------------: | -----------------: | ---------------------------: | --------------------------------: |
| Competing                        |    64 |            39 |                  2 |                           51 |                                 4 |
| Competing with no higher support |    33 |            18 |                  1 |                           26 |                                 3 |
| Recovered                        |    64 |            38 |                  0 |                           45 |                                 0 |

The exact ratings agreed on 247 of 256 displays. Agreement between runs of a
single model family can reflect shared knowledge, conventions or biases. No
reader supplied any training observations. These judgments concern a selected
set of successful alignments. Each panel contains eight examples each of `you`
and `will`. Job supplies 30 of the 64 recovered examples.

## Would the closer word do as well?

In a [check added after reading](proximity.py), choose whichever of y and z is
closer to x in **fractional position**. For a word at zero-based position i in a
projected row of length n, use `(i + 0.5) / n`. Compare absolute differences.
There were no ties.

| Panel                            | Same partner as the full path | Both M using path | Both M using proximity | Both M or P using path | Both M or P using proximity |
| -------------------------------- | ----------------------------: | ----------------: | ---------------------: | ---------------------: | --------------------------: |
| Competing                        |                       60 / 64 |                39 |                     38 |                     51 |                          51 |
| Competing with no higher support |                       30 / 33 |                18 |                     16 |                     26 |                          25 |
| Recovered                        |                       58 / 64 |                38 |                     35 |                     45 |                          41 |

These [results](tables/proximity.tsv) show that the alignments often respect a
much simpler positional constraint. Very few cases distinguish the two rules.
The alternative in each comparison already comes from a selected pair of words
in an answer found by the full procedure. Proximity alone has not been tested
here as a method for finding the passage or generating those pairs.

## Did the highlighted correspondence decide the match?

In a [supplementary check](diagnostic.md) fixed after the main plan and before
scoring, we changed whether one occurrence of x could align with **any
occurrence of spelling y** in each of the 4,480 choices. Each alignment was free
to change. The correct candidate repeats y in six competing and ten recovered
cases.

| Panel             |  n | Removing x → y lowers the correct score | Removing it costs unique first place | Adding just it to literal order restores unique first place from a miss |
| ----------------- | -: | --------------------------------------: | -----------------------------------: | ----------------------------------------------------------------------: |
| Competing         | 64 |                                      59 |                                    3 |                                                                       6 |
| Competing, both M | 39 |                                      39 |                                    2 |                                                                       3 |
| Recovered         | 64 |                                      55 |                                    5 |                                                                      41 |
| Recovered, both M | 38 |                                      36 |                                    1 |                                                                      24 |

The last column requires an original literal miss. There were nine such
Competing cases (four with both M) and all 64 Recovered cases. A link can be
sufficient with only literal agreements, yet dispensable once several
correspondences are available. In the recovered panel, just three examples
passed both tests of sufficiency and necessity.

- In **Job 9:34** (`1569`), `fear` can match `terror` or `afraid` for six units.
  `afraid` had greater direct support in training. The whole path favors
  `terror` by 31 to 27. Both readers judged it direct and both judged `afraid`
  related but distinct. Removing the permission to use `terror` lets another
  passage win.
- In **Job 8:14** (`1527`), `hope` takes `confidence` over `trust` by 21 to 19.
  The readers prefer `trust`. Removing the disputed link puts three passages
  ahead. In **Job 31:24** (`2091`), the same choice by 63 to 31 is judged
  direct. Here `faith` takes `trust` later in the path.
- In **Job 17:4** (`1747`), the second `you` matches `dost`. A neighboring
  `thou` better expresses the pronoun. Both readers marked no specific
  correspondence. Adding just that `you` → `dost` permission makes the correct
  answer win. Removing it from the full set changes neither its score nor its
  rank. Of 13 recovered choices judged N by both readers, eight were sufficient
  on their own alongside literal order.

The [ratings](ratings.tsv), [joined cases](tables/panel.tsv),
[disagreements](tables/reading.txt) and [changes](tables/diagnostic.txt)
preserve these distinctions. See [how to replay them](reproduce.md).
