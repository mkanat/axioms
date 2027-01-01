# Checking the change in the particular sentence

Replacing `come` with `go` in PG-19 `pg10021` gives two different results. Both
readers agreed on both.

| Original                               | After substitution                   | Grammar |
| -------------------------------------- | ------------------------------------ | ------- |
| Miss Bennett had come up in the lift … | Miss Bennett had go up in the lift … | Fail    |
| … she heard Bruce come up in the lift. | … she heard Bruce go up in the lift. | Pass    |

This is a real match from [the second block](extension.tsv), paragraphs 566 and
1,148. The book, change, missing side, and word on the other side are identical.
The training corpus contained `had come` but no `had go`. It contained neither
`Bruce come` nor `Bruce go`. It did contain `go up`.

The [100M map](README.md) chooses B using the observed Mobility of A and B
across the whole corpus. Now inspect the particular position. **Warn against the
change if an immediate position is witnessed with A alone.** A position for
which neither has evidence can still be used. This is a test of whether the
pattern of missing evidence matters, not a deduction that a change is
impossible.

## First comparison

For this single-change experiment, B must need at least one new signed neighbor.
A placement without a warning has no side witnessed for A alone. Among the
earlier designated uses the following numbers passed.

| One use per                | Warning | No warning |
| -------------------------- | ------: | ---------: |
| Source word                | 457/494 |    691/718 |
| Source word, two new sides | 615/676 |    416/446 |
| Book                       | 814/955 |    937/974 |

We [planned a fresh comparison](local-plan.md) in 1,000 other books. Among
2,996,365 eligible internal positions, 628,728 had a mapping. Of the 92,175 with
a new signed neighbor, 44,890 raised the warning and 47,285 did not. Select one
use per book in each group by digest. Of 961 books with an opportunity, 923
supplied both kinds.

| On the same 923 books | Pass | Fail | Unclear | Both readers failed |
| --------------------- | ---: | ---: | ------: | ------------------: |
| Warning               |  792 |  103 |      28 |                  87 |
| No warning            |  870 |   40 |      13 |                  32 |

This gained 125 passes and lost 47. It often compared different substitutions.
Only **22 of 923** kept the same source word. Taking one use of each kind per
directed pair, without insisting on the same book, gave 173 versus 182 passes
out of 200, gaining 20 and losing 11. The [full counts](local-results.tsv) and
[paired changes](local-changes.tsv) include another perspective. Keeping the
first use per book regardless of warning gave 873/961. Refusing warned changes
would keep 461/485 and discard **412 good answers** along with 51 failures and
13 uncertain cases.

## Same word pair in the same book

To control for the change of vocabulary, require exactly one missing side for B.
Fix the book, A, B, which side is missing and the exact token on the other side.
Choose two different paragraphs, one where that side had been seen with A and
one where neither word had been seen there. Use at most one such match per book.
The words on the missing side and the rest of the paragraph can still differ.

| Block                          | Matched / books | Warning passes | No warning passes | Gained | Lost | Net points |
| ------------------------------ | --------------: | -------------: | ----------------: | -----: | ---: | ---------: |
| [First](matched-results.tsv)   |     1,317/3,000 |          1,198 |             1,235 |     66 |   29 |      +2.81 |
| [Fresh](extension-results.tsv) |     1,715/4,000 |          1,578 |             1,626 |     83 |   35 |      +2.80 |
| [Combined](pooled-results.tsv) |     3,032/7,000 |          2,776 |             2,861 |    149 |   64 |      +2.80 |

The warning replicated, with a smaller advantage than the uncontrolled
comparison. The two conditions had **227 versus 153 failures** and 29 versus 18
uncertain outcomes. Even treating the 29 uncertainties on the warning side as
passes and none on the other side as passes still leaves 56 additional
grammatical results without the warning. Requiring both readers to agree on
success gives 2,752 versus 2,839. No-warning success was 94.36% overall. The 153
failures are only two above the maximum 151 compatible with 95%. The difference
from that cutoff is fragile.

