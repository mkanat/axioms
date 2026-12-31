# Could a better choice between ties explain the gains?

Even a perfect choice among **all** literal proposals from both alignments would
recover 2,154 of 17,282 changed test endings. Moving the opening Collection
recovered **2,413** without seeing the answers. Most of the actual continuations
still fell outside the available choices.

In the [recurrence study](../plan.md), **Move** writes a continuation by
transferring an opening Collection X into the position where other opening
Collections recurred in training. **Prefer** uses that answer when the winning
form contains a return and has at least two votes. Otherwise it uses the
[whole suffix continuation](../suffix/plan.md). The votes count occurrences, so
the same training page may contribute more than once.

## One vote per training page

The [first check](plan.md) changes both ballots in the same way. Keep only the
first occurrence per training page, then in a separate trial keep only the last.
At a shared cut, narrower opening widths come first. Finally keep all votes but
break ties by the latest witness. Keep the writing positions, widths and
selected origins fixed throughout. Each row compares the suffix with Prefer
under the same conditions. Page gains and losses compare total correct answers
on each held-out page, since several openings can overlap.

Here we count only openings where X and both origins qualified. At all other
positions Prefer takes the suffix answer automatically. A page cap affects the
voting step alone. The experiment can still draw on patterns repeated in
multiple articles, and the choice of origins still uses every eligible training
occurrence.

On **231,001 test openings** with six real tokens remaining, spanning 35,011
pages, all four rules gained more than 2,000 exact answers. On the 40,010
shorter endings, requiring every remaining token plus End gave 20,105 for
ordinary Suffix and 20,384 for Prefer.

| Votes                      | Changed | Suffix | Prefer | Gains | Losses | Pages better / worse |
| -------------------------- | ------: | -----: | -----: | ----: | -----: | -------------------: |
| All                        |  17,282 | 22,500 | 24,577 | 2,413 |    336 |            790 / 180 |
| First per page             |  17,299 | 22,500 | 24,567 | 2,407 |    340 |            790 / 180 |
| Last per page              |  17,255 | 22,497 | 24,570 | 2,410 |    337 |            791 / 178 |
| All with latest tie choice |  17,283 | 22,622 | 24,656 | 2,390 |    356 |            794 / 189 |

Reversing ties changed 83,574 of Prefer's outputs. The size of its advantage
over Suffix was more stable than the individual continuations.

## Which answers were available?

In development, 1,661 of the 2,074 net gains came when several suffix
continuations tied for first and Move had a unique winner. The same group
accounted for **74.7%** of the net gain on test. This table partitions the
ordinary test result by ties before substituting the spelling of X.

| Tied        | Openings | Changed | Gains | Losses |    Net |
| ----------- | -------: | ------: | ----: | -----: | -----: |
| Neither     |  118,013 |   6,464 |   736 |    258 |   +478 |
| Suffix only |   71,502 |   8,534 | 1,595 |     44 | +1,551 |
| Move only   |   17,498 |   1,017 |    33 |     28 |     +5 |
| Both        |   23,988 |   1,267 |    49 |      6 |    +43 |

The development pattern led to a [second check](limits.md). Take only those
openings with six real tokens left where Prefer actually changed the suffix
answer. Give the suffix the benefit of perfect hindsight. How often was the real
answer among the highest vote counts, or anywhere in the column of training
proposals? Ask the same for Move. The latter count includes singletons. Two
different return positions that spell the same continuation retain separate
counts. Only these hypothetical scores consult the answer before choosing.

A [third check](donors.md) holds B and C fixed at exactly the origins used by
Move. Ask what would be possible if we could choose perfectly among all
six-token sequences **before** substituting X. This separates the extra evidence
from a second origin and the ability to move the opening Collection. The
combination of both literal sources provides a stronger comparison.

| Test, 17,282 changes  | Actual choice | Perfect tie choice | Any proposal |
| --------------------- | ------------: | -----------------: | -----------: |
| Suffix                |           336 |                535 |        1,784 |
| Literal at B and C    |           259 |                420 |        1,824 |
| Either literal source |             — |                  — |        2,154 |
| Move                  |         2,413 |              2,490 |        4,857 |

Of the 2,413 wins, **2,211** used six-token answers missing from both literal
sets. This is a local test of what those alignments could supply. Another
passage could still have contained the answer.

Suffix and Move could both supply 1,480 of the actual answers. Only Move could
supply 3,377 and only Suffix could supply 304. **Neither could supply 12,121**.
Move also missed 2,444 answers that appeared among its own alternatives. Perfect
tie resolution would recover just 77 of those misses. The larger obstacles here
were finding witnesses and choosing between proposals of unequal support.

## Development

Development had 234,165 eligible openings with six real tokens left, on 35,345
pages. Ordinary votes gained 2,074 exact matches. Counting the first training
occurrence per page gained 2,066, the last gained 2,067 and changing both tie
choices gained 2,083. On 40,658 shorter endings, requiring all words and the
first End gave 20,493 exact suffix continuations and 20,751 with Prefer.

| Development, 17,621 changes | Actual choice | Perfect tie choice | Any proposal |
| --------------------------- | ------------: | -----------------: | -----------: |
| Suffix                      |           361 |                582 |        1,783 |
| Literal at B and C          |           280 |                490 |        1,805 |
| Either literal source       |             — |                  — |        2,113 |
| Move                        |         2,435 |              2,516 |        4,783 |

