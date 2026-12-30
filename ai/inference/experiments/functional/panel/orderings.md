# What the Space axioms rule out

Consider a finite universe with individual Entity questions, no additional
Collection constraints and no fixed dimension. Distinguish three things we could
be trying to represent.

- One answer for every individual question.
- An Ordering of all differences between distinct Entities, allowing ties.
- A list giving one particular integer to each pair.

## Choosing answers and choosing ranks

With four Entities there are twelve individual questions, counting reversed
alternatives once. Choosing one of three answers independently for each question
gives $3^{12}=531{,}441$ possibilities. Only 3,147 are consistent. For example,
the decisions $AB<AC$, $AC<BC$ and $BC<AB$ cannot all hold. This rules out many
possible strings of answers.

Now choose one positive integer per unordered pair. Any choice gives consistent
individual answers. The comparison of two integers already obeys all the rules
of a single Ordering. Equal integers give ties. Even if the numbers violate
triangle inequalities, we can draw the Ordering.

For example, let $M$ exceed every sum of ranks in a row. Form the symmetric
matrix with $M$ on the diagonal and $-r_{ij}$ elsewhere. Its quadratic form is
positive for every nonzero vector, since $2|x_i x_j| \leq x_i^2+x_j^2$ bounds
each cross term. Therefore we can take vectors whose dot products are this
matrix. The squared distance from vector $i$ to vector $j$ is $2M+2r_{ij}$ for
$i\ne j$, which sorts exactly as required. Thus a rank function with one value
per unordered pair has already taken advantage of this restriction. There are no
further forbidden lists of that form until we supply additional information.

## When individual answers force the entire Ordering

Start with a completed list. For each occupied rank, draw one link between the
Entities of each pair at that rank. Ignore Entities with no link at that rank.

The individual answers determine exactly one Ordering if and only if both
conditions hold.

1. At each rank all its links are connected to one another by chains of links at
   that rank sharing endpoints.
2. Between each two consecutive occupied ranks at least one link of the first
   shares an endpoint with a link of the second.

The first condition forces all the ties at a rank. The second forces each
successive strict comparison. Together these determine the entire Ordering. If
the first fails, separate two components at that rank, leaving every other rank
above or below both as before. If the second fails, tie the two ranks together.
Either change preserves all individual answers. The drawing construction above
applies to the changed Ordering too.

For example, the chain

$$
AB < AC < BC < BD < AD < CD
$$

can be specified by five individual questions. Each comparison has a common
Entity. Transitivity then fixes even the comparison of $AB$ with $CD$. The
ambiguity illustrated in
[Orderings vs Similarity](../../../../inference.md#orderings-vs-similarity)
occurs for some sets of answers. Other sets force a single Ordering without any
Collection questions.

The [four-Entity enumeration](../freedom/small.py) groups all 4,683 Orderings by
the answers they imply.

| Orderings consistent with the answers | Number of complete answer patterns |
| ------------------------------------: | ---------------------------------: |
|                                     1 |                              2,559 |
|                                     3 |                                546 |
|                                     9 |                                 36 |
|                                    27 |                                  6 |

With four Entities each pair has only one disjoint pair. A tie group involving
two or more distinct pairs is therefore comparable to every other group. Each
remaining incomparable pair of groups consists of two singletons and can be
ordered either way or tied. These choices are independent because every other
group is on the same side of both. That gives the powers of three in the table.
Larger universes permit more complicated dependencies.

## How many completions of the same word data are possible?

Keep the [original decisions](../../algorithms/compiler/functions/) and even fix
the integers of all 30,206 pairs that appear in them, using the earliest levels
as in the graph experiment. There are still

$$
U=18{,}718{,}021-30{,}206=18{,}687{,}815
$$

other pairs. Each can receive any of 16 ranks independently. We have
$16^U=2^{74{,}751{,}260}$ compatible lists just in this restricted family. These
are choices of integers. We also want to count how many genuinely different sets
of individual answers that gives us.

Choose each of the free ranks independently and uniformly. With probability
greater than $1-2^{-539}$, **all 16 ranks connect all 6,119 Entities**. This is
a sufficient condition for both tests above. Then the individual answers alone
determine the entire Ordering. Since all 16 levels occur, that Ordering also
recovers the exact integers on a scale from 1 to 16. Consequently more than
$(1-2^{-539})16^U$ of these lists give distinct individual answer patterns.

To check the probability bound, fix a rank. If its links fail to connect all the
Entities, there is some subset of $k$ Entities, $1\le k\le n/2$, with no link at
that rank to its complement. Each Entity occurs in at most 151 of the fixed
pairs. At least $k(n-k-151)$ cross pairs therefore still receive independent
ranks. The chance they all miss the specified rank is at most
$(15/16)^{k(n-k-151)}$. Adding the bounds over all subsets and all ranks gives
at most

$$
16\sum_{k=1}^{\lfloor n/2\rfloor}
\binom nk (15/16)^{k(n-k-151)}.
$$

For $n=6{,}119$, [the generator](make.py) checks the first two terms and bounds
the rest by a geometric series. It uses $\binom nk\le n^k$ and $n-k\ge 3060$.

This gives a worst-case limit on compression even for a reader who has the
original word file. There are fewer than $2^{74{,}751{,}259}$ binary strings of
length at most 74,751,258. Some complete individual answer sets therefore
require at least 74,751,259 bits for any fixed lossless reader. Four bits per
free pair cost just one bit more than this lower bound. Real decisions might
follow short rules. The axioms and the original decisions alone do not guarantee
that they will.

The [experiment with random ranks](../freedom/results.csv) is a single
pseudorandom example. The count above is over all assignments, independently of
the generator used to produce that example.
