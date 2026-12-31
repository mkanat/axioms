# From a shared position to a Similarity decision

**The strongest recurring Voynich pair was `chedy / shedy`.** Each chose the
other in all five training groups under both readings of uncertain spaces. They
occupied additional common positions on withheld folios in every group of the
main reading. We can therefore propose a relationship worth using in further
alignments. We cannot tell if these are variants of one form, forms with a
shared grammatical role, or symbols for related concepts.

In English we can check the last possibility separately. Within a position that
several words could occupy, the system preferred the more closely related noun
about **57%** of the time. Nearly all of that result was already available from
literal neighbors. This distinction matters for the
[recursive proposal in the paper](../../../symbols.md#alignment-by-mobility).

[Plan](similarity_plan.md) · [Procedure](similarity.py) ·
[Scores](results/similarity.tsv) ·
[Voynich pairs](results/similarity-neighbors.tsv) ·
[Alignment examples](results/similarity-links.tsv)

## A worked example

In group `s0` the [contrast search](english/constraints.md) found that `pchedy`
and `shar` favored different initial signs in the next position. Two lines
meeting those conditions gave us candidates for comparison.

| Training locus | Origin | +1   |
| -------------- | ------ | ---- |
| f106v.25       | shar   | chol |
| f115r.26       | pchedy | dal  |

Each appeared here once. That alone says little. Remove the columns that
qualified them, then try to align occurrences elsewhere. Some examples follow.
Each cell shows a fragment of a different line.

| Other placement of `chol` | Other placement of `dal` | What aligned                         |
| ------------------------- | ------------------------ | ------------------------------------ |
| `otain chol` (f113r.28)   | `chcthy dal` (f83v.3)    | Words following `otain` and `chcthy` |
| `chol kol` (f21r.6)       | `dal tol` (f75v.46)      | Words preceding `kol` and `tol`      |
| `chol l` (f111r.37)       | `dal qol` (f75v.40)      | Words preceding `l` and `qol`        |

How did the program put `kol` and `tol` together? It compared the sets of words
**following** them, away from the position being investigated. Among origins
with at least two such witnesses in common, each selected the other. Now the
program can align `chol` and `dal` immediately before them.

There were eight such links between different origins. Of the combined remaining
positions, `chol` and `dal` shared 75/550 literally and 79/533 after aligning
origins. Some positions coalesce, so adding eight links does not add eight to
the intersection. On the same rule `chol` was closer to `dal` (14.82%) than to
`dar` (12.87%). The literal comparison already favored `dal`.

The held group contains **`qokeey chol`** on f99v.23 and **`qokeey dal`** on
f82r.21. Neither combination appeared in training. We predicted a relationship
and checked for any fresh position in common. We did not predict `qokeey`
specifically. The two candidates also occur often, giving them many chances to
share a position.

## How to read the candidate list

For each direction take the ten strongest training contrasts. Place the two
alternative origins at zero and retain neighbors whose facing sign votes for the
observed origin. A neighbor qualifies for comparison with others in that same
slot. Two words can qualify on the same side of a contrast or on opposite sides.

Record each word's set of immediate signed positions. Discard all twenty
contrasts' defining columns in their respective directions, even those used by
other groups. Require two remaining positions. At each stage compare the size of
the intersection with the size of the union. This is an experimental
implementation of the paper's alignment by sets of positions. The second stage
merges mutual best origins in each direction using the outward evidence
described above. Alphabetical order settles equal best matches.

Two ways to read the output answer different questions.

- [Most links](results/similarity-links.tsv) shows the five pairs per group
  supported by the most alignments between _different_ origins. This favors
  frequent words. The `chol / dal` example headed the first Voynich list.
- [Mutual choices](results/similarity-neighbors.tsv) is a follow-up. Among all
  alternatives sharing any eligible slot, require at least two common aligned
  positions. Keep each other's first choice by fraction shared. `literal_pair`
  repeats that selection with the original positions. The `new` column gives
  positions shared on held folios and missing from both training rows. `+1dchol`
  means one place after `dchol`.

Of 149 distinct mutual pairs in the main reading, 129 appeared in only one fold.
The table lists all pairs that appeared at least three times. The last two
columns count main folds with a literal mutual choice or at least one fresh
common position, respectively, among the folds selecting the pair.

| Pair               | Main | Ambiguous spaces joined | Also literal | Fresh position |
| ------------------ | ---: | ----------------------: | -----------: | -------------: |
| `chedy / shedy`    |    5 |                       5 |            5 |              5 |
| `alain / keeedy`   |    3 |                       0 |            3 |              0 |
| `chol / ol`        |    3 |                       1 |            3 |              3 |
| `dchedy / dshedy`  |    3 |                       2 |            3 |              1 |
| `qokaiin / qokain` |    3 |                       3 |            2 |              1 |
| `tair / teol`      |    3 |                       0 |            2 |              0 |
| `qokedy / qokeedy` |    3 |                       3 |            0 |              2 |

**`qokedy / qokeedy` is the clearest example of the extra step changing the
result.** The literal procedure missed that mutual choice in all three main
folds that selected it with alignment. The additional `e` is also a reason to
suspect an ordinary variation in Mass. In contrast, `chedy / shedy` needed no
second alignment. The five folds share training text and the two readings share
most boundaries. Recurrence measures stability on this text.

## Can the score pick out related concepts in English?

One example from sample 1, group `s0`, illustrates both the opportunity and the
risk. The training text gave `an effort`, `a process` and `an address`. After
the defining columns were removed, `effort` shared no literal position with
either alternative. The system aligned `effort in` with `process of` because
`in` and `of` have similar outward positions. That gave `process` one shared
position out of eight and `address` zero. In WordNet the first noun senses of
`effort` and `process` have the common parent _activity_. This example was
chosen after inspection. Common prepositions can also link unrelated words.

For the [five English samples](english/README.md), compare X to Y and Z within
one learned slot. Require all three spellings to have noun entries. One
alternative has the specified relationship to X and the other lacks it. The
learner sees neither the dictionary nor any part-of-speech labels. WordNet
grades spellings, so a word might have been used with a different sense or even
as a verb. No stemming or expansion to unobserved forms.

Match the alternatives by training count in groups of 1, 2–3, 4–7 and so on.
Within each slot, X and count group, average all such choices with half for
ties. Average these group scores equally. The shuffled control reassigns the
same participating origins within each direction by a fixed hash order. The
spelling comparison uses just the first and last sign in their respective
positions.

| Independent noun relationship     | Groups | Literal | Aligned | Shuffled | Spelling |
| --------------------------------- | -----: | ------: | ------: | -------: | -------: |
| Shared sense or immediate parent  | 23,211 |  56.59% |  56.97% |   56.57% |   53.22% |
| Same test using only first senses |  4,795 |  57.63% |  57.61% |   57.60% |   54.45% |
| Shared broad noun file            | 93,629 |  54.28% |  54.60% |   54.25% |   50.63% |

The first row's aligned result ranged from 55.82% to 59.31% across the five
samples. **There is some information about related concepts in the other
positions of words fitting the same rule.** The extra gain from merging
different origins is small and disappears on the first-sense test.

## What survives on other folios?

Repeat the comparisons with two checks available in both texts. Require all
three words to occur in held text and match the alternatives' held counts in the
same bins as above, separately from training counts. A fresh position must be
missing from both training rows. Document means a Brown excerpt or a held folio
group. These checks measure different properties.

| Test                           | Groups | Literal | Aligned | Shuffled | Spelling |
| ------------------------------ | -----: | ------: | ------: | -------: | -------: |
| English, same document         | 94,304 |  50.61% |  50.55% |   50.60% |   50.33% |
| English, fresh shared position | 32,483 |  53.77% |  53.73% |   53.74% |   50.93% |
| Voynich, same folio            | 12,980 |  55.58% |  56.26% |   55.56% |   51.64% |
| Voynich, fresh shared position | 19,133 |  53.47% |  53.07% |   53.72% |   52.12% |
| Joined, same folio             | 10,008 |  54.14% |  54.35% |   54.20% |   52.12% |
| Joined, fresh shared position  | 13,904 |  53.98% |  53.66% |   54.04% |   52.44% |

The English document test is close to 50% even where the dictionary detects a
relationship. Folio overlap may reflect local repetition, section, writing
conventions or subject matter. We cannot use it as a calibrated measure of
Meaning.

### What did the second alignment contribute on its own?

In a [stricter follow-up](results/similarity-exact.tsv) require identical counts
for the two alternatives and equal spelling scores relative to X. Count
comparisons directly here. On the English shared-sense-or-parent test, literal
scores earned 54.21% and aligned scores 54.49% in 615,455 comparisons. Where the
literal rows tied and the alignment made a choice, it got 16,995/31,322 right
(54.26%). Restricting to first senses gave 1,809/3,731 (48.49%). On fresh
Voynich positions it settled only 12 such comparisons, getting six right.
Joining ambiguous spaces gave seven of 14. These counts reuse words and choices,
sometimes in several contrasts.

The useful output today is a list of proposed Similarity relationships with
their supporting positions. Using these as established Meaning relationships in
a further round risks reinforcing spelling and frequency effects.

The [five-round follow-up](reciprocity.md) tested that risk, transferring
positions only when a proposed relationship survived repeated checks.

## Reproduction

Prepare [the same English and Voynich inputs](english/README.md#reproduction).
Download the
[WordNet archive distributed by NLTK](https://github.com/nltk/nltk_data/blob/gh-pages/packages/corpora/wordnet.zip)
for the independent noun check. The program verifies its digest.

```sh
curl -fLsS https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/corpora/wordnet.zip -o tmp/voynich/wordnet.zip
python3 -m unittest ai.training.voynich.construct.test_similarity
python3 -m ai.training.voynich.construct.similarity
```

Sum each method's credits in `similarity.tsv` and divide by the summed `groups`
for a test and sample set. In the exact table divide doubled credits by twice
`n`. `breaks` and `right` count decisions and successes on literal ties.
`control` and `correct` do the same for shuffled partners.
