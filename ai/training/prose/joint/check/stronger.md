# Against the selected writers on development

The [two confirmations](development.md) still improved on the strongest literal
choice. With that fallback they finished **one correct word apart** over
34,488,176 openings. The combined writer made about 87,000 more correct choices
than either. Using only the openings where the primary rule changed One reverses
that ranking. This makes the denominator important.

The [secondary comparison](secondary.md) retains the original changes to One.
Cells keeps a change if the set of observed positions favors the same Mass.
Nearest keeps it if the longest uninterrupted matches give that Mass. Each
otherwise uses the selected stronger literal vote. The
[selected controls](../selection.md) are the earlier-origin decision, the
one-free-position decision and the combination giving the latter first choice.
These were selected on development. This comparison was added later, after
seeing the results with One. It cannot establish a new preference between
writers on unseen articles.

## All first positions

Each entry counts exact matches to the author's next Mass including End. "Keep
all" retains all primary changes to One, using the stronger fallback elsewhere.
The [clear screen](distinct.md) excludes paragraphs repeating training
paragraphs or sharing a 32-position run. Alphabetic refers to the author's next
Mass only.

| Scope            |   Openings |    Literal |    Earlier |    One gap |   Combined |   Keep all |      Cells |    Nearest |
| ---------------- | ---------: | ---------: | ---------: | ---------: | ---------: | ---------: | ---------: | ---------: |
| All              | 34,488,176 | 11,477,984 | 11,487,327 | 11,574,282 | 11,575,208 | 11,483,175 | 11,488,343 | 11,488,342 |
| Clear            | 32,016,615 |  9,615,946 |  9,623,830 |  9,692,987 |  9,693,725 |  9,619,049 |  9,624,214 |  9,624,365 |
| Alphabetic       | 27,460,291 |  8,434,628 |  8,443,217 |  8,512,120 |  8,513,252 |  8,441,389 |  8,444,222 |  8,444,199 |
| Clear alphabetic | 25,546,187 |  6,992,540 |  6,999,864 |  7,053,797 |  7,054,778 |  6,997,469 |  7,000,321 |  7,000,431 |

The two confirmations differed at 39,575 openings. Cells won 5,361, nearest
5,360. The author chose neither on the rest. Of the 62,185 changes retained by
cells, 2,335 already agreed with the stronger literal answer. For nearest these
counts were 64,123 and 2,580. Gains and improving articles below favor the
confirmation at left.

| Check   | Control  | Different |   Gains |  Losses | Articles up | Articles down |     Net |
| ------- | -------- | --------: | ------: | ------: | ----------: | ------------: | ------: |
| Cells   | Literal  |    59,850 |  17,645 |   7,286 |       8,101 |         3,865 | +10,359 |
| Nearest | Literal  |    61,543 |  17,962 |   7,604 |       8,383 |         3,889 | +10,358 |
| Cells   | Earlier  |    68,661 |  13,138 |  12,122 |       6,361 |         6,376 |  +1,016 |
| Nearest | Earlier  |    69,680 |  13,119 |  12,104 |       6,420 |         6,261 |  +1,015 |
| Cells   | Combined |   971,457 | 138,742 | 225,607 |      16,277 |        31,178 | −86,865 |
| Nearest | Combined |   974,629 | 139,226 | 226,092 |      16,340 |        31,140 | −86,866 |

Both confirmations gained about **0.030 percentage points** against the selected
literal on all positions. In clear paragraphs the cells gain was 8,268 with
7,474 articles ahead and 3,861 behind. Nearest gained 8,419 with 7,764 ahead and
3,894 behind. Against the combined writer, cells lost 69,511 net in the clear
group and nearest lost 69,360.

## Same original changes only

The [paired counts](results/dev_secondary.txt) give every comparison including
the first eligible change in each group per article. The first qualifying change
can be followed by several more in the same article.

| Scope                   | Openings | Literal | Earlier | One gap | Combined | Keep all |  Cells | Nearest |
| ----------------------- | -------: | ------: | ------: | ------: | -------: | -------: | -----: | ------: |
| Primary changes         |  126,065 |  18,134 |  24,071 |  27,483 |   28,072 |   23,325 | 28,493 |  28,492 |
| First change            |   32,521 |   4,846 |   6,859 |   7,703 |    7,917 |    6,576 |  7,763 |   7,808 |
| Clear changes           |  121,035 |  17,606 |  22,502 |  25,176 |   25,627 |   20,709 | 25,874 |  26,025 |
| First clear change      |   31,987 |   4,809 |   6,654 |   7,390 |    7,580 |    6,211 |  7,424 |   7,486 |
| Outside sample articles |   87,538 |  12,856 |  17,088 |  19,487 |   19,847 |   16,292 | 20,049 |  20,133 |
| First on those articles |   28,641 |   4,293 |   6,035 |   6,785 |    6,957 |    5,724 |  6,807 |   6,849 |

On these 126,065 changes cells gained 7,327 against combined and lost 6,906, a
net **421** with 4,386 articles ahead and 4,391 behind. Nearest gained 7,811 and
lost 7,391, a net **420** with 4,582 articles ahead and 4,520 behind. Taking
just the first change per article reversed both comparisons. Outside the 126,065
changes, combined gained 87,286 over the stronger literal. Neither confirmation
had an opportunity to change that fallback there.

Among just the 51,722 clear changes with [both absences](distinct.md), the
stronger literal got 8,111 right, one gap 9,953 and combined 9,643. Cells got
9,646, only three ahead of combined. Nearest got 9,733. Relative to the stronger
literal, cells improved 3,147 articles and hurt 2,228. Nearest improved 3,131
and hurt 2,037. Requiring the same
[alphabetic subset](development.md#when-a-literal-ending-gives-no-witness) on
articles outside the sample left 2,855 changes. There one gap got 592, combined
and cells both 581 and nearest 580. Small differences between such totals cannot
establish a preferred rule.

## Earlier sample with a smaller Collection

The separately [fixed sample](stability.md#stronger-literal-choice) compared the
smaller vote using just X and the final W positions. Of 4,096 changes, its
confirmation with the stronger fallback gave 868 correct, ahead of 613 for the
literal and 738 for the primary. The selected earlier-origin choice gave 789,
one gap 902 and combined 918. The [sample counts](results/dev_strong.txt) show
215 wins and 265 losses for this check against combined. Firsts on 3,880
articles gave 827 for the smaller vote and 867 for combined.

## Checks

The earlier and supplementary counts agreed on the sample controls and on the
original changes, including the use of One. The full totals for each selected
control agreed with the earlier competition table. The two additional reads used
the saved development answers only. The host's full ten-second memory and I/O
pressure readings were 3.04% and 8.46% before the sample and 3.36% and 8.22%
before the [full comparison](secondary.cpp).
