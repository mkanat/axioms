# Where can we pick up an earlier account again?

[Writer](README.md) · [Frozen plan](plan.md) · [Checks](checks.md) ·
[Table guide](tables.md) · [Commands](reproduce.md)

Give the writer an old opening paragraph and the beginning of its newer version.
After some new words, where should it rejoin the old paragraph? Training pairs
can agree on **where to resume** even if their actual words are different. The
writer can then take words from the old paragraph it was given. This question
has much more supplied context than ordinary completion.

The [test input](results/test/input) covers 62,581 page pairs. Of these, 32,863
have identical text after folding case, compared with 32,537 before folding.
There is no requirement for an editorial change. These are two extractions of
Wikipedia, so some differences can be due to formatting. All
[writing decisions](results/test/decisions.sha256) were sealed before scoring.

## A new true opening at every cut

| Test                                                        |      Base | Positional vote | Eligible openings |
| ----------------------------------------------------------- | --------: | --------------: | ----------------: |
| All six positions, primary                                  | 2,272,613 |       2,286,730 |         2,893,885 |
| All six where the vote was available                        |     9,268 |          23,385 |           117,583 |
| All six just after the first visible difference per article |     2,852 |           6,205 |            28,088 |
| Next position including End, column vote                    | 2,930,118 |       2,932,077 |         3,268,441 |

[Scores](results/test/scores.tsv) and [paired counts](results/test/paired.tsv).
Six requires that many author positions left. The primary change is **16,421
wins and 2,304 losses**, or 0.49 percentage points. There were more wins than
losses on 8,229 pages and more losses on 942. The rest tied or had no
six-position target. Counting all overlapping openings as independent would
overstate the evidence.

On the 117,583 eligible openings, a literal vote using the **same witnesses**
recovered 11,237. Changing their old tails by rotation gave 16,131. Moving the
return by one position gave 5,071. Using a panel from at least three pages when
available gave 21,511. They need not all have backed the same reply. Choosing
literal words first and transferring afterwards already gave 21,649. Much of the
gain is available from finding the right source and using its positions.

A [second source for literal continuations](results/test/external.tsv) supplies
every paragraph of the larger training collection where the old text provides no
match. This raised the baseline to 2,275,190. Allowing the paired vote gave
2,288,340, a gain of 16,406 against 3,256 losses. Within the eligible
comparisons there were 63,833 targets absent as a unit from the full 2026
training prose, both training lead streams and the supplied texts. The
positional vote reproduced 3,582 of those. The
[stricter spelling check](letters.cpp) retains at least ten letters and excludes
any remaining string that already occurred in those leads or supplied texts,
even across spaces, punctuation or inside words. This left 637 recoveries out of
45,217. The difference can include short spellings as well as changes in how the
letters were grouped.

## Keep going after the first visible difference

Start once per article at this cut. Write six positions at a time, adding each
result to the supplied opening. Require an exact match for every position
through the stated length. The denominator shrinks as paragraphs end.

| Length |  Base | Positional vote once, then Base | Reconsider every six | Author had enough left |
| -----: | ----: | ------------------------------: | -------------------: | ---------------------: |
|      6 | 2,852 |                           6,205 |                6,205 |                 28,088 |
|     12 | 1,870 |                           4,341 |                4,375 |                 26,171 |
|     24 | 1,068 |                           2,588 |                2,598 |                 21,372 |
|     36 |   671 |                           1,617 |                1,623 |                 16,200 |

[Paired drafts](results/test/draft_pairs.tsv). Reconsidering the vote after the
first eligible placement added **just six** exact 36-position answers over using
it once. Staying with the selected source after the first offer gave 1,581.
Replacing the old paragraph with one of similar length from a different article
reduced 12-position agreement to 236 of 26,144 pairs with a swap, compared with
4,374 on their own older paragraphs.

The [draft inventory](results/test/long.tsv) also asks whether the entire target
appeared contiguously in the two training lead streams or either input. Among
14,634 absent 36-position targets the positional writer recovered 769 and
Base 221. The component phrases can still be copied, and the inventory covers
these lead streams only. Among 12,975 openings with fewer than 36 positions
remaining, the writer reproduced the rest and End on 2,621 versus 1,208. It
stopped early 9,227 times across all 29,175 openings.

The [independent replay](results/test/audit.tsv) checked all 3,268,441 primary
positions, 3,078 sampled replays and 256 drafts. The separate blind reading is
pending. These are agreements with recorded text. They do not establish that the
writer independently knew a new fact or that a different answer was bad English.
