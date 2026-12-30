# Functional Compression of Similarity Ranks

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

## Abstract

When every individual Similarity question has a forced answer, we can answer any
one of them by looking up two integers and comparing them. We can store one
integer for each unordered pair of Entities. At one million Entities, that gives
us almost 500 billion integers.

We call replacing the list with a shorter rule that reproduces every entry
_functional compression_. This paper describes how to derive such a function
from the list, how to correct a function that gets some entries wrong, and how
to choose between functions that reproduce the list exactly.

## Part I. Representing Similarity answers

### Assigning ranks to pairs

Suppose we have four Entities, A, B, C and D. We know all their individual
Similarity answers. Here they are, with the most similar alternatives on the
left.

| Subject | First choice    | Second choice | Third choice |
| ------- | --------------- | ------------- | ------------ |
| A       | B               | C             | D            |
| B       | A and C equally | D             |              |
| C       | B and D equally | A             |              |
| D       | C               | B             | A            |

Write $AB$ for the unordered pair containing A and B. We'll give each pair a
positive integer called its _rank_. Lower ranks indicate greater Similarity. If
B favors A over D, we need the rank of $AB$ to be less than the rank of $BD$. If
B finds A and C equally similar, $AB$ and $BC$ must have the same rank.

Here's a way to assign the ranks.

1. Put pairs that have to tie into the same group. B's tie puts $AB$ with $BC$.
   C's tie puts $BC$ with $CD$. All three pairs now belong to one group.
2. For each preference, draw an arrow from the group that must have the lower
   rank to the group that must have the higher rank.
3. Give rank 1 to all the groups with no arrows coming into them. Remove those
   groups and their arrows. Give rank 2 to all the groups that now have no
   arrows coming into them. Continue until every group has a rank.

Consistent answers always let us finish. A cycle of arrows would require a rank
to be less than itself.

| Rank | Pairs            | Reason                              |
| ---: | ---------------- | ----------------------------------- |
|    1 | $AB$, $BC$, $CD$ | The tied group has no predecessors. |
|    2 | $AC$, $BD$       | Both follow the tied group.         |
|    3 | $AD$             | It follows both $AC$ and $BD$.      |

Assigning the same rank to $AC$ and $BD$ was a choice. No individual question
compares these two pairs, and neither ordering follows by transitivity in this
example. We could give $AC$, $BD$ and $AD$ ranks 2, 3 and 4, respectively,
without changing a single individual answer.