Of Move's 2,435 exact continuations, 2,307 were absent from every proposal at
the **selected suffix** and 2,279 were absent from both literal sources.
Changing the length of the suffix or the source of training evidence could admit
other proposals. Even after pooling the Suffix and Move proposals, 12,509 of the
17,621 actual answers were still missing. These figures concern changes made by
the rule. They do not establish that it should make the same exchange elsewhere.

## Independent replay

We started with the [prepared English leads](../../corpus/README.md), retaining
their tokenization and split. A [fresh encoding](rebuild.py) of 310,334,614
training tokens in 6,249,159 pages reproduced all 3,261,610 spelling IDs, row
boundaries, counts and alphabetic flags. The [reverse scan](count.cpp) checked
that the position table covers every token exactly once in the required order.
At each cut it tracked the next return of each possible width of X. This
recovered 12,703,560 returns among 910,489,510 possible alignments. The same
172,807 frames passed the support checks. Every one of their 32,216,268 sites,
including 1,741,380 with a return, agreed with the training ledger.

The rule requires three pages and three Xs separately. We found **one** base
frame with no way to pair three distinct Xs with three distinct pages. In frame
159589, one page supplied both a single initial word and a four-token Collection
starting with that word. The other two pages shared one different opening. To
test this, regard an observed page and X as a pair. With at least three of each,
a failure occurs exactly when all pairs are covered by a single page and a
single X. One of these must belong to the first observed pair, so
[two checks](ledger.hpp) suffice. We checked this again for each selected
extension after seeing the openings.

[Recomputing each decision](decisions.cpp) examined lengths from longest to
shortest, retained distinct witnesses, and sorted all eligible continuations.
Each successive column occupies a contiguous interval of equal prefixes. The
replay compared all counts, ties, winning witnesses, transferred positions and
literal alternatives with the original writer. Every decision matched. Each
selected extension also had three mutually distinct page and X pairs. The
opening checks used only the prefix and the verified training tables.

| Split       |  Pages | Pages used | Eligible cuts | Width and frame options examined |
| ----------- | -----: | ---------: | ------------: | -------------------------------: |
| Development | 63,781 |     37,830 |       274,823 |                          329,537 |
| Test        | 63,625 |     37,579 |       271,011 |                          325,049 |

## Reproduction

The [development](dev.txt) and [test](test.txt) tables include all combinations
of tie group and voting rule. `selected` counts cuts where Prefer used Move.
`changed` counts cuts where that changed the suffix's words. `altered` and
`switches` compare the resulting Prefer answers and decisions to use Move,
respectively, against ordinary Prefer. In the second table, `s` denotes Suffix,
`m` denotes Move, `top` admits every proposal tied for first and `any` includes
all proposals. `forms` counts answers with multiple ways to spell them using
transferred or literal tokens. `gain_unique` and `loss_unique` count answers
missing from the other side's proposals. The third table compares the literal
sources. `new` counts Move wins missing from both.

Generate the recurrence and suffix tables first. Run these commands from the
repository root with Python 3.12 or later and a C++20 compiler. Allow 5 GiB of
working memory and 1 GiB of extra disk.

```sh
code=ai/training/recurrence/checks
raw=tmp/symbols/encyclopedia
work=tmp/symbols/recurrence
study=$work/encyclopedia
out=$work/checks
mkdir -p "$out"
sha256sum -c ai/training/recurrence/issued.sha256
sha256sum -c "$code/before.sha256" "$code/donors.sha256"
python3 -m unittest ai.training.recurrence.checks.test_rebuild ai.training.recurrence.checks.test_donors
for program in count decisions sensitivity
do
    g++ -std=c++20 -O3 -Wall -Wextra -Werror "$code/$program.cpp" -o "$out/$program"
done
python3 -m ai.training.recurrence.checks.rebuild train
"$out/count" "$raw" "$study"
for split in dev test
do
    python3 -m ai.training.recurrence.checks.rebuild "$split"
    "$out/decisions" "$raw" "$study" "$split"
    "$out/sensitivity" "$raw" "$study" "$work/suffix" "$split" "$out/$split.tsv"
    python3 -m ai.training.recurrence.checks.pages "$split" > "$out/$split.scores"
    python3 -m ai.training.recurrence.checks.limits "$split" > "$out/$split.limits"
    python3 -m ai.training.recurrence.checks.donors "$split" > "$out/$split.donors"
    cat "$out/$split.scores" "$out/$split.limits" "$out/$split.donors" | cmp - "$code/$split.txt"
done
sha256sum -c "$code/results.sha256"
```

[Page and tie choices](sensitivity.cpp) are generated from the training ledger
and the visible openings. [Scoring](pages.py) and
[checking whether answers were present](limits.py) then use the full text.
[Searching unaltered rows](donors.py) works backwards from the true answer to B
and C. All three follow-up plans and their code were recorded before evaluating
the recurrence test. The checks retain the original source material and
assumptions about Mass. Distinct pages can repeat a formula. Exact agreement
rewards the particular words and punctuation an author used.
