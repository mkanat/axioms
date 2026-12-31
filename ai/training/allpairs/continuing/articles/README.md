# When do more signed positions help?

With 32 positions visible, let a [matrix cell](../../condition/README.md) retain
every training occurrence consistent with its clues. Now allow any of the
earlier positions to narrow that cell. On 58,214 articles **All** recovered
21,770 next tokens, against 19,207 with only the nearest three positions. The
[same comparison on books](../README.md) went the other way.

Allowing gaps in the positions made a much smaller difference. The consecutive
rule got 21,727. And of 3,116 continuations where All recovered six real tokens,
**3,113 already occurred together in training**. The additional geometry often
helps to retrieve a known Collection. The rare successes on unseen combinations
tell us considerably less about Meanings.

[Protocol](plan.md) · [Sealed forecasts](test.sha256) ·
[All paired comparisons](test-pairs.tsv) · [Diagnostics](test-details.tsv) ·
[Independent check](test-audit.txt)

## A test of the representation in use

The [index](../../../corpus/links/index/README.md) covers 3,391,170,214 training
tokens in 48,642,388 paragraphs. Each word or punctuation mark in the prompt
supplies its signed distance to the next position. Try them from nearest to
farthest. To add one, we must still have witnesses for some one answer in two
different training articles. The [nine rules](../plan.md) differ in which
intersections they try or accept. They share all training observations. Each
rule proceeds on its own generated Masses until End or six tokens. We use no
titles, link destinations or words from elsewhere on the test page.

Use one eligible paragraph per test article, selected by hash. Take the first 32
tokens as supplied text, including paragraphs ending exactly there. There were
58,140 distinct prompts. We also use a
[screen](../../../prose/files.md#checks-after-writing) to remove paragraphs
sharing an exact run of 32 or more tokens anywhere with training. On this sample
it removes 3,511 paragraphs. Only 1,049 prompts were themselves seen intact.
Shorter expressions, near copies and templates can still recur. The articles
come from the [May 2026 release](../../../corpus/links/README.md).

| Rule                                                       | Next / 58,214 | Next screened / 54,703 | Six real / 51,491 | Six screened / 48,206 | Six new / 34,795 |
| ---------------------------------------------------------- | ------------: | ---------------------: | ----------------: | --------------------: | ---------------: |
| Literal                                                    |        22,014 |                 18,927 |             4,097 |                 1,899 |                0 |
| Suffix                                                     |        21,727 |                 19,157 |             2,977 |                 1,470 |                0 |
| Three                                                      |        19,207 |                 17,382 |               478 |                   295 |                0 |
| All                                                        |        21,770 |                 19,138 |             3,116 |                 1,585 |                3 |
| Reverse                                                    |        16,451 |                 14,901 |               159 |                    89 |                0 |
| Even                                                       |        21,706 |                 19,099 |             2,996 |                 1,511 |                1 |
| Odd                                                        |        21,396 |                 18,790 |             2,975 |                 1,493 |                4 |
| Both                                                       |        21,928 |                 19,352 |             2,781 |                 1,342 |                2 |
| Keep                                                       |        22,152 |                 19,522 |             3,043 |                 1,538 |                2 |
| [Earlier strong literal](../../../prose/literal/README.md) |        22,894 |                 19,809 |             4,176 |                 1,952 |                0 |
| [Earlier combined](../../../prose/combined/README.md)      |        23,349 |                 20,248 |             4,467 |                 2,214 |               77 |

Next includes End. Six requires six actual tokens to remain. The last column
also requires that the answer occurs neither in training nor in the prompt,
after screening the paragraph. The last two rows use prior sealed decisions on
the identical requests. They choose specifically for one and six, and the
combined rule can use earlier paragraphs. They give context for the scores. They
do not isolate the effect of an individual comparison.

## Where the decisions differ

- All changed 23,629 first answers against Three, gaining 5,275 and losing
  2,712. On screened paragraphs it gained 4,412 and lost 2,656. **Reverse**
  retained the three nearest positions and the inventory of earlier words, but
  reversed their order. It lost to Three. The order of the earlier Masses
  matters.
- All used a position beyond three on 51,487 first decisions and left gaps on
  37,489. Against **Suffix** it gained 1,973 first answers and lost 1,930. On
  screened paragraphs it gained 1,869 and lost 1,888. On the screened six-token
  test it gained 212 and lost 97. Permitting gaps changes which witnesses
  survive even when the net score barely changes.
- **Keep** preserves the local Three answer if the deeper intersection still
  contains even one instance of that answer. It recovered 1,468 first answers
  that All missed and lost 1,086, but for six real tokens it gained 103 and
  lost 176. This is a secondary comparison.
- All could carry the previous Collection forward unchanged except for shifting
  and adding its answer on 166,647 of 259,575 transitions. Of 167,265
  transitions following a gapped choice, 108,256 carried. The program checked
  every carry against a fresh search. All repeated at least one consecutive pair
  in 263 replies against 697 for Three.
- On all prompts, counting a correctly timed earlier End as completion, All
  recovered 11,555 through two and 5,298 through six against 7,971 and 2,529 for
  Three. Of 6,723 early endings All stopped at the right place 2,610 times,
  regardless of words. All stopped early in 8,690 replies and late in 3,731. Of
  its 46,653 six-token outputs, 43,220 occurred in training.
- A [follow-up](joint.txt) checked the union on the hardest column. Five targets
  were recovered by at least one of the nine rules. All five differ from the 77
  recovered by the earlier combined writer. Finding those five with the answer
  key does not give a way to select them in advance.

On [development](dev-pairs.tsv), the first 1,000 eligible articles gave All 491
and Three 387 first hits. That convenience sample had considerably more overlap
than test. The same [search source](../write.cpp) ran for all nine cases,
unchanged from the book experiment. The runner, scorer, protocol and tests were
[fixed before test](before-test.sha256). Article separation prevents repeated
prompts from a single page dominating results. It does not eliminate dependence
between authors, subjects or repeated descriptions. Exact matches count one
continuation only.

## Checks and reproduction

Use the [article index](../../../corpus/links/index/README.md) and
[earlier prose files](../../../prose/files.md). From the repository root run

```sh
sha256sum -c ai/training/allpairs/continuing/articles/before-test.sha256
sha256sum -c ai/training/corpus/links/index/prepared.sha256
python3 -m unittest ai.training.allpairs.continuing.articles.test_articles
for split in dev test
do
  python3 -m ai.training.allpairs.continuing.articles.run "$split" --workers 8
  python3 -m ai.training.allpairs.continuing.articles.audit "$split"
  python3 -m ai.training.allpairs.continuing.articles.score "$split"
done
python3 -m ai.training.allpairs.continuing.articles.joint
```

The eight-process test writer took 14 min 44 s on this host. Use fewer workers
to reduce memory. The development run used three. Replaying ten development
prompts across the batch boundaries in one process reproduced all 90 reply lines
byte for byte. The [audit](audit.py) agreed with an independent earlier
single-witness search on every one of its 58,067 supported first decisions. The
remaining 147 used the global fallback. [Scoring](score.py) verifies prompts and
held-out row boundaries, the [prior decisions](test-sources.sha256) against
training addresses, and copy flags on exact matches. In the paired table,
compare each row's `n` before subtracting. At six, comparisons involving the
historical authors always require six real tokens even on the `all` panel.
