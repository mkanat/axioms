# What changes when English alternatives outnumber Simple ones?

In development, **1,493 of 2,016** Simple introductions found the linked page
among 5,313,695 ordinary English introductions. This used the
[main ranking](README.md) and let the document frequency limit grow with the
English pile. Hiding the opening and restricting the search to lowercase
alphabetic words left **435 of 2,016** correct.

Two results qualify that success. Keeping the original absolute frequency limit
gave the advantage to a simpler count of shared spellings. And when we removed
half the original English alternatives, the strict reciprocal test proposed a
wrong page for more than half the visible questions with a missing counterpart.

## Two separate runs

Each question enters exactly one run. The same 171,811 training rows and the
same 5,139,868 extra English alternatives reappear. Calibration had appeared on
the English side of earlier training studies. Development came from a separate
English allocation. Both searches were sealed before either was scored.

| Run                                            | Questions | Simple pile | English pile | Scaled English limit | Pre-scoring checksums                        |
| ---------------------------------------------- | --------: | ----------: | -----------: | -------------------: | -------------------------------------------- |
| [Calibration](results/calibrate.report.tsv.xz) |     9,833 |     181,644 |    5,321,512 |                1,874 | [15 files](results/calibrate.answers.sha256) |
| [Development](results/dev.report.tsv.xz)       |     2,016 |     173,827 |    5,313,695 |                1,956 | [15 files](results/dev.answers.sha256)       |

The [new search](search.cpp) reproduced all 275,324 original calibration and
56,448 original development decisions across 14 methods and two projections. The
checks include proposed counts, top scores, chosen rows, tie counts and reverse
agreement for the main method. Each question supplied many dependent
comparisons. All accuracy denominators include abstentions.

## Where the linked page is lost

A qualifying spelling or adjacent pair can appear in at most 64 Simple
paragraphs. The English limit is either 64 or 64 times the English to Simple
size ratio, rounded down. Admission requires at least one shared qualifying
origin. In each row below, `original` searches only the original alternatives.
`Rescored` searches those alternatives using frequencies from the expanded pile.
`Expanded` then allows the extra alternatives to win.

| Run         | Projection | English limit | Admitted | Original correct | Rescored correct | Expanded correct |
| ----------- | ---------- | ------------- | -------: | ---------------: | ---------------: | ---------------: |
| Calibration | Visible    | Fixed         |    8,748 |            8,290 |            7,709 |   6,631 (67.44%) |
| Calibration | Visible    | Scaled        |    9,645 |            8,290 |            8,271 |   7,174 (72.96%) |
| Calibration | Hidden     | Fixed         |    2,027 |            2,390 |            1,655 |   1,341 (13.64%) |
| Calibration | Hidden     | Scaled        |    3,985 |            2,390 |            2,422 |   1,939 (19.72%) |
| Development | Visible    | Fixed         |    1,800 |            1,709 |            1,577 |   1,357 (67.31%) |
| Development | Visible    | Scaled        |    1,974 |            1,709 |            1,700 |   1,493 (74.06%) |
| Development | Hidden     | Fixed         |      420 |              532 |              350 |     293 (14.53%) |
| Development | Hidden     | Scaled        |      867 |              532 |              539 |     435 (21.58%) |

The admission column applies to both rescored and expanded. Before expansion the
original search admitted 9,627 and 3,865 linked pages in calibration and 1,975
and 839 in development, visible and hidden respectively.

With the scaled limit in development, rescoring the visible alternatives lost 33
answers and gained 24. Added rivals then took another 207. In the hidden search,
rescoring lost 18 and gained 25, then added rivals took 104. The fixed limit had
a separate cost even before the new competitors could win. For example, in
hidden development it eliminated every qualifying link to 419 of the 839
formerly admitted counterparts. The complete changes in both directions are
available for [calibration](results/calibrate.transitions.tsv.xz) and
[development](results/dev.transitions.tsv.xz).

Ties account for little of the main result. With the scaled limit, 55 visible
and 159 hidden development questions tied for first. Counting a linked winner in
a tie of `k` as `1/k` yielded 1,491.87 and 435.94 correct. The method abstained
on five visible and 635 hidden questions.

## The cutoff reverses the comparison

These are correct choices on the expanded piles. `Bag` counts distinct shared
spellings among exactly the proposals available to `places`. `Single` uses
qualifying individual words. `Pair` uses qualifying adjacent pairs. `Anywhere`
omits the signed displacement tiebreaker. `Reflected` reverses one paragraph for
that tiebreaker. The [direct definitions](../direct.md) give all 14 orderings.

