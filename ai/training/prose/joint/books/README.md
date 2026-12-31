# Do the extra positions still help on books?

The [main comparison](../README.md) uses observations from encyclopedia
articles. Here we ask whether those decisions survive a change of writing and of
source material. All training counts and words for the book trial come from
[PG-19](../../books/README.md). The [book preparation](../../books/plan.md)
gives every paragraph its own End and excludes specified overlapping works. The
origins and votes are ones we already tried in Wikipedia. That experience
informed the choice of the rules.

## Comparing the two sources

At every nonempty opening, give the writer only the visible prefix in that
paragraph. For one position, count End as a possible exact answer. For six,
require six real author positions and exact agreement throughout. Count
improvements and losses against **One** at **all** eligible cuts, using One
where the new procedure declines. See the [design](plan.md) for the additional
screens.

| Name         | Decision that can replace One                                                                     |
| ------------ | ------------------------------------------------------------------------------------------------- |
| three        | Longest continuous ending on three different works, using its own silence on missing observations |
| primary      | Most matching positions with an earlier origin, then longest continuous ending, for the next Mass |
| original_gap | One differing position using Firm for one and Main for six                                        |
| rare         | Selected earlier-origin decision                                                                  |
| gap          | Selected one-difference decision                                                                  |
| combined     | Selected combination, giving gap priority                                                         |

For articles only, `strong` denotes the improved literal controls determined on
Wikipedia development. Rows with that label under `baseline` use this fallback
instead of One. This lets one see the consequence of the different comparison.

The pooled change in percentage points is `pp`. The average of each book's or
article's separate change is `mean_pp`. Its sample standard deviation across
works is `sd_pp`. These are descriptive measures. A pair of similar works can
repeat material. The `low_pp` and `high_pp` columns show the extreme pooled
changes after omitting a single work, and `rest_pp` omits up to three works with
the largest positive net contributions. A missing denominator gives `NA`.

## Reproduction

Prepare the shared [book files](../../books/README.md) first, including literal
votes and the overlap screen. These commands use the **same** executable sources
as the other studies. Run from the repository root. The first two commands only
require the prepared text, training index and literal decisions. The scoring
calls the separate [common scorer](../../score.cpp) on each replacement decision
and checks its totals. It also recalculates the summary from every book's
counts. For the articles, use the [existing ledgers](../reproduce.md). The final
optional comparison needs the [initial Collection](../../opening/books/plan.md)
assignments as well.

```sh
split=dev
python3 -m ai.training.prose.joint.books.run observe "$split"
python3 -m ai.training.prose.joint.books.run issue "$split"
python3 -m ai.training.prose.joint.books.run verify "$split"
python3 -m ai.training.prose.joint.books.scores books "$split"
python3 -m ai.training.prose.joint.books.scores wiki "$split"
python3 -m ai.training.prose.joint.books.opening "$split"
```

Repeat with `split=test`. Use `dev --pilot` for the writing and opening commands
and `scores pilot dev` in place of the full measurements to exercise the same
code on the small encyclopedia [rehearsal](../../files.md). That exercise uses
the existing pilot initial-Collection ledgers. Its outputs stay in a separate
subdirectory of `tmp/symbols/prose/joint/books/`. Run
`python3 -m unittest ai.training.prose.joint.books.test_books` for small
constructed examples of the weighting, ties, End and silence.

The [reader check](../verify.cpp) inspects every 1,021st start by the fixed
product rule on the two book partitions, and every start in the rehearsal. The
comparison against the [initial Collection](opening.py) uses the union of the
openings on which either writer made an offer. It counts them even if that offer
repeated One. An absent group has no such opportunities.
