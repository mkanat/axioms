# Two sets of continuations voting by column

The [earlier comparison](../README.md) found that requiring full agreement
helped with whole replies. Allowing partial agreement helped more on the first
position. Here we ask how much information is in **the number of offers still
agreeing** as each successive position becomes fixed.

## A repeated choice

Use the same double ties. G comprises the leading alignment offers and D the
leading continuous offers with contributors from outside every retained
alignment article. Compare their spelled positions, including End.

Take the first [column](../../../../../../symbols.md#1-similarity-by-column).
For a spelling present in g members of G and d members of D there are `g × d`
matching pairs. For example, if two offers on each side begin with `west`, that
gives four pairs. Three on one side and one on the other beginning with `east`
give three. Keep `west` and compare the next column among the surviving offers
only.

**Pair** repeats this through six positions or until no agreement remains.
Retain every tie at a step. The next comparison requires agreement on the entire
prefix, so offers from different surviving branches cannot supply parts of one
reply. Resolve any remaining choice in G by [Tie](../../README.md). If the two
sides never agree, keep Tie. The reciprocal comparison writes from D, resolving
differences by earliest outside contributor, or keeps One without agreement. The
two choices can take different remaining branches. The counts describe pairs of
possibilities and can reuse a contributor many times.

## Development

Of 128,540 double ties, **77,052** had some common first position and 3,669 had
several equally supported first choices. The [plan](plan.md) specifies Pair
against counting among G alone as the first-position comparison. The all-column
controls use every supporting observation. The G and D counts here give one vote
to each distinct leading proposal.

| Rule                                                    | First, of 128,540 | Two, of 127,403 | Three, of 125,807 | Six, of 119,846 |
| ------------------------------------------------------- | ----------------: | --------------: | ----------------: | --------------: |
| Literal column vote, One                                |            37,495 |          13,281 |             5,538 |             376 |
| All retained alignment votes by column                  |            36,561 |          13,008 |             5,585 |             456 |
| Earlier column rule then Tie                            |            36,595 |          13,156 |             5,722 |             545 |
| Tie                                                     |            31,931 |          11,218 |             5,112 |             574 |
| Longest shared prefix                                   |            36,593 |          13,244 |             5,799 |             567 |
| G alone                                                 |            36,308 |          13,062 |             5,684 |             550 |
| Count G only on common prefixes                         |            37,537 |          13,433 |             5,810 |             561 |
| Count D only on common prefixes                         |            37,584 |          13,334 |             5,787 |             560 |
| Count pairs only at the first position                  |            37,913 |          12,331 |             5,355 |             550 |
| **Pair**                                                |        **37,916** |      **13,484** |         **5,822** |             560 |
| Pair with all literal leaders, including shared sources |            37,899 |          13,464 |             5,811 |             531 |
| Reverse D during comparison                             |            32,586 |          11,077 |             5,060 |             566 |

Pair gained 5,266 correct first positions and lost 3,658 against G alone. The
gain occurred on cuts where agreement was possible, 31,427 versus 29,177.
Elsewhere retaining Tie gave 6,489 to G's 7,131. Across the first double tie per
article, Pair gained 1,198 and lost 946. On the screen excluding shared
paragraphs or runs of 32 it gained 5,182 and lost 3,605. Against One by column
the overall gain was much smaller, 6,847 against 6,426. On later paragraphs
alone One by column had 24,473 correct first positions to Pair's 24,307.

Repeated voting after the first column contributes only **three net first
positions** over stopping that comparison at the first. Only a tied maximum
there can change the result at that position. At two positions the increase is
1,153, at three 467 and at six ten. On the literal side the repeated comparison
gave 37,162 first positions and 423 sixes, compared with 34,753 and 377 for D
alone. These results suggest that one set can usefully restrict the other, with
the clearest effect near the start of a reply. For whole replies
[Common](../README.md) still gave 598 exact sixes.

A surviving agreement fixes the beginning of an offer. Should the writer then
reconsider the rest? See
[writing again at a new cut](../../live/rollout/README.md),
[the counts](dev-report.txt), [the direct pair check](dev-audit.txt) and
[reproduction details](reproduce.md).