This is the distinction between Similarity and an Ordering discussed in
[Inference from Similarity](inference.md#orderings-vs-similarity). We can use
the ranks to compare pairs with a common Entity. We can't assume they give us
the Ordering of all differences or use them as measured distances to calculate
answers about Collections.

### Storing the list

Number the Entities from 0 through 3, in alphabetical order. List the pairs by
their smaller number first, then by their larger number.

| Position |    0 |    1 |    2 |    3 |    4 |    5 |
| -------- | ---: | ---: | ---: | ---: | ---: | ---: |
| Pair     | $AB$ | $AC$ | $AD$ | $BC$ | $BD$ | $CD$ |
| Rank     |    1 |    2 |    3 |    1 |    2 |    1 |

Once we agree on that order, the only data we need for the pairs are

$$
1,\ 2,\ 3,\ 1,\ 2,\ 1.
$$

For example, is C more similar to A or D? Position 1 gives us 2 for $AC$.
Position 5 gives us 1 for $CD$. C favors D.

With $n$ Entities, the list has $m=n(n-1)/2$ entries. For two Entity numbers
$a<b$, the position is

$$
i(a,b)=\frac{a(2n-a-1)}2+(b-a-1).
$$

Row $a$ consists of the pairs starting with $a$. The first term counts the
entries in all the rows before row $a$. The second counts how far we go into
that row. If the arguments come in the opposite order, exchange them first.

### The size of the list

If the ranks run from 1 through $q$, we can store each rank minus one. For
instance, ranks 1 through 16 take four bits each. A bit is a binary digit, and
eight bits make a byte. A byte can therefore store two of these ranks. To read
one we need only its position.

If every pair has a different rank, we may need $m$ different integers. For a
million Entities, $m=499{,}999{,}500{,}000$. Each entry then takes 39 bits, and
the list takes about 2.44 trillion bytes. If the same number of Entities uses
only 16 ranks, the list takes about 250 billion bytes.

These are costs of storing each entry in a fixed number of bits. We can do
better when one part of the list tells us something about another.

## Part II. Deriving a function from the list

### Exact reproduction

Call the list $L$. We want a function $f$ such that

$$
f(i)=L[i] \quad\text{for every position }0\le i<m.
$$

For a list of pairs, it is often easier to derive a function $g$ such that
$g(a,b)=L[i(a,b)]$. We can convert either function into the other. Given a
position, find the last row whose first position is at most that position. The
offset in the row tells us the second Entity.

**We hold the list fixed.** Changing $BD$ from 2 to 3 and $AD$ from 3 to 4 in
our example preserves every individual answer, but it fails this test. When a
list has already been generated, we want to know how much we can recover from
the integers alone.

### Finding a formula for pairs

Return to the list $1,2,3,1,2,1$. Take just the pairs with rank 1 and draw one
link for each.

$$
A \longleftrightarrow B \longleftrightarrow C \longleftrightarrow D
$$

There are two links from A to C and three from A to D. Those are exactly the
ranks of $AC$ and $AD$. Counting links gives the correct rank for every other
pair too.

We can derive a formula from this observation.

1. Start at either end of the chain.
2. Give each Entity its position along the chain, starting at zero.
3. For each pair, subtract the smaller position from the larger one.
4. Compare every result with the list.

In this case the positions are already the Entity numbers. Our function is

$$
g(a,b)=|a-b|.
$$

If the Entity numbers were assigned in a different order, we'd keep a position
$p_a$ for each Entity and use $|p_a-p_b|$. That takes $n$ positions to describe
$n(n-1)/2$ ranks. The calculation works even when the individual answers leave
open whether the Entities lie on a straight line.

### Storing corrections

Suppose instead the list is $1,2,2,1,2,1$. The same links give us the same
chain. This time the formula gets $AD$ wrong. It gives 3 and we need 2.

Keep the formula and one instruction to return 2 for position 2. We now have an
exact function again.

In general, compute a prediction for each position. At every position where it
fails, store the position and the required value. On a query, check for a
correction first. If there is none, return the prediction.

Sometimes the corrections themselves have a short description. Suppose every
hundredth prediction is one too small. We can test the position and add one
where necessary. In an
[experiment with 523,776 entries](inference/experiments/functional/symbolic/),
storing 5,238 corrections separately took the description to 20,965 bytes.
Describing when to add one brought the total down to 18 bytes.

### Searching through expressions

We can search for a formula even when we don't recognize a pattern.

1. Start with the position, the two Entity numbers if available, and a small set
   of constants.
2. Choose operations to try. For example, we could allow addition, subtraction,
   multiplication and taking the remainder after division by a positive integer.
3. Apply an operation to expressions we already have. Try shorter expressions
   first.
4. Evaluate them on a sample of positions. Keep promising expressions, including
   ones that make a few errors.
5. Evaluate the finalists on the entire list. Encode all the corrections and
   measure the total size of each result.

This is a form of
[program synthesis](https://dspace.mit.edu/entities/publication/bf74e326-5c4c-4a29-867a-cb0bd67fcc9f).
[Gauthier and Urban](https://arxiv.org/abs/2202.11908) trained a system to
choose which programs to try for integer sequences. In our problem we know every
required output. We can check a proposed program completely, even when we used
only a sample to find it.

An expression discarded on the sample might have been the best one. Exhaustive
search is possible if we bound the length of the programs, the constants they
can contain and the work each can do. That gives us the best program within
those limits, provided we test every permitted program and count the cost of its
corrections.

### Deriving a polynomial

For a list in which the increase from one entry to the next is regular, we can
compute the coefficients directly. Consider this example.

| Position                   |  0 |  1 |  2 |  3 |  4 |
| -------------------------- | -: | -: | -: | -: | -: |
| Entry                      |  2 |  3 |  6 | 11 | 18 |
| Increase to the next entry |  1 |  3 |  5 |  7 |    |
| Change in the increase     |  2 |  2 |  2 |    |    |

The first increase is 1. Each later increase is 2 more than the last. To get to
position $i$ we add 1 a total of $i$ times, plus twice the sum of the integers
from 0 through $i-1$. Thus

$$
f(i)=2+i+2\frac{i(i-1)}2=2+i^2.
$$

For any finite list, we can keep taking differences until we get a constant row.
Read the first number in each row, starting with the entries themselves. In our
example these numbers are 2, 1 and 2. Multiply them in order by

$$
1,\quad i,\quad \frac{i(i-1)}{2},\quad
\frac{i(i-1)(i-2)}{2\cdot3},\quad\ldots
$$

and add the results. To get each successive multiplier, multiply the previous
one by the next decreasing factor and divide by the next counting number. This
gives a polynomial for any nonempty finite list. The largest power of $i$ with a
nonzero coefficient is its _degree_. In the worst case we get down to a single
number before we find a constant row, and have as many coefficients as we had
entries.

An equation with additional unknowns gives a different kind of representation.
For example, $i=7t+r$ with nonnegative integers $t,r$ and $r<7$ specifies the
remainder $r$. A program can compute it by division. For a more complicated
equation we must also find a way to compute the unknowns. A
[single polynomial equation for a graph](inference/experiments/algorithms/compiler/functions/#a-single-diophantine-equation)
can include every graph link in its coefficients. Counting equations alone tells
us little about storage or computation.

### Combining functions for parts of a list

A list might begin with a polynomial, continue with a repeating sequence and end
with entries that are cheapest to store individually.

One way to find such a division is to split the list in half repeatedly. For
each part, try several functions. For a repeating sequence of length $p$, for
example, store its first $p$ entries. Divide the position within the part by $p$
and use the remainder to look up the entry.

Work from the smallest parts back up. At each step compare two sizes.

- The smallest description found for the whole part, including corrections.
- The sum of the best sizes for its two halves, plus the instructions for
  locating the halves.

Keep the smaller result. The choice for each half may itself involve several
different functions. If the costs are independent and add together, this gives
the cheapest combination among the splits and descriptions we tried.
[NeaTS](https://arxiv.org/abs/2412.16266) uses a related approach with several
kinds of functions and exact corrections for time series.

Our [piecewise compiler](inference/experiments/functional/pieces/) reduced one
mixed list of 1,048,576 integers from 2,621,464 to 199,704 bytes. Shuffling the
same integers left it unable to save any space.

## Part III. Using relationships between pairs

### Deriving a graph

The chain method extends to graphs with branches and cycles. Connect every pair
of rank 1. Predict the rank of a pair by the smallest number of links needed to
get from one Entity to the other. Choose a default rank for pairs with no path.
Store the corrections.

To compute all the ranks for A, first label A with zero. Label all its neighbors
1, then their still unlabeled neighbors 2, and continue. The first label an
Entity receives is the length of a shortest path from A. We can keep this row if
we expect more questions about A.

Another option is to store distances to selected Entities. If a shortest path
from A to B passes through C, its length is the sum of the lengths from A to C
and from C to B. Take the smallest such sum over the selected Entities. We need
to check whether our selection covers all the paths we need, or correct the
remaining cases. This is the principle behind
[shortest-path labeling](https://arxiv.org/abs/1304.4661).

### Recovering coordinates

Suppose the ranks of four Entities are as follows.

| Pair | $AB$ | $AC$ | $AD$ | $BC$ | $BD$ | $CD$ |
| ---- | ---: | ---: | ---: | ---: | ---: | ---: |
| Rank |    1 |    1 |    2 |    2 |    1 |    1 |

Take A as a starting point. Its rank-one neighbors are B and C. Give every
Entity two binary digits. Set the first to 1 if the Entity is closer to B than
to A. Set the second to 1 if it is closer to C than to A. For this calculation
an Entity has distance zero to itself.

| Entity | Distance to A | Distance to B | Distance to C | Digits |
| ------ | ------------: | ------------: | ------------: | ------ |
| A      |             0 |             1 |             1 | 00     |
| B      |             1 |             0 |             2 | 10     |
| C      |             1 |             2 |             0 | 01     |
| D      |             2 |             1 |             1 | 11     |

Now count the digits at which two Entities differ. B and C differ in both
places, giving rank 2. B and D differ in one, giving rank 1. Checking the six
pairs confirms the rule.

This method works for the full set of binary strings of a given length when rank
counts differing digits. Each neighbor of the starting point changes exactly one
digit. Moving the starting point to that neighbor shortens the distance to
precisely the strings that differ in that digit.

In a [test with 1,024 Entities](inference/experiments/functional/symbolic/) we
randomly reassigned their numbers before running the search. The test added one
to every count, which we subtracted to recover the digits. The search for short
expressions in the new numbers found no saving. Recovering ten digits per Entity
reduced the list from 261,898 to 1,288 bytes including the header.
[Eppstein](https://arxiv.org/abs/0705.1025) describes a more general test for
representing graph distances this way.

### Fitting coordinates to rank intervals

We can also search for coordinates when we have no exact rule for assigning
them. Give each Entity a list of numbers called a _vector_. To compare two
vectors, multiply their first numbers together, their second numbers together,
and so on. Add the products. This sum is their _dot product_.

For example, in the two-digit representation above, replace each 0 by $+1$ and
each 1 by $-1$. A and B now have vectors $(1,1)$ and $(-1,1)$. Their dot product
is $-1+1=0$. B and C have dot product $-1-1=-2$. We can reproduce the ranks by
giving rank 1 to scores at or above $-1$ and rank 2 to scores below it.

For 16 ranks, we need 15 dividing points, called _thresholds_. A score above all
the thresholds gives rank 1. Each threshold the score falls below increases the
rank by one.

The advantage of using intervals is that a whole range of answers to a
calculation will give the right integer. Suppose a pair needs a score between 5
and 8 to return the correct rank. A score of 7 already works. If the score is 4,
we want to increase it by at least 1. We can use that information to change the
vectors.

Here is one fitting procedure.

1. Choose the number of coordinates per Entity. Start with a distinct, nonzero
   vector for each Entity and an ordered set of thresholds.
2. Compute each pair's score and compare it with the interval for its recorded
   rank.
3. For a score outside the interval, calculate the change needed to reach the
   interval. For example, to increase the score of A and B, add a small multiple
   of B's vector to A's. This increases their dot product by that multiple times
   the sum of the squares of B's coordinates. To decrease the score, subtract
   instead.
4. Combine the proposed changes for each Entity before applying them. A change
   to A affects every pair containing A. Recalculate the scores and repeat. We
   can also adjust the thresholds, keeping them in order.
5. Round the coordinates to the precision we intend to store. Compute every rank
   again using the rounded values. Store the corrections needed by **this final
   calculation**.

This is related to fitting ordered ratings by
[maximum margin matrix factorization](https://people.csail.mit.edu/jrennie/papers/icml05-mmmf.pdf).
Our [implementation](inference/experiments/functional/ordinal/) also learns one
number per Entity that it adds to every score involving that Entity. The fit can
stop before every prediction is correct. The corrections make the result exact.

### Predicting one row from another

We can use the ranks themselves as coordinates. Write a row for each Entity
giving its rank with every other Entity, in order of Entity number. Fill the
unused position for the Entity itself with zero.

If two rows usually differ by 1, we can store the first row and predict the
second by adding 1 to each entry. Where that fails, store the difference between
the prediction and the required rank. This difference is called a _residual_.
Adding it to the prediction gives the exact entry.

To derive the order of the rows, start with any row. Among all pairs consisting
of a stored row and a remaining row, find the two whose differences are closest
to constant. Store the remaining row next, using the first to predict it. Repeat
until every row has a predecessor except the first. Include the order and the
predecessor numbers in the cost.

This applies the idea of
[reordering rows for compression](https://arxiv.org/abs/1207.2189) to a
symmetric table. The [experiment](inference/experiments/functional/reorder/)
uses the earlier rows for both Entities in a pair. It can regenerate the list in
order, but reading a single entry may require many earlier entries.

## Part IV. Choosing a representation

### The cost of a function

For a fixed set of available operations, count everything that has to change
when we give the reader a different list. This includes the choice of function,
its constants, any assignment of Entity numbers, its corrections and any index
needed to locate them. We can omit a common reader from the comparison if every
list has access to it. A program written specially for one list counts toward
that list's size.

This is the two-part form of the
[minimum description length principle](https://arxiv.org/abs/math/0406077).
Count the description of the rule and the information still needed to reproduce
the data given the rule.

For example, a prediction of rank 5 might be wrong 1,000 times. If it always
needs to change to 6, we only need to say where that happens. If every other
rank occurs about equally often, we also have to say which rank to use each
time.

More generally, if we know that $k$ of $m$ predictions are wrong and there are
$q$ possible ranks, the number of possible corrections is

$$
\binom{m}{k}(q-1)^k.
$$

The first factor counts the choices of positions. The second counts the
replacements. We could number these possibilities and store one integer giving
the choice, together with $k$. This is an example of
[enumerative coding](https://isl.stanford.edu/~cover/papers/transIT/0073cove.pdf).
A single integer can still take millions of bits.

### The cost of looking up one rank

If we want to regenerate the whole list, we can encode the corrections together.
We can give common corrections shorter descriptions and take advantage of what
we already know about the prediction. For instance, a score just above a
threshold is more likely to need a small correction across that threshold than a
score far from it.

For quick access to an arbitrary position, we can instead divide the list into
blocks. Here are two choices.

- **Store a separate stream of corrections for each block.** Keep a table giving
  the starting position of each stream. To look up an entry, start at its block
  and read up to the entry we need.
- **Give each position a bit.** Set the bit to 1 if the prediction is wrong.
  Store the replacements in order. To find a replacement, count the 1 bits
  before its position. We can keep this count at the start of each block so we
  only have to count within the block.

The first choice lets us describe many corrections together. The second lets us
skip the predictions for all the earlier entries. Both have to pay for the
index. Smaller blocks usually require a larger index.

### Limits on the search

There are $2^m$ lists of $m$ binary digits. There are only $2^m-1$ binary
descriptions shorter than $m$ bits, even counting the empty one. Thus some lists
cannot be shortened by any particular lossless method.

Allowing arbitrary programs introduces another limitation.
[Kolmogorov complexity](https://arxiv.org/abs/1504.04955) measures the length of
a shortest program producing a given list on a fixed general programming system.
In general there is no algorithm that computes that length. We can still compare
the sizes of the functions we actually find.

### A procedure for selecting a function

1. Specify whether we need to regenerate the list in order, look up individual
   positions, or both. Set limits on the time and memory we can spend.
2. Store the list directly using the necessary number of bits per entry. Keep
   this as a candidate throughout the search.
3. Try short expressions, repeated sequences and functions for parts of the
   list. For pair ranks, also try recovering links and coordinates from the
   table.
4. For each promising function, try several ways to encode the corrections.
   Count the bytes after writing all the data required by the reader.
5. Reopen the result using only the saved description. Reproduce every integer
   and compare it with the original. Check that indexed lookups give the same
   answers.
6. Among the verified descriptions that meet the time and memory limits, keep
   the smallest.

## Part V. Tests on two lists of word ranks

### Preparing the lists

We started with the same 6,119 words and 34,691 individual decisions. The
decisions leave most questions open. For these tests we made two different
choices of answers for the open questions. Both preserve every original
decision.

- For the [graph list](inference/experiments/algorithms/compiler/functions/), we
  used shortest paths to supply the missing ranks.
- For the
  [word-vector list](inference/experiments/algorithms/compiler/functions/semantic/),
  we used a language model to assign coordinates to the words and divided the
  resulting scores into intervals.

We then gave the search methods just the two finished lists, separately. We knew
how they had been made. We didn't supply the words, the decisions, the graph,
the coordinates or the thresholds. Each list contains 18,718,021 ranks from 1
through 16.

### Storage costs

The following sizes include the data needed to reconstruct the integers. The
first method allows a direct lookup. The others compress the list for storage.
XZ is a general file compressor.

| Representation                                                                                                                                | Graph list, bytes | Word-vector list, bytes |
| --------------------------------------------------------------------------------------------------------------------------------------------- | ----------------: | ----------------------: |
| Four bits per entry and a ten-byte header                                                                                                     |         9,359,021 |               9,359,021 |
| General file compression with XZ                                                                                                              |         2,311,844 |               6,887,556 |
| [Predict from similar rows](inference/experiments/functional/reorder/)                                                                        |           297,386 |               4,200,854 |
| [Recover the graph](inference/experiments/algorithms/compiler/functions/semantic/#cost-of-reproducing-this-list) and compress its corrections |            37,588 |              10,184,376 |

The function that did best on the graph list cost more than the entire
word-vector list when we applied it there.

For the word-vector list,
[fitting rank intervals](inference/experiments/functional/ordinal/) gave a
smaller result. The best archive we found used 288 coordinates per Entity. It
took 1,168,804 bytes for the fitted numbers, 553,769 bytes for 1,414,279
corrections and 26 bytes for the header. The total was **1,722,599 bytes**. We
reproduced every byte of the original file. This fit required substantial work
on the whole table. We haven't tested fitting it at a million Entities.

There is a mathematical reason to consider functions with thresholds and
corrections. For either of these lists, an ordinary polynomial of the position
alone needs degree **18,718,020** to reproduce every rank. That is the highest
degree a list of this length could require. If we assign one vector to each
Entity and require each dot product to equal the corresponding word-vector rank
directly, we need at least 3,059 coordinates per Entity. The
[calculations](inference/experiments/functional/limits/) apply to those
particular forms of the function.

### Direct lookup

For individual questions, we may want to answer immediately without regenerating
the list. On the graph list, a
[two-ended search](inference/experiments/functional/landmark/) took 145,197
bytes and about 652 nanoseconds per lookup. Storing additional path lengths
brought that down to 33 nanoseconds at a cost of 1,788,555 bytes. Looking up the
packed integer in the same test took 23 nanoseconds.

For the word-vector list, we tried a
[separate fit for direct lookup](inference/experiments/functional/patches/). The
predictor missed 1,147,316 entries. In all but 4,954 cases we could correct it
simply by crossing the nearest threshold. For example, if the score lies just
above the boundary between ranks 5 and 6, we change 5 to 6. For these entries we
only need to store **where** to make that change. We store explicit replacements
for the other 4,954 entries.

With a bit for every position, the index and function together took 4,234,194
bytes. Compressing the list of positions brought that down to 2,806,909 bytes.
The median time per rank was 25.52 nanoseconds with the compressed positions,
9.31 with one bit per position and 3.03 with the original packed list.

These are times per rank in batches of random queries with the data in memory.
Other jobs ran concurrently. The two experiments used different programs and
cache conditions. Compare times within each test.

For frequent individual questions on these two lists, we would keep the packed
list if we could afford the memory. With less memory, we would use the graph
with stored path lengths for the first list and the fitted coordinates with
indexed corrections for the second. For storage alone we would compress the
corrections together in both cases.

The [experiments](inference/experiments/functional/) include the programs,
measurements and sources for these methods.