There were 497 distinct directed substitutions. The most frequent source was
`on`, in 483 matches. Omitting it yielded 2,311 versus 2,391 passes in 2,549
comparisons. Of the net gain of 85, 74 came from a missing left neighbor. Taking
just the last matched use of each direction in the fixed ordering gives 466
versus 475 passes out of 497. Only 23 outcomes change in that last comparison.
Treat the breakdowns as descriptive.

The [first design](matched-plan.md) assessed power on disagreements between the
two outcomes, the only cases that could change the paired result. Under a
hypothetical model of independent discordances, an exact one-sided sign test at
2.5% has 89.68% power at a two-to-one gain ratio with the
[first 95 differences](matched-changes.tsv). This was short of the planned 90%
criterion. We [added a fixed second block](extension.md). Its
[118 differences](extension-changes.tsv) gave 94.30% power under that same
model. It would take at least 71 gains and we observed 83. The
[combined counts](pooled-changes.tsv) are descriptive. These are censuses of the
selected uses, with shared words, editions and potentially shared judgment
errors. They do not establish that the position alone caused the difference.

## Can the program choose a triple?

An additional exploration used the already judged
[600 triples](../compose/books/README.md). For each A → B, check both neighbors
as they stand before any changes. Separately check both as they will stand after
all changes. The baseline is 527/600. Withholding a triple if any change raises
the warning left 233/252 using original neighbors, 191/211 using resulting
neighbors and 121/129 requiring both tests. The last option discarded 406
grammatical triples. See [every mask size](triple-results.tsv) and
[each triple](triple-flags.tsv).

We then [fixed a search rule](search-plan.md) and tested it in another 4,000
books. Keep the original substitutions, require an adjacent pair of edits and
require all three replacement pairs unseen at their exact signed distances. The
final text always has at least one new adjacency. From 5,175,325 paragraphs,
844,378 qualified after duplicate and source checks. The 8,803 possible triples
included 1,710 that cleared both tests. Choose the shortest span and break ties
by digest. The search is allowed to choose a different paragraph in the book.

| Procedure                             | Answered / 4,000 |  Pass | Fail | Unclear | Pass among answered |
| ------------------------------------- | ---------------: | ----: | ---: | ------: | ------------------: |
| First available triple                |            2,093 | 1,820 |  264 |       9 |              86.96% |
| Keep it only if it clears both checks |              359 |   321 |   38 |       0 |              89.42% |
| First triple clearing both checks     |              809 |   735 |   70 |       4 |              90.85% |
| Search, fall back to first available  |            2,093 | 1,848 |  236 |       9 |              88.29% |

Among the same 809 books, the first available triple passed 707 times, the
search result 735. The search changed 450 proposals, 410 to another paragraph.
It gained 59 successes and lost 31. In 1,284 books there was a first answer but
no approved answer. Of those, 1,113 were grammatical. The procedure improved the
paired count. Both initial readers rejected 61 of its 809 outputs, enough to
rule out 95%. See [all subsets](search-results.tsv) and
[paired changes](search-changes.tsv).

## Review

Every designated changed paragraph was judged under the
[grammar rubric](../single/rubric.md). Two independent GPT-6.2 Sol readers at
high effort saw the full paragraph with the replacement marked for single
changes. The triple review used unmarked text. The method and original were
hidden. The lead read disagreements without the votes. Identical displays within
a panel shared decisions. The matched comparisons went to separate packets.
Related search variants could appear in the same packet. Unchanged controls were
mixed in and are excluded from the performance tables.

| Panel                                   | Different votes / displays | Controls passing | Unclear controls |
| --------------------------------------- | -------------------------: | ---------------: | ---------------: |
| [Fresh single changes](local-votes.tsv) |                   83/1,984 |           97/100 |                3 |
| [Matched](matched-votes.tsv)            |                   63/2,754 |          117/120 |                2 |
| [Second block](extension-votes.tsv)     |                   61/3,550 |          120/120 |                0 |
| [Triple search](search-votes.tsv)       |                   77/2,663 |          117/120 |                0 |

[Replay commands](README.md#replay) regenerate every inventory. Manifests record
PG-19 book IDs, zero-based paragraph and word positions and identifiers for
joining the ballots. As in the other panels, a defect already in the paragraph
can affect a judgment.
