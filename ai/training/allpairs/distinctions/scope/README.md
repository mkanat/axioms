# When a whole paragraph still leaves two Meanings

> The entire route is in Louisville, Jefferson County.

We found this identical tokenized paragraph with `Louisville` linked to
[Kentucky in one article](https://en.wikipedia.org/w/index.php?oldid=1291425932)
and [Georgia in another](https://en.wikipedia.org/w/index.php?oldid=1348333417).
The position of `Louisville` in the paragraph is identical too. Any matrix
computed solely from those visible Masses and the marked position gives the same
result both times. Reopening cells inside that paragraph cannot recover which
city the writer meant.

What if we change the unit? The first article body mentions `Kentucky` four
times and `Georgia` zero times. The second mentions `Georgia` ten times and
`Kentucky` zero times. Reopen the paragraph as a position in the article and we
have a potential distinction. The two cases were selected for illustration after
looking at conflicts. Of the 25 observed instances of this paragraph, 24 pointed
to the Kentucky title. The Georgia example has no other instance pointing to its
destination here.

[Initial design](plan.md) · [Other paragraphs](other.md) ·
[Coordinates and zeros](coordinates.md) ·
[Return to the matrix comparison](../README.md)

## Equal input implies equal output

We compared all **40,832,822** one-token links in the
[English Wikipedia training text](../../../corpus/links/README.md). A group
includes every linked use with the same case-folded text around the same marked
position. At radius $k$ the visible text is the center and up to $k$ Masses on
each side in its paragraph. Whole articles retain paragraph boundaries. Titles,
IDs, labels and markup are hidden.

With outcome counts $n_1,\ldots,n_m$ in a group, any procedure required to give
**one answer** to the identical input must be wrong on at least
$\sum_i n_i-\max_i n_i$ instances. This bound is attained on these observations
by giving the most common answer, even though doing so requires the outcomes.
The bound measures lost information. It takes no position on which competing
destination is more apt.

| Visible component    | Uses with a repeated input | Groups with different destinations | Uses in those groups | Minimum errors |
| -------------------- | -------------------------: | ---------------------------------: | -------------------: | -------------: |
| Center alone         |                 40,327,806 |                            390,286 |           36,887,855 |     10,575,970 |
| One on each side     |                 27,855,574 |                          1,261,676 |           17,883,232 |      4,517,190 |
| Four on each side    |                  5,726,361 |                             87,303 |              907,307 |        164,968 |
| Sixteen on each side |                  1,324,979 |                             12,575 |              100,925 |         27,523 |
| Whole paragraph      |                    563,814 |                              5,823 |               72,075 |         18,405 |
| Whole article body   |                        435 |                                  0 |                    0 |              0 |

Refining the input can split one group with conflicting destinations into many
conflicting groups. The total minimum errors can only decrease or stay the same.
At article scope, 40,832,387 uses are already unique. **Zero conflicts here
gives very little information about a new use.**

Of the 5,823 paragraph conflicts, 5,639 span multiple articles. Restoring
[the original capitalization](case.tsv) still leaves 5,641 conflicting groups in
all, 5,457 across articles. The checks concern the prepared body text. Links
include aliases, differing editorial choices, and sometimes mistakes. For
example, the most repeated conflicting input includes both the titles
`Tidal (service)` and `Tidal (streaming service)`. We cannot equate the number
of conflicts with the number of distinct concepts.

## Which groups can another paragraph describe exactly?

Within each conflicting paragraph group keep groups with at most one such
instance per article. This leaves 5,238 groups containing 52,298 uses. For a
particular recorded destination let $Y$ be its article set. We ask which of
these sets we could express from **the other paragraphs**. Require at least
three articles in $Y$ and three outside it, giving 586 sets in 289 paragraph
groups. The stricter requirement of ten on each side leaves 92 sets in 47
groups.

For a question $q$, such as “does `kentucky` occur before this paragraph?”, let
$I_q$ be the articles answering yes. Then

$$
C(Y) = \bigcap_{q:\ Y\subseteq I_q} I_q .
$$

If there are no such questions the intersection is the whole group. **An
intersection of any number of these conditions describes $Y$ exactly if and only
if $C(Y)=Y$.** Every condition in a successful description must contain $Y$.
Taking all of them gives the smallest possible set still containing it. We can
check this without enumerating paths through a matrix of matrices.

The controls reassign destinations eight times within each group, keeping their
counts exactly. Columns headed “rearranged” give the mean. Each row defines the
questions available for use. A signed paragraph offset asks about a Mass
anywhere in that paragraph. For a signed token offset we count each paragraph
boundary as one extra position.

| Questions about other text                                                          | One condition, of 586 | Any intersection, of 586 | Rearranged, any intersection | Any intersection, of 92 | Rearranged, of 92 |
| ----------------------------------------------------------------------------------- | --------------------: | -----------------------: | ---------------------------: | ----------------------: | ----------------: |
| Mass in either adjacent paragraph                                                   |                    63 |                       79 |                         21.8 |                       7 |                 0 |
| Mass anywhere else                                                                  |                   138 |                      219 |                         79.8 |                      14 |                 0 |
| Mass before or after, separately                                                    |                   144 |                      215 |                         77.5 |                      17 |                 0 |
| Mass at signed paragraph offset                                                     |                   117 |                      183 |                        104.8 |                       8 |                 0 |
| Mass at signed token offset                                                         |                    56 |                       65 |                         20.9 |                       4 |                 0 |
| Anywhere, direction and both offsets available                                      |                   173 |                      265 |                        155.8 |                      17 |                 0 |
| Anywhere, including absence, three or more articles on both sides of each condition |                   178 |                      359 |                        233.5 |                      39 |               5.9 |
| Anywhere, including all absences                                                    |                   178 |                      572 |                        529.9 |                      79 |              59.8 |

At a fixed vocabulary of questions, the intersection test can separate
additional groups, and can certify when further intersections cannot help. A
more precise offset alone can also lose a useful comparison. A Mass can recur in
all examples without recurring at any single common signed distance.

**Why are zeroes so powerful?** For a completed body we know when a particular
Mass is absent outside the anchor paragraph. An article-specific word hence
provides an absence condition excluding just that article. If every article has
a private word, intersecting absences can describe every subset, including an
arbitrary rearrangement of the labels. This is a fact about the supplied bodies.
It licenses no inference that the word could never occur elsewhere.

## Reading a use from the others

An exact description above uses the target set to ask which conditions are
shared. We also tried the reverse. For each article, inspect **every** condition
it supplies. If two or more other articles share the condition and all of them
have the same destination, record it. Take the set of all these answers. Only
the examiner sees the current article's answer. The other annotations measure
what the branches agree on. A tool learning from plain text would still need to
discover what those groups represent.

| Conditions                           | Only the recorded answer | Only rivals | Recorded answer and rivals |  Empty | Only recorded, rearranged mean |
| ------------------------------------ | -----------------------: | ----------: | -------------------------: | -----: | -----------------------------: |
| Adjacent paragraphs                  |                   25,441 |       1,908 |                        673 | 24,276 |                         21,183 |
| Anywhere else                        |                   33,099 |       2,332 |                      2,237 | 14,630 |                         32,452 |
| Anywhere, direction and both offsets |                   29,852 |       2,166 |                      6,320 | 13,960 |                         30,247 |
| Anywhere, including all absences     |                   33,073 |       2,397 |                      2,574 | 14,254 |                         32,840 |

These are different ways of using the same 52,298 cases. The whole article gives
more correct single answers than adjacent paragraphs. Its advantage over
rearranged labels is much smaller. Offering all coordinates increases the number
of groups admitting exact descriptions from 219 to 265, yet introduces many more
rival answers on individual uses. A choice of which question to ask remains
important.

The selection and the controls use the same finite reference collection. This
diagnostic deliberately concentrates on known conflicts. It estimates neither
their prevalence in everyday language nor accuracy on new documents.

[Full census](scope.tsv) · [Case check](case.tsv) ·
[Other paragraph comparisons](other.tsv) · [Every coordinate](coordinates.tsv) ·
[Reproduce and check](../reproduce.md)

The example above is from English Wikipedia contributors, with punctuation
spacing restored from tokenized text. The linked revisions and the
[CC BY-SA 4.0 license](https://creativecommons.org/licenses/by-sa/4.0/) apply.
