# Agreement among earlier paragraphs

On 26,900 held-out openings, using the strongest single earlier paragraph
recovered **5,377** continuations exactly. Agreement among earlier paragraphs
recovered **5,567**. The gain was 190 openings, or 0.71 percentage points. Most
of the improvement over the original 4,178 came from letting a different
paragraph compete in the first place.

In a [separate experiment](synthesis/README.md), we required two words that **no
single earlier paragraph could supply**. A change of origin recovered 16 of 283
exact endings. Thirteen of those word sequences were absent from all 3.56
billion training positions, even after case folding and removing punctuation and
numbers.

## A useful prediction and a mistake from the same two rows

The [DialIdol article](https://en.wikipedia.org/?curid=5210476) includes
paragraphs listing several possible outcomes and then naming the person
eliminated. In two earlier paragraphs, the name in the ending was the last one
in the list. The program could reuse that relation with two different later
lists.

| Test paragraph and visible positions | Single source chose | Two earlier rows agreed on | Name in the article |
| ------------------------------------ | ------------------- | -------------------------- | ------------------- |
| 54,936 at 26                         | Michael Johns       | Carly Smithson             | Michael Johns       |
| 54,939 at 21                         | Carly Smithson      | Brooke White               | Brooke White        |

Paragraphs 54,930 and 54,932 supplied both agreements. The same positional
evidence made a useful prediction and a factual error. It can show where a name
fits and still fail to tell us which person the text describes.

This is one way of testing the interaction of Mass, Mobility and Meaning in
[Similarity from Symbols](../../../../symbols.md). Repeated written symbols
supply origins. The relative positions of changing intervals suggest which other
symbols may occupy those positions. Testing the proposal against other rows lets
us ask whether this movement recurs. It gives us evidence about the use of a
name in this particular frame. Inferring the outcome of an event from the name's
position remains unreliable.

## Which paragraphs get a say?

Use the [article prompts](../origins.py) unchanged. Each supplies the current
visible prefix and an earlier paragraph selected partly because the latter
repeats a word. This concentrates the experiment on a small fraction of cuts
where a transfer could be useful. Lists, headings, tables and short records
occur alongside prose. The cut can be right at the paragraph end.

Look back up to 16 paragraphs within the same article. Allow any opening of 4
through 64 positions that ends with the same three Masses as the current prefix.
For each paragraph keep its best cut by ordered alignment. Prefer the longest
uninterrupted matching suffix when choosing among paragraphs. See the
[plan](PLAN.md) for ranking and tie rules.

Each paragraph proposes up to four endings. It can copy its literal tail,
substitute whole intervals changed in the opening wherever they recur, or repeat
a portion of a changed interval by matching positions from either edge. For
instance, when `Blue Kite` becomes `Amber Crane`, a repeated `Kite` can become
`Crane`. A second row ending in a different repeated word can independently
propose the same `Crane`.

A paragraph counts once for each distinct proposal. Choose among proposals whose
source has the longest exact suffix. Count support across all aligned
paragraphs, then count how many **different original endings** produced that
support. Use the alignment and a fixed proposal order to settle remaining ties.
With one aligned paragraph this gives whole-interval transfer.

## Results on held-out articles

We froze the [plan](PLAN.md), [source selection](donor.py),
[agreement rule](select.py), [comparisons](run.py) and [scoring](score.py)
before looking at test outcomes here. Several studies share these test articles.
On development articles the main gain over a single source was larger, 5,033
versus 4,580 out of 25,049.

Score the next six token positions, including End once if reached earlier.
Require exact case, punctuation and order. The main panel removes openings if
the target or **any** competing source paragraph has a whole match or a
contiguous match of 32 or more case-folded tokens in training. This is an
evaluation filter. The continuation rule itself uses the prompt only.

| Selection                                             | Openings | Original donor | Best single donor | Agreement |
| ----------------------------------------------------- | -------: | -------------: | ----------------: | --------: |
| All                                                   |   32,005 |          4,887 |             6,744 |     6,998 |
| Remove overlap for target and original donor          |   28,118 |          4,283 |             5,625 |     5,849 |
| Remove overlap for every donor                        |   26,900 |          4,178 |             5,377 |     5,567 |
| First selected cut in each paragraph when it survives |   11,322 |          1,290 |             1,813 |     1,879 |
| Multiple matching paragraphs                          |   17,200 |          2,506 |             3,666 |     3,856 |
| Six text positions before End                         |   19,609 |          2,710 |             3,268 |     3,382 |
| Many lowercase words in the opening                   |    2,728 |            563 |               632 |       641 |
| At least two words in the answer                      |   23,393 |          3,715 |             4,317 |     4,434 |
| Those words unseen together in the prompt             |   17,320 |          1,404 |             1,304 |     1,336 |

The last six rows are subsets of the main panel. The lowercase screen requires
at least 12 lowercase alphabetic tokens and at least two thirds of the opening
alphabetic. It cannot establish that the text is prose. For the last row,
case-fold the author continuation and retain only alphabetic tokens. Require
that run to be absent from each earlier paragraph in the prompt and from the
visible prefix. On these openings the **original donor still led**. Its
preference for a word that recurs in the earlier row was useful when the author
combined words in a new way.

The 26,900 openings come from 11,451 target paragraphs in 3,797 articles.
Agreement changed 1,953 answers from the strongest single-donor rule. It gained
395 exact answers and lost 205. The number of successes increased on 97 articles
and decreased on 38. The mean change giving every article equal weight was +0.26
percentage points. Removing the ten largest articles by opening count left a
gain of 183. Removing just the article with the largest gain left 159. Repeated
cuts on a page cannot be counted as independent replications.

| Scoring horizon                               | Eligible | Single | Agreement |
| --------------------------------------------- | -------: | -----: | --------: |
| Next position                                 |   26,900 | 16,824 |    16,862 |
| Next three positions                          |   25,649 |  8,663 |     8,743 |
| Next six positions, allowing End at the sixth |   21,150 |  3,562 |     3,681 |
| Through six or End, case folded               |   26,900 |  5,401 |     5,591 |

### What helped?

| Comparison on all 26,900 main openings                        | Exact |
| ------------------------------------------------------------- | ----: |
| Original donor with whole-interval transfer                   | 4,178 |
| Admit other matching paragraphs, keep original alignment rank | 5,375 |
| Prefer longest suffix among these, single source              | 5,377 |
| Copy from that single source                                  | 3,953 |
| Vote among literal copies                                     | 4,006 |
| Vote among whole-interval transfers                           | 5,500 |
| Vote among both copies and transfers                          | 5,541 |
| Use all four proposals, cap support at two                    | 5,545 |
| Use all four, omit the distinct-ending tie rule               | 5,562 |
| Use all four with the tie rule                                | 5,567 |
| Pair each old ending with the next old opening in a cycle     | 4,600 |

Breaking the correspondence between old openings and their own endings lost 967
exact answers. The distinct-ending tie rule changed only 36 answers and gained
five on balance. Removing a single article erased that gain.

Where at least two rows supported the winning answer, 3,021 of 6,059 answers
were exact. Where at least two different old endings supported it, 788 of 1,642
were exact. These groups are selected by the predictions themselves. The
comparison that removes the tie rule better isolates its contribution.

Any proposal from any aligned paragraph could have supplied 7,213 answers.
Requiring a source with the longest matching suffix left 6,783 available. Even
perfect selection among those options would miss most continuations. The
[two-source experiment](synthesis/README.md) tries to construct a new option
from material split between rows.

## Reproduce

Use the [full article preparation](../../../corpus/articles/README.md) and its
overlap files. Run from the repository root. The unit tests use only Python and
small constructed rows.

```bash
python3 -m unittest ai.training.parallel.articles.history.test_history
sha256sum -c ai/training/parallel/articles/history/freeze.sha256
for split in dev test; do
    python3 -m ai.training.parallel.articles.origins --split "$split"
    python3 -m ai.training.parallel.articles.history.run --split "$split"
    python3 -m ai.training.parallel.articles.history.replay --split "$split"
    python3 -m ai.training.parallel.articles.history.score --split "$split"
done
```

The ignored directory `tmp/symbols/parallel-articles/history/` holds `dev.tsv`
and `test.tsv` with zero-based global paragraph number, visible token count and
proposal, in the original request order. The matching `.panels` files preserve
alternatives, donor IDs, counts and controls. A [separate replay](replay.py)
streamed both splits in physical order, recomputed the best alignment lengths
and tallied the support sets before reading the target paragraph. All 29,652
development and 32,005 test proposals agreed, and the prefixes matched the
original text.

Article examples are drawn from the 1 November 2023 snapshot by
[English Wikipedia contributors](https://huggingface.co/datasets/wikimedia/wikipedia/tree/main/20231101.en)
under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Page
links identify the contributors' articles. The table abbreviates the tokenized
continuations to names.

After both studies have run,
`sha256sum -c ai/training/parallel/articles/history/outputs.sha256` compares
both splits' proposals and the training-query results to the recorded runs.
