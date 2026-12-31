# The same words in two places

Suppose an earlier passage has two commas around a place name, and its new
version has a single comma. Adding the name and a comma **before** that comma
can give exactly the same wording as adding them in reverse order **after** it.
The alignment is ambiguous. The resulting text can still be certain.

The [Barton End example](../examples.md#two-readings-of-the-same-comma) prompted
this secondary comparison after the [first construction results](../README.md).
We use an entire interval as the Collection under analysis, as suggested by
[Similarity from Symbols](../../../../../symbols.md#alignment-of-collections).
All writers see the same earlier and visible words. They get no notice of which
words were removed, how many, or whether any were removed.

## Try it

These examples need no data download.

```sh
python3 -m ai.training.revisions.locations.construct 'A X X B' 'A X B'
python3 -m ai.training.revisions.locations.construct 'A X X B A X X B' 'C B A X B A C'
```

In the first example the surviving `X` may correspond to either position.
Requiring agreement on both the interval and the **exact gap** leaves the
visible text unchanged. Comparing the completed interval between `A` and `B`
restores `A X X B`. With every available transfer required, both readings
produce those exact words. If the later writer intentionally deleted the second
`X`, that apparent certainty will be misleading.

## Read an interval

Take all greatest ordered alignments from the [earlier experiment](../plan.md).
Each alignment makes the same kind of proposal as before. If two successive
visible positions correspond to two ordered earlier positions, insert every
earlier word between the two positions. Unmatched visible words are kept.
Include Start and End as paired boundaries.

1. Put each matched pair that can occur on a greatest alignment into a layer by
   its rank within that alignment. Every greatest path visits every layer once.
   A layer containing a single pair identifies a **fixed origin**.
2. Between consecutive fixed origins, collect the complete sequences of words
   that the greatest alignments would write. If they all agree, write those
   words. Otherwise, keep just the insertions on which all alignments agree
   individually at their precise visible gaps.
3. Repeat over all intervals. Every choice is a subset of the first path's
   proposals. No additional spelling can be supplied by this operation.

The [calculation](origins.py) does not need to enumerate the paths. Start at one
fixed origin with an empty passage. At each next pair extend every possible
incoming prefix by the transferred words, if any, and by the visible words up
through the pair. If two prefixes at that pair disagree, keep only a record of
the disagreement. Either prefix can take the same continuation, so there will
still be at least two spellings at the next fixed origin. Restart there. Keep
the minimum and maximum counts of insertions in parallel.

The [controls](plan.md) ask whether the **entire paragraph** has just one
reading, whether only the **number** of inserted words agrees in each interval,
or whether just the two **extreme paths** give the same words. All three fall
back to exact gap agreement wherever their condition fails.

There is also a simpler check. Can **one** greatest alignment match **every**
interior visible position? If so, all greatest alignments can, since they have
the same number of pairs between the two fixed origins. They restore exactly the
earlier interval by concatenating the transfers between matched positions. Use
that condition for promotion, falling back to exact gap agreement elsewhere. We
call this the **embedded** comparison. The word “every” in the plan requires
simultaneous matches. For example, with earlier `B A` and visible `A A` either
`A` can find a partner, but they cannot both do so on one path.

## Distinguish certainty from correctness

In the individual-occurrence development presentation, 10,003 of 62,713
paragraphs allowed multiple greatest alignments. Of these, 6,227 still had only
one completed wording. A single insertion count was possible on 59,162
paragraphs. Of those, 225 allowed more than one completed wording.

| Development presentation | Multiple greatest alignments | One possible complete text | One complete text, different gap assignments | That text correct in the preceding column |
| ------------------------ | ---------------------------: | -------------------------: | -------------------------------------------: | ----------------------------------------: |
| Individual occurrences   |                       10,003 |                     58,937 |                                        2,548 |                                       542 |
| Blocks of four           |                       13,859 |                     59,349 |                                        6,642 |                                     3,633 |
| Whole spelling families  |                        8,974 |                     59,494 |                                        1,888 |                                         0 |
| Intact                   |                        9,582 |                     59,993 |                                        2,007 |                                         0 |

These [counts](results/dev/paths.tsv) describe all paths when every available
transfer is required. The procedure knows the words implied by those choices
more often than the words in the reference. Of 58,937 unambiguous texts in the
first row, 38,924 were exact.

## Development outcomes

Every column uses the same pages. In the second, both copying the visible
paragraph and copying the earlier one fail. In the last, the writer receives the
complete later paragraph and **any** insertion is an error.

| Rule                                                 | Exact on occurrences | Exact when both copies fail | Exact on blocks | Exact on families | Intact paragraphs damaged |
| ---------------------------------------------------- | -------------------: | --------------------------: | --------------: | ----------------: | ------------------------: |
| First path                                           |               39,005 |                       6,296 |          44,764 |            39,095 |                     9,188 |
| Agree at each gap                                    |               39,213 |                       6,902 |          42,340 |            39,946 |                     6,484 |
| Agree on entire paragraph                            |               39,144 |                       6,420 |          45,111 |            39,241 |                     8,007 |
| Agree on interval wording                            |               39,142 |                       6,418 |          45,115 |            39,235 |                     8,122 |
| Agree on count only                                  |               39,111 |                       6,389 |          45,054 |            39,208 |                     8,262 |
| Require embedded interval                            |               39,142 |                       6,418 |          45,115 |            39,235 |                     8,122 |
| Compare only two paths                               |               39,141 |                       6,417 |          45,114 |            39,235 |                     8,127 |
| Agree at each gap, then check training pages         |               39,255 |                       6,951 |          42,424 |            39,976 |                     6,320 |
| Agree on interval wording, then check training pages |               39,173 |                       6,461 |          45,188 |            39,243 |                     7,985 |

The [paired comparisons](results/dev/scores.tsv) show why the first column is
close. **Agreement on interval wording gained 546 and lost 617** against
requiring exact agreement at each gap. On the unchanged pages it gained 441 and
lost none. When both copies were wrong it gained 105 and lost 589. With blocks
of four hidden, the result reversed. It gained 3,674 and lost 899 on all pages,
including 1,138 gains and 495 losses where both copies were wrong.

The last two rows permit the original
[cross-page check](../observations/README.md) to withdraw individual transfers.
This comparison uses the particular gap chosen by the first path for each
proposal. Two paths writing identical words might present different `L D R`
intervals to that check.

## Why no gain is possible on whole spelling families

When every occurrence of each hidden spelling is concealed, the positions in the
intact answer whose spellings occur in the prompt are exactly the visible
positions. Every embedding uses all of them in order. This fixes the position of
each visible word, including repeated ones.

Suppose that the interval writer is exactly right and differs from the writer
requiring agreement at each gap. Then some interval has two greatest readings
writing the same words with different assignments to gaps. Substitute the other
reading between the two fixed origins. This gives a second embedding of the same
visible words in the same correct paragraph, contradicting uniqueness.

The observed **zero gains and 711 losses** for families are therefore very
different sorts of evidence. Zero gains are forced by the task and the rules.
The number of losses is an observation. The same reasoning applies to any single
question where no concealed spelling survives elsewhere in the visible
paragraph. It need not apply after the separate training check.

For a counterexample, let the earlier paragraph be `T A A T`, the intact later
one `T A`, and the visible prompt `A`. The family rule hides `T`. Both paths
restore `T A A T`, while requiring agreement at each gap leaves `A`. The first
path inserts `T` before the surviving `A` and `A T` after it. Suppose a single
training page changes from `A A T` to `A`. That page supplies a contraction at
End and none at Start. Withdrawing only the final `A T` would leave the exact
target `T A`. The comparison using gap agreement would still give `A`.

## Can the simpler check do the same thing?

The embedded condition matched the interval writer **word for word on all
250,852 development presentations**, even though the two sometimes disagreed on
which intervals met their condition. Many alignments can differ in the partners
they use yet transfer no words.

The second runnable example above separates the two procedures. The four
greatest paths match either `A X B A` or `B A X B`, choosing either copy of `X`
in its block. They have no common interior pair. All four write
`C B A X X B A C`. The simpler condition leaves `C B A X B A C`, since several
visible words remain unmatched. [The lower bounds](minimal.md) show that this
example needs at least eight earlier and seven visible positions, with the
letters renamed for the proof.

The [checks](reproduce.md) include independent enumeration on small alphabets, a
complete rereading from End for five procedures on
[every development paragraph](results/dev/reversed.tsv) and a comparison to the
previously issued answers.
