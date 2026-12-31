# What do two positions tell us?

The [pair study](README.md) sampled 254,045 openings on 46,812 development
articles. Of 231,433 openings with six positions remaining, 169,303 met the
**new** condition. The paragraph was clear, each Mass was familiar, and the
authored six had never occurred in training. All figures below refer to new
answers unless stated otherwise. See the [full counts](results/dev-author.txt)
and [digests](results/dev-author.sha256).

## Can we recover the order?

For 98,237 of the 169,303 answers, all fifteen pairs had been seen at the
specified signed offsets. However, the very same test let through 1,407,185
other arrangements of those Masses. It left the author as the only order in
**2,619 cases (1.55%)**. In 12,672 cases it excluded the author while accepting
an alternative. Pooling support for individual pairs therefore loses important
information about their joint placement.

Counting the number of observed cells still helps distinguish orders. Entries
are mean credit for the author's order, dividing ties equally. The number of
choices can differ because of repeated Masses. Each row compares the same
choices under every criterion.

| Eligible orders               | Requests | Neutral | Adjacency | Distance | Direction |   Both | Reversed |
| ----------------------------- | -------: | ------: | --------: | -------: | --------: | -----: | -------: |
| All                           |  169,303 |   4.31% |    12.81% |    7.86% |     4.71% | 13.41% |    3.55% |
| All adjacent cells present    |  140,009 |  11.49% |    11.49% |   13.22% |    11.89% | 14.96% |   10.21% |
| Also tie both separate totals |  134,488 |  13.57% |    13.57% |   13.57% |    13.57% | 15.25% |   11.84% |
| Same, one cut per article     |   21,817 |  13.62% |    13.62% |   13.62% |    13.62% | 15.44% |   11.87% |

The last three comparisons require at least two remaining choices including the
author's order. The stronger tie control uses the author's separate totals to
define a set of alternatives. It isolates an association and could not choose
that set in advance for a new opening.

### A success and a failure

These are the first qualifying [examples](examples.py) with six distinct
alphabetic Masses, all adjacent pairs supported, all fifteen distances and all
fifteen directions supported separately, and a 15–14 or 14–15 signed decision.

- In
  [2000 Virginia ballot measures](https://en.wikipedia.org/wiki/2000_Virginia_ballot_measures)
  ([revision](https://en.wikipedia.org/w/index.php?oldid=1228217826)), the
  author has `lottery proceeds from the fund in`. Rearranging the interior
  produces `lottery from the fund proceeds in`. Relative to `lottery`,
  `proceeds` was seen at +1, +2, +3 and +5, and at −4, among other offsets. The
  alternative needs precisely the missing +4.
- In
  [2015 Giro d'Italia, Stage 12 to Stage 21](https://en.wikipedia.org/wiki/2015_Giro_d%27Italia,_Stage_12_to_Stage_21)
  ([revision](https://en.wikipedia.org/w/index.php?oldid=1199063515)), the
  author's `sprinted to take two bonus seconds` loses to the rearrangement
  `sprinted to two take bonus seconds`. Relative to `sprinted`, the training
  text provided every signed offset from one through five for `two` except +3.
  That is exactly the position the author used. Absence of an observation is
  weak evidence for forbidding a position.

The two excerpts and rearrangements are adapted from English Wikipedia
contributors via the [pinned collection](../../../corpus/links/README.md),
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Words are
case-folded. Alternative orders are experimental rearrangements.

## Which opening does a reply fit?

Exchange two real replies whose openings share their last k positions. Every
internal relation and the immediate crossings stay the same as a set. Each
assignment has thirty pairs crossing the two cuts, with fewer that can
distinguish the assignments as k grows. The last two columns show credit with
half credit per tie. The unordered control asks if the same two Masses ever came
within five positions in either direction.

|  k | Pairs of openings | Signed wins |   Ties | Losses | Unordered | Signed |
| -: | ----------------: | ----------: | -----: | -----: | --------: | -----: |
|  1 |            48,175 |      25,373 | 15,874 |  6,928 |    65.91% | 69.14% |
|  2 |            24,962 |      10,066 | 11,410 |  3,486 |    61.03% | 63.18% |
|  3 |             7,180 |       1,885 |  4,507 |    788 |    56.86% | 57.64% |
|  4 |             1,507 |         186 |  1,233 |     88 |    52.36% | 53.25% |

Even reversing the required sign gave 64.96% at k = 1. Much of the distinction
here is simply having seen the two Masses near each other. Matching the
unordered, distance and direction counts exactly left 12,116 pairs at k = 1. The
signed count gave 1,989 wins, 9,205 ties and 922 losses (54.40% credit). At k =
4, with just one potentially informative position pair on each side, that same
control gave 33 wins, 1,114 ties and 19 losses. The reversed count there had 61
wins and 34 losses. These sparse decisions do not support a general rule that
signed offsets must win every comparison.

The one-use-per-article control at k = 1 gave 3,055 wins, 1,830 ties and 817
losses (69.62%). These comparisons concern choices between supplied replies.
They do not measure the ability to invent one, or establish which word sense was
intended.

## Can we use this evidence to choose among completions?

Compare each [literal writer](../../literal/README.md) with the author on one
opening. One-site or three-site support determines how many training occurrences
a visible suffix needs to qualify. A whole choice uses one continuation as a
unit. A column choice keeps the training rows surviving each successive
position. Both therefore correspond to a complete training witness when they
produce six real Masses.

With five or more visible positions aligned, every pair crossing the cut within
a span of five is observed for such a witness. The best an author can do is tie.
This happened 62,374 times in the 78,820 comparisons with a complete author and
a complete one-site whole choice at these widths. The other 16,446 favored the
writer.

Consider a harder test. Require a new author six with familiar individual Masses
and a clear paragraph, and a literal alignment shorter than five. Require **all
fifteen signed pairs within each six**, and the immediate crossing, observed for
both choices. Compare the fifteen crossing pairs on these exact cuts. The count
of openings changes with the writer.

| Literal comparison  | Eligible cuts | Author wins |   Ties | Writer wins | Both have all fifteen |
| ------------------- | ------------: | ----------: | -----: | ----------: | --------------------: |
| One site, whole     |        50,216 |       6,178 | 29,060 |      14,978 |                24,438 |
| One site, column    |        56,420 |       4,220 | 33,515 |      18,685 |                28,592 |
| Three sites, whole  |        53,165 |       7,381 | 31,812 |      13,972 |                27,017 |
| Three sites, column |        62,953 |       4,668 | 38,912 |      19,373 |                33,763 |

In each case the comparison more often favors a literal reply. It can reward a
familiar crossing even when a writer misses the actual continuation. Its success
in assigning two intact author replies to openings therefore gives little
warrant for maximizing that count among arbitrary pieces of training prose. The
[writer check](../replies/README.md) tests the effect of changing a literal
choice using the same opening and fallback.

The full [writer results](results/dev.txt) and
[output digests](results/dev.sha256) include all the prescribed subsets. The
main run took 3 minutes 11 seconds on one CPU and used less than 1.5 GiB. The
[audit](audit.py) checked all 42,311,607 positive signed witnesses and every
queried signed set. Repeating the author calculation with the four writer
streams present reproduced the earlier samples, all their requested cell sets
and all author scores exactly.
