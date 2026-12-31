# How many positions have to be seen together?

[Try all five eight-letter examples](letters.html) ·
[The three views](README.md) · [Follow-up design](order.md) ·
[All results](orders.tsv) · [Checks](reproduce.md)

Take the same eight exterior positions throughout. Instead of opening them left
to right, look at **all** subsets of a given size. A matrix opened on some of
those positions can now ask whether any of the other positions occur on the same
occasion.

For a given center and query let $E_i$ be the set of reference occurrences
agreeing on clue $i$. Let $Y(E)$ collect the outcomes seen among the occurrences
in $E$. At joint order $t$ we keep

$$
U_t = \bigcap_{|S|=t} Y\left(\bigcap_{i\in S} E_i\right).
$$

The empty intersection of occurrence sets means all instances of the center.
$U_0$ gives all their outcomes. $U_1$ is Pooled and $U_8$ is Joint.
$U_{t+1}\subseteq U_t$ because every $t$-subset extends to a $(t+1)$-subset.
Here **order counts exterior clues only**. The center and outcome are already
fixed, unlike the [total order for recovering rows](../recover/README.md).

## Requiring agreement on every subset

Full reference, one position per eligible test article, center with at least two
reference outcomes. Each entry gives **sole correct / sole wrong**. An empty
result or a set with more than one member supplies no single answer.
[All four categories](orders.tsv) are recorded for every order.

| Joint order | Letter boundary, 71,387 | Distance, 63,034 | Destination, 53,335 |
| ----------: | ----------------------: | ---------------: | ------------------: |
|           1 |                   0 / 0 |     20,420 / 834 |        14,738 / 710 |
|           2 |                 477 / 3 |     11,582 / 113 |         9,434 / 212 |
|           3 |             23,089 / 65 |      10,212 / 72 |         8,936 / 193 |
|           4 |            54,006 / 109 |      10,036 / 72 |         8,899 / 189 |
|           5 |             61,231 / 57 |      10,026 / 72 |         8,897 / 189 |
|           6 |             61,732 / 33 |      10,026 / 72 |         8,897 / 189 |
|           7 |             61,685 / 29 |      10,026 / 72 |         8,897 / 189 |
|           8 |             61,681 / 29 |      10,026 / 72 |         8,897 / 189 |

There are 70 subsets at order four. Keeping only the left four together and the
right four together inspects just two of them. That gave 19,112 sole correct
letter answers, against 54,006 here. Crossing the center can matter even at a
fixed order.

After order five no possible answer set changed on the distance or destination
panels. For distance, the step from four to five removed possibilities on twelve
tests, including the actual distance on eleven. For letters, **all eight** were
sometimes needed. Different uses of the same matrix can require different
depths. These observations do not establish a universal stopping point or a rule
for choosing a depth on new text.

## The smallest set of clues that singles out the observed answer

Now take only cases where the full eight positions left exactly the held-out
outcome. How small a subset could have done it alone? We tested all 256 subsets
on each case, including the empty set. The following counts use the same
ambiguous centers as above.

| Minimum in one subset | Letter boundary | Distance | Destination |
| --------------------: | --------------: | -------: | ----------: |
|                     1 |               0 |    7,220 |       6,993 |
|                     2 |             371 |    2,618 |       1,730 |
|                     3 |          20,537 |      177 |         165 |
|                     4 |          30,434 |       10 |           9 |
|                     5 |           8,948 |        1 |           0 |
|                     6 |           1,305 |        0 |           0 |
|                     7 |              81 |        0 |           0 |
|                     8 |               5 |        0 |           0 |
|                 Total |          61,681 |   10,026 |       8,897 |

There is a second minimum here. Each rival $y$ has its own smallest subset size
$b_y$ for which no occurrence with outcome $y$ agrees. Once order reaches
$\max_y b_y$, the alternatives have all been eliminated, potentially by
**different** subsets. A single distinguishing subset must be at least this
large. With only one rival they are equal.

For instance, suppose the surviving destinations at two columns are `{a,b}` and
`{a,c}` and both clues together admit `a`. The order-one answers intersect to
just `a`, although neither column by itself distinguishes it. Among the 8,897
destination cases above, **634** had this kind of difference. 572 first resolved
using the collection of single columns, 61 at order two and one at order three.
In one [sports example](https://en.wikipedia.org/w/index.php?oldid=1240235583)
there were 81 destinations for `Eredivisie`. The eight columns inspected
separately left three. All pairs of columns reduced this to one. The smallest
single subset that did so required four positions, with three such subsets. The
destination key refers to the 2022–23 season.

These are tests of distinguishability after observing the answer. The smallest
successful subsets are not given to a writer in advance.

## A verified need for the eighth position

Each of the following ten-letter windows contains the two letters marking the
gap, with four clues on each side. The bar marks the question. The last column
gives the number of exact matches in all 48,642,388 reference paragraphs. In
each case every exact match has the recorded outcome.

| Test window    | Tokenization in the test source                                                | At the bar | Matches |
| -------------- | ------------------------------------------------------------------------------ | ---------- | ------: |
| `acher\|sanda` | [teachers, and after](https://en.wikipedia.org/w/index.php?oldid=1326639474)   | Within     |   1,668 |
| `atari\|state` | [Owatari stated](https://en.wikipedia.org/w/index.php?oldid=1337599442)        | Boundary   |      64 |
| `edfor\|there` | [remained for the rest](https://en.wikipedia.org/w/index.php?oldid=1338940468) | Boundary   |  27,321 |
| `stors\|toppe` | [Nestor stopped](https://en.wikipedia.org/w/index.php?oldid=1345065678)        | Within     |       6 |
| `ctors\|andma` | [vectors and matrices](https://en.wikipedia.org/w/index.php?oldid=1335491385)  | Boundary   |     818 |

For `atari|state` the counts **inside** a token after dropping one clue, from
left to right, are 5, 6, 51, 1, 9, 27, 72 and 4. Every seven-position subset
therefore permits the rival. Every smaller subset is contained in at least one
such subset and also permits it. The proof needs only eight witnesses plus the
exhaustive check at eight. This establishes the minimum for a direct conjunction
at this center under the given comparison.

We [scanned the tokenized source](eight.cpp) independently of the position
index, checked [actual witnesses](eight.tsv) for all 40 omissions and retained
the [exact agreement counts](masks.tsv). All five cases survive taking only one
test per distinct visible input and excluding positions near paragraph edges.
The source excerpts above are from English Wikipedia contributors,
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), with links to
the supplied revisions. Windows are case-folded, stripped and marked.
