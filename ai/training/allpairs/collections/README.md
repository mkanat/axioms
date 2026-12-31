# Which stretches should become origins?

When two possible fills **start and end with the same words**, counting adjacent
word pairs across their edges necessarily ties. Counting longer stretches
recovered the original placement with **64.59%** credit. Requiring those
stretches to have a nested derivation with varying neighbors gave **63.42%**.
The extra positions helped. This rule for selecting Collections lost useful
evidence.

## Discovering collections

Extend
[alignment by Mass and Collections](../../../symbols.md#alignment-of-collections)
to every pair of touching spans. Start with every token of the prepared Brown
training sentences, including punctuation, casefolded. Join two spans whenever
their concatenation has at least two occurrences, allowing overlap. Use each
result as a new origin. Identify an origin type by the ordered tuple of its
Masses. Keep every successful cut, so the same tuple reached by several trees
counts once. Keep its occurrences separate, including repeats in the same row.

This closure is exactly all recurrent contiguous spans plus the words. Every
part of a repeated span repeats at the corresponding offsets. Thus every cut
works by induction on width. The implementation extends prefixes of sorted
sentence suffixes until no extension repeats. Every cut is implicit for the
unrestricted rule. Singletons are still searchable for comparison.

To test a more selective rule, ask whether the origin has at least two different
immediate left neighbors and at least two different immediate right neighbors.
Sentence edges count. These are separate tests, with no requirement to see all
combinations. **Root** asks this of each compound origin. **Tree** also demands
at least one cut into two passing children, recursively. Words pass
automatically. For example, given just `x a b c x` and `y a b c y`, `a b c`
passes at its root. Neither cut works because `a b` always precedes `c` and
`b c` always follows `a`.

| Width               | Recurrent compounds |    Root |    Tree |
| ------------------- | ------------------: | ------: | ------: |
| 2                   |              89,125 |  69,005 |  69,005 |
| 3                   |              64,061 |  44,823 |  43,909 |
| 4                   |              21,878 |  12,535 |  11,792 |
| 5                   |               6,584 |   2,751 |   2,348 |
| All compound widths |             189,683 | 130,175 | 127,595 |
| Longest             |                  32 |      28 |      11 |

There were also 44,017 word types. The 377,290 possible compound cuts in the
recurrent inventory require no enumeration of complete trees. A row of length n
has at most n(n+1)/2 nonempty intervals and each child is strictly shorter. This
bound depends on contiguous, nonempty children and merging identical yields. It
does not apply to arbitrary relationships on relationships.

An occurrence keeps row, start and exclusive end. A cut k translates to start +
k. Given a left span [a,b) and a right span [c,d) in the same row, their gap is
c − b, even when their widths differ. A token i inside the first has offsets i −
a and i − b from its boundaries. Thus token positions, adjacency and containment
survive across scales. A midpoint alone conflates different widths. Repeatedly
averaging child centers also changes with the tree when widths differ. The
retained rows allow joint queries even though the placement score below pools
counts from separate joins.

## Placing two supplied fills

Follow the [frozen protocol](plan.md). Give the rule two sentences with one gap
each and two supplied fills of different widths from 1 through 5. Compare the
original assignment to the swap. Each proposed join has an inside and an
outside. For example, at a left edge, take every nonempty suffix of the visible
left context and every nonempty prefix of the fill. Search for each
concatenation in a single training row, stopping along an extension when its
count reaches zero. Mirror at right edges. Each matching cut contributes (total
width, count), even if the concatenation occurs just once. Restrictions apply to
the two pieces. Sort all four joins' contributions together, longest then most
frequent first, and prefer the lexicographically larger list. No match
contributes nothing. Ties earn half credit.

Random trials use up to one occurrence per test sentence per width before
pairing. Matched trials pair occurrences with identical first and last fill
tokens, drawing on every eligible occurrence. Both require alphabetic fills and
immediate neighbors. These are different samples. Trials reuse sentences and
overlapping stretches. The unseen columns restrict each sample to trials where
**neither** actual fill occurred with **either** of its own touching neighbors
on that side in training.

| Allowed pieces                  | Random | Random unseen | Matched | Matched unseen |
| ------------------------------- | -----: | ------------: | ------: | -------------: |
| Trials                          | 46,286 |        23,939 |  49,184 |         34,292 |
| Words, reverse training order   | 36.22% |        36.91% |  50.00% |         50.00% |
| Words                           | 82.33% |        80.12% |  50.00% |         50.00% |
| All spans                       | 86.59% |        83.83% |  64.59% |         59.22% |
| Recurrent compounds and words   | 86.19% |        83.45% |  64.09% |         58.91% |
| Root                            | 85.77% |        83.03% |  63.44% |         58.40% |
| Tree                            | 85.77% |        83.03% |  63.42% |         58.39% |
| Random subset of recurrent rule | 86.00% |        83.30% |  63.49% |         58.46% |

The random subset draws as many contributions as Tree kept, uniformly from both
assignments pooled per trial. This matches the total opportunity count only. It
can break ties by chance and does not preserve widths or symmetry.

| Change to Tree from | Sample  | Full gains | Half gains | Half losses | Full losses |
| ------------------- | ------- | ---------: | ---------: | ----------: | ----------: |
| Words               | Random  |      3,409 |        138 |          61 |       1,853 |
| All spans           | Random  |        171 |          3 |           4 |         551 |
| Root                | Random  |          1 |          0 |           0 |           0 |
| Words               | Matched |          0 |     23,984 |      10,787 |           0 |
| All spans           | Matched |        247 |        242 |         712 |         587 |
| Root                | Matched |          4 |          3 |          11 |          10 |

Tree found a compound piece on at least one proposed join in 36,109 random and
44,045 matched trials. A join between two compound pieces occurred in 6,239 and
11,161 respectively. Requiring successful children removed evidence relative to
Root on just 11 random and 87 matched trials. Even among the 87, Root scored 61
wins and 10 ties against Tree's 44 wins and 24 ties.

The exercise supplies tokenization, sentence boundaries, gaps and alternatives.
Contiguity, recurrence, neighbor variation and ranking are experimental choices.
No single segmentation emerges. Neither a joint witness across all four joins
nor an explanation of Meaning is required. Recovering a writer's choices here
does not show how to propose the missing words or whether the swap is valid.

## Reproduce

Use [prepared Brown](../../corpus/README.md) from the repository root.
Development served as a check before test. Other studies have used both splits.
The test run took about 14 seconds and 410 MiB peak RSS on this host with Python
3.14. The simple suffix copies use space proportional to the sum of squared row
lengths.

```sh
python3 -m unittest ai.training.allpairs.collections.test_run
python3 -m ai.training.allpairs.collections.run dev
python3 -m ai.training.allpairs.collections.run test
```

The JSON levels give types, occurrences, Root and Tree counts by width from one
through the empty extension. Rule suffixes `+`, `=`, `-` count originals, ties
and swaps. Differences toward Tree are in half points. Missing counts are zero.
