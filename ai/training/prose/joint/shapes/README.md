# What can signed triples settle?

At a tie after the longest known ending, the training column itself supplies the
contenders. For each contender Y, check its five signed positions relative to
the visible Masses. Then take each pair of visible Masses together with Y,
requiring all three to occur in their actual places in a single training row.
The ten triples can have ten different witnesses. This tests
[the paper's construction procedure](../../../../symbols.md#using-sentence-matrixes-to-construct-sentences)
with a free ending, alongside the
[earlier supplied-choice comparison](../../overlap/collections/plan.md).

The [design](plan.md) took one eighth of articles by ordinal. Five earlier
Masses had to be visible. One's best continuous ending had to be one to four
positions wide, with at most 256 occurrences. Every candidate tied for the most
votes, including any End, was tried. The last five positions were therefore
already novel before writing. Every candidate was **known after the shorter
ending**. The correction for ties here is separate from the
[selected writer](../selection.md).

## Development

Among 4,334,060 openings on 8,951 articles, 435,309 had qualifying ties on 7,392
articles. There were 1,472,827 contenders and 16,091,520 distinct keys in the
position lookup. Only **91,630** of these ties included the author's next Mass.
Even choosing perfectly within the tie could only match the author 21.0% of the
time.

Each entry counts exact next positions. In the second column every contender
already met all five separate constraints and the contiguous triple constraint.
In the third the five visible Masses and **every** contender were alphabetic.
The screens can overlap.

| Decision                                     | All 435,309 ties | All pairs and contiguous triple, 284,624 | Alphabetic, 115,538 |
| -------------------------------------------- | ---------------: | ---------------------------------------: | ------------------: |
| Earliest site (One)                          |           36,140 |                                   28,478 |               8,766 |
| Most separate constraints met                |           39,154 |                                   28,478 |               9,580 |
| Most triple constraints met                  |           51,136 |                                   38,140 |              12,861 |
| Same triples, spacing free within five       |           49,829 |                                   36,722 |              12,655 |
| Same triples, displacements permuted         |           50,406 |                                   37,569 |              12,863 |
| Most frequent in all training                |           50,602 |                                   37,796 |              12,528 |
| One vote per highest separate count          |           53,033 |                                   39,642 |              13,086 |
| One vote per highest triple count            |           57,435 |                                   43,052 |              14,081 |
| Same votes, spacing free within five         |           56,584 |                                   42,311 |              13,981 |
| Same votes, displacements permuted           |           53,215 |                                   39,826 |              13,155 |
| Only triples touching the last Mass          |           58,085 |                                   43,822 |              14,437 |
| Only triples with no adjacent positions      |           54,445 |                                   41,162 |              13,308 |
| After the last two, then the last one        |           58,251 |                                   43,785 |              14,588 |
| Short, checking successively shorter endings |           58,774 |                                   44,172 |              14,739 |
| Three                                        |           46,136 |                                   36,218 |              11,782 |
| Development-selected literal control         |           62,252 |                                   46,566 |              15,734 |

**A joint observation distinguishes options that separate checks cannot.** On
the 284,624 openings where all separate checks tie and every contender passes
the contiguous triple check, counting occupied triples gained 14,883 and lost
5,221 against earliest order. But much of the improvement survives scrambled
spacing. Frequent words have more opportunities to satisfy even the wrong
geometry.

Allowing counts helps. The ten votes on exact placements still lost to Short by
9,314 gains to 10,653 losses across all ties. Restricting the evidence to four
triples touching the final position did a little better than using all ten.
Three and the selected literal control can leave the tied set. Short always
stays inside. A [follow-up](remaining/) kept openings where shorter ending
counts still tied, up to an original width of three. The signed vote got 975 of
9,759 right against 695 for Short and 721 for the selected literal rule. The
latter comparison gained 558 and lost 304. Most of the net gain came after a
single matching word, where no shorter ending was available. It lost eight on
971 entirely alphabetic cases. On the entire sampled set the net improvement was
just 0.00586 percentage points.

See the [development counts](results/dev.tsv) for all scopes, including paired
changes and article signs, the [independent reconstruction](check/) and the
[running instructions](../reproduce.md). In the `all` rows, each constrained
method keeps One where there is no qualifying tie. The full literal controls use
their own answers throughout.