| Run         | Projection | Limit  | Places |   Bag | Single |  Pair | Anywhere | Reflected | Origin count |
| ----------- | ---------- | ------ | -----: | ----: | -----: | ----: | -------: | --------: | -----------: |
| Calibration | Visible    | Fixed  |  6,631 | 6,658 |  4,377 | 5,938 |    6,586 |     6,205 |        6,775 |
| Calibration | Visible    | Scaled |  7,174 | 6,389 |  6,311 | 6,394 |    7,121 |     6,962 |        7,135 |
| Calibration | Hidden     | Fixed  |  1,341 | 1,436 |    367 | 1,253 |    1,321 |     1,125 |        1,446 |
| Calibration | Hidden     | Scaled |  1,939 | 1,760 |  1,114 | 1,765 |    1,873 |     1,676 |        1,928 |
| Development | Visible    | Fixed  |  1,357 | 1,393 |    883 | 1,246 |    1,354 |     1,298 |        1,407 |
| Development | Visible    | Scaled |  1,493 | 1,354 |  1,318 | 1,337 |    1,487 |     1,459 |        1,485 |
| Development | Hidden     | Fixed  |    293 |   312 |     78 |   276 |      283 |       236 |          301 |
| Development | Hidden     | Scaled |    435 |   382 |    237 |   402 |      424 |       378 |          433 |

In visible development with the fixed limit, `places` alone solved 175 questions
and `bag` alone solved 211. Scaling changed those counts to 273 and 134. Hidden
development went from 34 and 53 to 106 and 53. Both cutoffs favor `places` over
the reflected tiebreaker. The direct contribution of the signed tiebreaker over
`anywhere` was much smaller. In the scaled development search, it gained 18
visible answers and lost 12, gained 26 hidden answers and lost 15. Both rankings
already use exact adjacency.

## When the openings differ

Use the expanded pool with the scaled limit. Cells give correct answers out of
all questions in each overlapping group. The `fresh` check excludes either
complete introduction recurring in paired training or any added alternative,
after case folding. The combined restriction requires fresh, nonempty, distinct
openings with no shared lexical spelling among the two sets of first four
positions and no common contiguous six positions. The checks use the original 96
positions, including punctuation, for both projections.

| Group                         | Calibration questions | Visible | Hidden | Development questions | Visible | Hidden |
| ----------------------------- | --------------------: | ------: | -----: | --------------------: | ------: | -----: |
| Same title                    |                 8,806 |   6,526 |  1,768 |                 1,795 |   1,354 |    397 |
| Different titles              |                 1,027 |     648 |    171 |                   221 |     139 |     38 |
| Fresh                         |                 9,793 |   7,173 |  1,939 |                 2,011 |   1,493 |    435 |
| Disjoint first four           |                   382 |     170 |     49 |                    84 |      36 |     14 |
| No shared six                 |                 3,325 |   1,606 |    170 |                   610 |     287 |     32 |
| Combined                      |                   267 |      88 |     13 |                    54 |      13 |      2 |
| Combined and different titles |                    77 |      22 |      2 |                    19 |       3 |      0 |

Only 40 of the 54 combined development questions admitted the linked page with
everything visible and 17 after hiding. The bag comparison solved 14 and five.
The corresponding admissions in calibration were 209 and 96, with 59 and eight
solved by the bag comparison. A lowercase name or repeated description can still
be distinctive. With no common lexical spelling the linked page cannot be
admitted at all, as happened on 17 calibration and five development pairs.

## Does a reciprocal answer show that a counterpart exists?

Remove odd-numbered English rows from the independently shuffled original pile
before counting origins. Keep every added page. The scaled English limits become
1,842 in calibration and 1,924 in development. After prediction, the key showed
4,933 present and 4,900 absent calibration targets, and 986 present and 1,030
absent development targets.

The correct columns count successful choices among present targets. The false
columns count any selection on an absent target. A different page can still be
relevant. `Mutual` requires a unique winner in both directions against all
alternatives. The last three restrictions per run also require the stated number
of qualifying origins.

| Run         | Restriction            | Visible correct | Visible false | Hidden correct | Hidden false |
| ----------- | ---------------------- | --------------: | ------------: | -------------: | -----------: |
| Calibration | None                   |           3,655 |         4,733 |          1,014 |        3,263 |
| Calibration | Unique                 |           3,645 |         4,348 |          1,000 |        2,768 |
| Calibration | Mutual                 |           3,281 |         2,604 |            882 |        1,515 |
| Calibration | Mutual, at least two   |           3,179 |         2,591 |            851 |        1,468 |
| Calibration | Mutual, at least four  |           2,906 |         2,070 |            647 |          634 |
| Calibration | Mutual, at least eight |           1,816 |           484 |            296 |           34 |
| Development | None                   |             751 |         1,005 |            211 |          717 |
| Development | Unique                 |             750 |           917 |            210 |          610 |
| Development | Mutual                 |             675 |           542 |            194 |          326 |
| Development | Mutual, at least two   |             658 |           540 |            181 |          320 |
| Development | Mutual, at least four  |             606 |           456 |            148 |          137 |
| Development | Mutual, at least eight |             379 |           111 |             59 |           11 |

The original strict rule uses two origins. In development with the target
removed it accepted **540 of 1,030** visible claims (52.4%) and **320 of 1,030**
hidden claims (31.1%). Even among present targets it made 122 visible mistakes
and 180 hidden ones. Overall 658 of 1,320 accepted visible answers and 181 of
681 accepted hidden answers were right.

Requiring eight origins reduced the absent-page rates to 10.8% and 1.1%. That
stricter rule recovered only 38.4% and 6.0% of the present targets. A word and a
pair containing that word can supply two origins. Reciprocal preference
establishes that each paragraph ranked the other first among the available rows.
Its reliability depends on which alternatives were available, how much text was
visible and how often there really was a linked page to find.
