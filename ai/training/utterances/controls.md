# How much of an ending was already there?

The [main experiment](README.md) compares exact endings. We also asked whether
the additional words occurred as a Collection, what the selected utterance
dictated about End, how dependent the result was on a few writers, and whether
the new continuations made sense.

All Tatoeba examples and proposed changes on this page use
[CC BY 2.0 FR](https://creativecommons.org/licenses/by/2.0/fr/) sentences. The
links give IDs and owners.

## Earlier words constrain later ones

Keep the chosen source fixed and change only what we do with its ending. Here
are exact completions including punctuation on the 94,693 test prompts. Gains
and losses compare against copying this ending.

| How the change is carried forward                                  |   Altered |     Exact |    Gained |   Lost |
| ------------------------------------------------------------------ | --------: | --------: | --------: | -----: |
| Keep the original ending                                           |         0 |     5,883 |         0 |      0 |
| Repeat the opening exchange literally wherever its old word recurs |     1,481 |     5,857 |        37 |     63 |
| Read the opening exchange in reverse                               |     2,466 |     5,935 |       102 |     50 |
| Use changes observed before the opening word                       |     3,651 |     5,908 |       181 |    156 |
| Change the same positions to each word's most common other form    |     8,187 |     6,442 |       622 |     63 |
| Use only the actual signed distance                                |     6,850 |     7,004 |     1,184 |     63 |
| Require the reverse majority as well                               |     6,171 |     6,975 |     1,112 |     20 |
| Make only the most strongly witnessed change                       |     8,187 |     7,040 |     1,220 |     63 |
| **Forward majority**                                               | **8,187** | **7,048** | **1,228** | **63** |

The most common other form sums all votes for a word's changed majority
decisions, pooling across opening exchanges. Ties take the first recorded
alternative. The one-change rule breaks ties by earliest affected position.
Requiring reciprocity removed many harmful changes and some useful ones. The raw
count of next words agrees with the main result. Forward got 20,009, copy 18,926
and the most common changed form 19,344.

For instance, `Tom` → `She` went with `interesting` → `else` in two of three
cases. In reverse it was only two of 20. Applying the forward rule to
[CK's 3201614](https://tatoeba.org/en/sentences/show/3201614) gave
`She told us an else story.` Copying the tail gives the actual answer in
[CK's 314071](https://tatoeba.org/en/sentences/show/314071).

## Source selection matters

| Source priority                      | Copied | Forward majority |
| ------------------------------------ | -----: | ---------------: |
| Earliest matching training ID        |  2,320 |            2,817 |
| Latest matching ID                   |  2,060 |            2,344 |
| Strongest later change, then opening |  4,223 |            6,551 |
| Strongest opening, then later change |  5,728 |            7,091 |
| Strongest opening, then earliest ID  |  5,883 |            7,048 |

The strength of a later change is the largest vote count for a reciprocal change
applicable within that particular ending. Only 5,095 prompts had exactly one
source row. On those, forward gained 46 and lost five. There were 35,363 unique
highest opening scores. The other 47,150 covered prompts required a tie
decision. In 17,535 prompts the best score was zero.

We also enumerated **every possible source**. The exact ending was available
from some unchanged source on 20,257 prompts. With projection, 22,050 had some
successful source. The change added 2,070 opportunities and removed 277. The
writer selected 7,048 successful sources. Giving the same vote to every matching
source and choosing the most common projected ending gave 6,896. We settled
frequency ties here by iterating opening positions from left to right, then rows
in ID order. The opportunity counts use the answers after generation. They
cannot be treated as predictions.

## Did the system compose new sequences?

For this question, use the [corpus normalization](../corpus/tatoeba.md) on both
the proposed ending and all 1,635,630 training rows. Fold case, ignore
punctuation, strip internal apostrophes and hyphens while preserving word
boundaries. An ending is new if its sequence of words occurs **nowhere as an
uninterrupted interval**, even inside a longer training row.

- Of 31,386 actual endings absent from training, 25,461 prompts had a one-change
  source. Trying every possible source could recover only 455. The chosen one
  recovered **188**. Of the 3,600 attempts that yielded a new word sequence, 188
  matched exactly.
- Restrict the 31,386 to the 29,527 endings of at least three words. The forward
  rule recovered **186**, the most common other form 121, Close seven and
  Nearest two.
- Of the 188 new exact endings, 176 changed one word from the earlier ending,
  eleven changed two and one changed three. The longest contiguous stretch
  reused anywhere in training was one word shorter than the whole ending in 143
  cases, two shorter in 33, three shorter in ten and four shorter in two.

Among the 8,187 changed endings, 1,416 used **only distances unseen** for those
exact exchanges in the recorded training pairs. The check includes single and
losing votes. Twenty-seven recovered the whole ending, five with a new word
sequence. For example, the direction `Mary's` → `Tom's` went with `she's` →
`he's` twice in two cases. Neither had the five-position separation in
[CF's 6416676](https://tatoeba.org/en/sentences/show/6416676). Given
`Tom's family is happy`, we recovered `that he's back home.` in
[CK's 2044943](https://tatoeba.org/en/sentences/show/2044943).

The three-change example is particularly revealing. Given `She forgot to ask`,
we composed `him what she'd planned to ask him.` from
`her what he'd planned to ask her.` Both
[8525741](https://tatoeba.org/en/sentences/show/8525741) and
[8525742](https://tatoeba.org/en/sentences/show/8525742) are credited to CH.
Their IDs are consecutive. This is a success at producing a new sequence and
also evidence of how closely related two entries can be across the split.

## How concentrated are the results?

These subsets overlap. The owner field can be missing, and ownership is only a
proxy for authorship. Require two known fields for comparisons of different
owners. The Tom and Mary check excludes exact tokens in the prompt, reference,
source and proposed ending. The comparison of nearby IDs is a check for batches
of similar entries.

| Restriction                                         | Prompts | Exact forward | Gained over copy | Lost |
| --------------------------------------------------- | ------: | ------------: | ---------------: | ---: |
| Opening absent from development panel               |  79,882 |         6,625 |            1,139 |   60 |
| Opening absent anywhere in normalized training text |  51,488 |         4,756 |              802 |   42 |
| No Tom or Mary, source available                    |  52,930 |         3,412 |              447 |   30 |
| Different named owners                              |  50,971 |         3,745 |              727 |   25 |
| Different named owners, neither CK                  |  21,791 |         1,373 |              131 |    7 |
| Source in largest training component                |     640 |            63 |                3 |    1 |
| Source and target IDs less than 100 apart           |   3,102 |         1,160 |              259 |   12 |
| Combined exclusions                                 |  10,141 |           422 |               25 |    3 |

The exploratory final row requires a source, both opening exclusions, no Tom or
Mary, different named owners neither of whom is CK, IDs at least 100 apart and a
source outside the largest training component. Only 376 endings changed there.
The absolute gain over copying was 22. This is a much smaller effect than in the
closely numbered cases.

The training evidence is concentrated too. Of the 90,846 directed decisions to
change a word, 31,238 used only a single known owner across all supporting
pairs. The reverse directions can describe the same observations. Of 168,428
decisions to keep a word unchanged, 1,779 met the repetition threshold using the
same word at different positions of a single row pair.

We rebuilt all training observations and selected sources after removing every
one of CK's 597,886 training rows. The remaining 1,037,744 rows gave 4,121 exact
endings by copying and 5,181 by forward projection. On the 28,434 test questions
credited to CK, the totals were **1,090 and 1,381**, with 295 gains and four
losses. With CK's training rows included the corresponding figures were 2,376
and 2,753. Excluding an owner still allows another writer to use the same
templates.

## What did the chosen row say about End?

The writer keeps the source's word count and its final mark. Among 82,513
answered prompts it predicted the correct word count 25,788 times. Taking the
most common length among the possible source rows scored 27,812. Some row had
the requested length in 69,326 cases. Restricting training sources to twelve
words prevents reaching longer utterances this way.

The selected mark matched 81,436 times. Always placing a period would get
73,988. Among 8,077 actual questions, 7,912 got a question mark. Among 448
exclamations only 58 got the right mark.

After scoring the four-word test we repeated the procedure at several cuts. Use
only the 33,503 actual test rows selected at all four widths. A longer prompt
supplied more information and also left fewer words to recover. It sharply
reduced the chance of finding any eligible source.

| Words given | Source available | Next word | Entire copied | Entire projected |
| ----------: | ---------------: | --------: | ------------: | ---------------: |
|           3 |           32,048 |     5,924 |           304 |              462 |
|           4 |           26,149 |     6,399 |           896 |            1,252 |
|           5 |           16,212 |     5,372 |         1,612 |            2,058 |
|           6 |            9,256 |     4,181 |         2,375 |            2,799 |

Seeing one more true word can even disqualify the earlier source. Moving from
five to six words recovered 861 full endings and spoiled 120.

```sh
for width in 3 5 6; do
  python3 -m ai.training.utterances.study test --width "$width"
done
python3 -m ai.training.utterances.end --cuts
```

## How did the completions read?

Take the first 40 prompts in the predetermined order with a matching source.
Then take the first 40 additional prompts for which forward projection changed
the ending and produced a new sequence of at least three words. This selection
uses no measure of success. The second group specifically favors novelty by one
procedure. It is useful for seeing its risks.

Show each complete utterance, folded to lowercase, to two AI readers with no
method or reference labels. Each saw at most one candidate per prompt. Use the
same ratings for identical strings. Two sets of six agents agreed on 414 of 427
distinct three-way ratings. They share an underlying model and may make the same
errors. There were no human judgments. A displaced ending takes the next
prompt's projected answer within the same group, wrapping at the end.

| Ending             | Both judged natural, first 40 | Both judged natural, 40 new endings |
| ------------------ | ----------------------------: | ----------------------------------: |
| Held-out reference |                            40 |                                  38 |
| Copy               |                            32 |                                  23 |
| Forward            |                            32 |                                  25 |
| Close              |                            31 |                                  30 |
| Nearest            |                            25 |                                  28 |
| Displaced          |                             3 |                                   0 |

Only three of the first 40 changed under forward projection. Two of the 40
matched the actual ending. In the new group **none of the 40** reproduced the
writer's choice, though readers agreed that 25 read naturally. Eight became
natural by changing the copied ending and six ceased to be natural. Allowing
strained but grammatical readings gave 29 projected and 35 copied. The gain at
exact reconstruction supplies little evidence for a general improvement in
writing quality.

See the [rubric](rubric.md), [individual ratings](ratings.tsv) and
[assignment code](readings.py). Running
`python3 -m ai.training.utterances.readings prepare` reconstructs the blind
displays locally. The [reproduction commands](README.md#reproduce-the-counts)
check the ratings against the text hashes.
