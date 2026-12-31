# One difference can reveal a longer alignment

After an opening of arbitrary length, take the longest continuous ending seen in
training. Call its length W. One way to get more evidence is to allow a
different Mass somewhere inside a **longer** ending. Require at least W+1
matches, exactly one difference and agreement on the final Mass. Keep the
longest such alignments in single training paragraphs. See the paper's
[Alignment of Collections](../../../../symbols.md#alignment-of-collections) and
the [search plan](plan.md).

The writer has to find the differing position. To bound the search it takes two
disjoint short Collections that together occur at most 1,024 times. Every
qualifying alignment must match one of them. The search may have to look farther
back than W+2 to find such a pair, up to 32 positions. It can miss shorter
alignments and abstains where no search is possible. Within the chosen minimum
and beyond, all maximal matches are counted, even past 32.

The two principal decisions were fixed after a small rehearsal.

- For **one position**, Firm takes the most common next Mass if it has at least
  two votes or there are at least two extra agreeing positions.
- For **six positions**, Main takes the most common continuation of six or
  through earlier End. It makes no additional support requirement.

Otherwise use the corresponding literal [One](../../literal/plan.md) answer.
Each opening sees the actual preceding paragraph text, even after an incorrect
answer at the preceding cut.

## Development

Of 34,488,176 cuts, 30,252,936 admitted the search. It visited 7,913,255,978
training sites across both lists. 7,469,643 cuts found at least one alignment
when the differing position could be anywhere, 5,290,696 when preserving the
last Mass. Six real positions remained at 31,573,483 cuts.

| Compared with One            | Scored assignments |   Changed |   Gains |  Losses | Articles ahead | Behind |
| ---------------------------- | -----------------: | --------: | ------: | ------: | -------------: | -----: |
| Firm, one                    |          3,613,876 | 1,829,586 | 306,993 | 264,772 |         28,149 | 22,862 |
| Main, one                    |          5,290,696 | 2,891,299 | 384,669 | 430,776 |         23,897 | 30,007 |
| Require two votes, one       |          1,699,705 |   636,562 | 143,382 |  85,693 |         28,842 | 13,333 |
| Free only the last Mass, one |          3,089,112 | 2,826,465 | 159,799 | 621,396 |          6,301 | 49,722 |
| Main, six                    |          4,752,311 | 3,622,519 |  83,162 |  34,388 |         14,076 |  6,790 |
| Firm, six                    |          2,750,638 | 2,037,736 |  77,168 |  25,562 |         13,443 |  4,987 |
| Require two votes, six       |            672,767 |   347,686 |  31,294 |   6,533 |          7,560 |  1,837 |
| Free only the last Mass, six |          2,832,472 | 2,809,977 |  17,254 |  21,465 |          6,802 |  9,869 |

Over all cuts, Firm went from 10,950,083 to 10,992,304 exact next positions.
Main went from 1,889,376 to 1,938,150 exact sixes. Preserving the last Mass
mattered at both horizons. Adding a single extra match without further support
was risky at one. Even Firm lost **36,910** on its own tied first columns and
gained **39,989** where One's first column was tied. These groups can overlap.

The effect depended on the fallback. Relative to the stronger
[development-selected literal answer](../../literal/controls.md), Firm's net
gain fell to 10,235, with 25,323 articles ahead and 26,116 behind. Main retained
43,477 additional sixes. A separate
[selection for the live interface](../selection.md) required stronger support
and allowed the last position to differ only after an unknown last Mass.

### What survived the overlap checks?

| Scope of the scored assignments | Firm gains | Firm losses | Main gains | Main losses |
| ------------------------------- | ---------: | ----------: | ---------: | ----------: |
| Clear paragraphs                |    282,429 |     256,550 |     61,775 |      26,842 |
| All alphabetic targets          |    216,070 |     174,860 |     28,182 |       8,030 |
| One first change per article    |     17,232 |      10,121 |      4,047 |       1,399 |
| New join at first Mass          |    245,453 |     186,528 |     45,901 |       8,757 |
| Author's next six unseen        |    159,782 |     158,848 |          0 |           0 |

Clear excludes a complete paragraph or a 32-position run seen in training.
Alphabetic requires the author to use only alphabetic spellings across the
scored horizon. Here the first change is chosen **among eligible openings**. The
[separate follow-up](../follow.md) takes the first change before checking
six-position eligibility. A new join means the last five and the author's next
Mass were never observed together.

The final row is an important limit. A whole reply from one training row cannot
supply any of the 23,972,324 absent sixes. Even at the first position the small
gain on these cuts becomes a loss of 2,255 on their intersection with clear
paragraphs. The [transfer experiment](../exchange/) asks whether the differing
position itself can support a **new** reply.

See [all rules and scopes](results/dev.report.tsv), the shared scorer's
[first](results/dev.firm.column.checked.tsv) and
[whole](results/dev.main.whole.checked.tsv) comparisons, the
[independent reconstruction](check/) and [reproduction steps](../reproduce.md).
The scorer receives changes to the full stored reply, even at the first horizon.
Its article signs refer to six real positions. Use the first table for
first-position signs and assignment counts.
