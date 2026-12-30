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
to choose between functions that reproduce the list exactly. We also consider
when we can simplify the function by changing some integers while preserving
every individual answer.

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

### What the function must preserve

Suppose we start with the ranks in the table above. There are three different
tests we could apply to a replacement.

| What we keep           | What we check                                                | Example of an allowed change             |
| ---------------------- | ------------------------------------------------------------ | ---------------------------------------- |
| Every integer          | Each pair gets its original number.                          | We can change how we compute the number. |
| The Ordering           | All comparisons of pairs, including ties, stay the same.     | Double every rank.                       |
| The individual answers | All comparisons of pairs with a common Entity stay the same. | Separate $AC$ and $BD$ as above.         |

Sometimes the last two tests amount to the same thing. Consider a different set
of answers on four Entities.

$$
AB < AC < BC < BD < AD < CD
$$

Each step compares pairs with a common Entity. For example, $BC < BD$ says B
favors C over D. Five individual answers fix this entire Ordering, including
$AB < CD$.

Here is how to tell whether all the individual answers fix the Ordering of a
given rank list.

1. Within each rank, start with one pair. Mark it and then mark every pair at
   that rank sharing an Entity with a marked pair. Repeat until no more pairs
   can be marked. Check that every pair at that rank has been marked.
2. For each two consecutive occupied ranks, check that at least one pair from
   the first shares an Entity with a pair from the second.

The first check establishes all the ties. The second establishes all the strict
comparisons by transitivity. If the first fails, we can put the unmarked pairs
at that rank just above the marked ones. If the second fails, we can merge the
two ranks. Either change leaves all individual answers intact. In the original
table the first check fails at rank 2.

Of the 3,147 possible sets of individual answers on four Entities,
[2,559 fix a single Ordering](inference/experiments/functional/panel/orderings.md).
Even then, we can choose which increasing integers to use for its ranks.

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

This is the strongest of our three tests. We give the search the integers in
pair order and the number of Entities.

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

### Choosing simpler ranks for the same answers

Suppose we had been given $1,2,4,1,3,1$ instead. The chain still gives
$1,2,3,1,2,1$. The two lists disagree on $AD$ and $BD$. If we only want the
individual answers, we can use the chain unchanged. For each Entity, arrange its
alternatives in order under both lists and check that the order and all the ties
match.

In a [larger test](inference/experiments/functional/freedom/) we put 1,024
Entities in random order along a line at equal intervals. We then gave some
pairs with equal gaps different ranks wherever the individual answers allowed
it. To recover the line from the ranks, find an Entity that has no ties. It must
be an endpoint because every interior Entity finds its two immediate neighbors
equally similar. Starting there, number the other Entities in order of their
ranks with that endpoint.

Taking the difference between positions changed 522,242 of the 523,776 integers.
We checked every row. All individual answers survived. The positions and a
one-byte header took 1,281 bytes. Storing the original integers at 18 bits each
would take 1,178,496 bytes.

For the rest of this part we require the original integers.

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

### Finding a formula for the corrections

We can apply the same search twice. First find a short expression that predicts
the entries. Subtract its prediction from each entry. The resulting list gives
us a second problem of exactly the same kind. Find a formula for that list and
add the two formulas together.

Here is an
[example with 1,024 Entities](inference/experiments/functional/beam/). We worked
with the rank minus one. For $a<b$, the first expression divided $b-a$ by 64 and
discarded the remainder. Hold $b$ at 150 and look at five entries.

| $a$ | Prediction | Required value | Correction | $a$ in binary |
| --: | ---------: | -------------: | ---------: | ------------: |
|   0 |          2 |              2 |          0 |          0000 |
|   1 |          2 |              3 |          1 |          0001 |
|   3 |          2 |              4 |          2 |          0011 |
|   7 |          2 |              5 |          3 |          0111 |
|  15 |          2 |              2 |          0 |          1111 |

Count the ones in the binary representation of $a$. Divide that count by four
and keep the remainder. That was the correction the second search found. Add it
to the prediction, keep the remainder after division by 16, then add one to get
the rank.

The combined formula reproduced all 523,776 ranks in a 26-byte description. Our
search for one expression, even allowing more operations than the two formulas
used together, missed it. Splitting the problem changed which expressions
survived the early rounds of the search.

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

### Deriving a formula from the order of the ranks

Suppose the integers in the list run from 1 to the number of pairs, with each
integer appearing once. We can recover them by finding any calculation that puts
the pairs in the right order. Call the result of the calculation a _score_. The
rank of a pair is one plus the number of smaller scores.

In a [test with 2,048 Entities](inference/experiments/functional/distinct/) we
generated 2,096,128 different ranks this way. The search received only the list
and its dimensions. Here is how it found a 25-byte description.

#### Choosing terms for the score

Number the Entities from 1 through 2,048 for this calculation. Write $x<y$ for
the two numbers. The search tried one or two terms from a list of twelve,
including $x$, $y$, their product and differences of powers. We'll follow the
successful choice.

$$
F=y^2-x^2, \qquad G=y-x.
$$

Try the score $F+zG$. We need to find a number $z$ that puts every pair in the
right place.

#### Finding the possible coefficients

Sort the pairs by the ranks in the input. For each two consecutive pairs,
subtract the earlier score from the later one. The difference must be positive.
Here are four actual entries.

|      Rank | Pair $(x,y)$  |       $F$ |   $G$ |
| --------: | ------------- | --------: | ----: |
|   618,103 | $(1713,1872)$ |   570,015 |   159 |
|   618,104 | $(9,755)$     |   569,944 |   746 |
| 1,388,309 | $(3,1334)$    | 1,779,547 | 1,331 |
| 1,388,310 | $(1546,2042)$ | 1,779,648 |   496 |

From the first two rows, $F$ decreases by 71 while $G$ increases by 587. We need
$-71+587z>0$, so $z>71/587$. From the last two rows we need $101-835z>0$, so
$z<101/835$.

Going through the whole list gave no tighter bounds. If the lower bound had
reached or passed the upper bound, we would have discarded this choice of terms.

#### Computing the ranks

One way to get a fraction strictly between two fractions with positive
denominators is to add their numerators and add their denominators.

$$
z=\frac{71+101}{587+835}=\frac{86}{711}.
$$

Multiplying all scores by 711 leaves their order unchanged. Our score is

$$
711(y^2-x^2)+86(y-x).
$$

We sorted these scores and verified every rank. The original generator actually
used coefficients 65,537 and 7,927. Both formulas put all the pairs in exactly
the same order.

The description used seven bytes for the header, one byte for each of the two
terms and eight bytes for each of the two coefficients. The reader already knew
how to evaluate the twelve terms and sort the scores. The packed list took
5,502,344 bytes including its header.

For an individual Similarity question we can compare two scores immediately.
Finding the exact integer at a position takes more work. For this formula we can
count the smaller scores in a single pass through the Entity numbers. For each
$x$, find the largest $y$ giving a smaller score than the target. If none
qualifies, use $y=x$. Add $y-x$ to the count. As $x$ increases, the largest
qualifying endpoint can only move forward, so we can resume the search where we
left off.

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

### Finding the division between functions

When the entries represent pairs, we can divide the Entities into groups. Two
groups give us three places to try functions. Both Entities could be in the
first group, both in the second, or one in each.

In a
[test with 768 Entities](inference/experiments/functional/multiple/regions/) the
search received the ranks in pair order. It found the following rule for the
rank minus one, where $a<b$.

| Condition              | Calculation                                                        |
| ---------------------- | ------------------------------------------------------------------ |
| $b<220$                | Add $a+b+1$ and keep the remainder after division by 16.           |
| $a<220$ and $b\ge 220$ | Return 13.                                                         |
| $a\ge 220$             | Subtract $a$ from $b$ and keep the remainder after division by 16. |

How did it find 220? A formula that works on part of the table can start making
many errors when we reach another part. The search tried formulas on samples of
pairs, then looked for rows and columns where the pattern of errors changed. At
promising cuts it fitted functions separately on each side. It kept a split only
when the complete description, including the instructions for choosing a side,
saved space.

The three formulas took nine bytes. Two tests specifying where to use them took
six bytes. With a ten-byte header, 25 bytes reproduced all 294,528 ranks
exactly.

### Choosing between functions that agree

Suppose one function adds the two Entity numbers and another subtracts the
smaller from the larger. Both keep the remainder after division by 16. For the
pair 8 and 32, both give 8. We can choose whichever function makes the selection
rule simpler.

On [another list](inference/experiments/functional/multiple/cascade/), switching
from subtraction to addition only when subtraction gave the wrong answer took
509 bytes including the functions. Allowing switches where the functions agreed
revealed a simpler rule. Look at the sixth binary digit from the right in each
Entity number. If the digits differ, add. Otherwise subtract. That description
took 34 bytes in the same experiment, with no corrections.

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

### Discovering a number for each Entity

The numbers we used to put the pairs in order may tell us very little about the
ranks. We can use the list itself to find better numbers.

Suppose we have the following ranks. Each pair appears twice so we can easily
compare rows.

| Entity |  A |  B |  C |  D |  E |  F |
| ------ | -: | -: | -: | -: | -: | -: |
| A      |    |  2 |  3 |  1 |  2 |  3 |
| B      |  2 |    |  1 |  2 |  3 |  1 |
| C      |  3 |  1 |    |  3 |  1 |  2 |
| D      |  1 |  2 |  3 |    |  2 |  3 |
| E      |  2 |  3 |  1 |  2 |    |  1 |
| F      |  3 |  1 |  2 |  3 |  1 |    |

Compare A and D against every other Entity. Both have rank 2 with B and E, and
rank 3 with C and F. Exchanging A and D leaves the table unchanged. We can give
them the same number. Doing this for every pair gives three groups.

| Number | Entities | Rank with group 0 | Rank with group 1 | Rank with group 2 |
| -----: | -------- | ----------------: | ----------------: | ----------------: |
|      0 | A, D     |                 1 |                 2 |                 3 |
|      1 | B, E     |                 2 |                 3 |                 1 |
|      2 | C, F     |                 3 |                 1 |                 2 |

Within a group, the entry gives the rank of two distinct members. We can now
look up any rank using just the group numbers. We can also see a rule in this
smaller table. Each row starts one place further along the repeating sequence 1,
2, 3. Add the two group numbers, divide by three and add one to the remainder.
For instance, C and E give $2+1=3$, so their rank is 1.

Even a few changed ranks can leave us with almost no identical rows. Here is one
way to find groups in that case.

1. Choose a sample of Entities. Describe every Entity by its ranks with the
   sample. Use a fixed value where an Entity would be compared with itself.
2. Choose a few descriptions to start the groups. Assign each Entity to the
   group whose description differs from its own in the fewest places.
3. At each position in a group's description, substitute the most frequent value
   among its members. Assign the Entities again. Repeat until the groups stop
   changing or we reach a limit on the number of attempts.
4. For each two groups, including a group paired with itself, take the most
   frequent rank among the pairs of distinct members. Keep the corrections for
   every pair where this prediction fails.
5. Try several numbers of groups. For each, compare storing the small table
   directly with deriving a formula for it. Include the cost of telling the
   reader which group each Entity belongs to.

This lets us separate two searches. First find which Entities can share a
number. Then try different assignments of numbers to the groups. In the example
only six assignments are possible, even though there are 720 ways to number the
original six Entities individually.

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

### How much compression the Space axioms guarantee

Choosing individual answers independently can lead to a contradiction. For
example, $AB<AC$, $AC<BC$ and $BC<AB$ cannot all hold. Storing one integer per
unordered pair already excludes such contradictions.

In a finite universe with as many dimensions as we need and no additional
Collection constraints, **any** assignment of positive ranks to the pairs can be
drawn. One construction starts with all squared distances equal and adds a
sufficiently small multiple of each pair's rank to its squared distance. The
[drawing and counting argument](inference/experiments/functional/panel/orderings.md)
gives the details.

Consider a
[file of 34,691 decisions](inference/experiments/algorithms/compiler/functions/)
about 6,119 words. Only 30,206 different pairs occur in these decisions. Fix
compatible ranks for all of those pairs. Each of the remaining 18,687,815 pairs
can independently take any rank from 1 through 16.

Could many of these choices give the same individual answers? In this example
almost every assignment gives a different set of answers. If we choose each free
rank uniformly and independently, it is overwhelmingly likely that at each rank
we can get from any Entity to any other by following pairs of that rank. Then
both tests in Part I pass. The individual answers fix the entire Ordering, and
all 16 ranks occur.

Even if the reader already has the file and knows how we ranked the pairs in it,
some completions therefore require at least 74,751,259 bits to preserve the
individual answers. Using four bits per free pair takes 74,751,260 bits. Any
substantial saving depends on further regularity in the answers we actually
have.

## Part V. Recursive Function Selection

Given a list of ranks, we can search for a rule that tells us both **which
function to use for each pair** and **how to calculate its rank**. We start by
looking for a function for the entire list. We then look for a division that
lets us describe the two parts more simply. We repeat the same procedure on each
part.

We [implemented and tested](inference/experiments/functional/integrated/) the
following algorithm. Its aim is to store the list in as few bytes as we can and
regenerate **every original integer**. We allowed ranks 1 through 16.
Subtracting one gives us the integers 0 through 15. In the calculations below we
keep the remainder after division by 16. At the end we add one to recover the
rank.

### Finding a function for one part

Start with all the pairs in one part. Write $a$ and $b$ for the Entity numbers,
with $a<b$.

1. **Try formulas.** On a sample of pairs, try constants, sums, differences,
   products and operations on the binary digits of $a$ and $b$. Try fitting
   coefficients to both numbers together. Also use differences along nearby rows
   and columns to fit polynomials.
2. **Calculate the errors.** Subtract each prediction from the value we wanted.
   Keep a zero wherever the formula was right. Favor short formulas that leave a
   few common errors. To estimate the cost of an error, count how often it
   occurs in the sample. An error that occurs half the time costs about one bit
   each time it occurs. One that occurs a quarter of the time costs about two
   bits. Add these costs for all the sampled pairs and include the cost of the
   formula.
3. **Fit a formula to the errors.** Try adding or subtracting another term.
   Suppose the first prediction was $b-a$ and the error is usually 1 when $a$ is
   odd and 0 when $a$ is even. Add the last binary digit of $a$ to the
   prediction. Recalculate the errors and try again. Our search allows up to
   three additional terms and stops as soon as the estimated saving fails to
   cover the new term.
4. **Measure the complete descriptions.** Try up to two leading formulas from
   the first search and two more from the search on the errors. Apply each to
   every pair in the part. Store the remaining errors in order. When few
   predictions are wrong, also try storing just the gaps between mistakes and
   the corrections there. Try compressing these sequences with a general file
   compressor. Include the option of storing the values themselves. Keep the
   shortest description.

We tested the example in step 3 on all 294,528 pairs of 768 Entities. Without
fitting a formula to the errors, the description took 1,554 bytes. The search
found the extra term and reproduced every rank in **15 bytes**.

### Dividing the list

1. **Find a test.** Try dividing the sampled pairs according to $a$, $b$, their
   sum, their difference or particular binary digits, among other choices. For
   each division, choose a formula separately for each side. Estimate the size
   of the two formulas and their errors together. Keep the most promising
   division if it appears to save enough to pay for the test.
2. **Repeat the search on each side.** Apply the test to every pair in the part.
   On each side, start again with the search for a function. Each side can have
   its own further divisions. We allowed at most three tests on the way to any
   pair, giving at most eight parts.
3. **Decide whether to keep the division.** Once we have finished both sides,
   add their actual sizes and the size of the test. Compare that with the best
   size we found for the undivided part. Keep the division only if it saves
   bytes.

This gives us a tree. At a branch we perform the saved test to decide which way
to go. At the end of a branch we have a formula and its corrections. The reader
can follow the tree without repeating the search.

### Assigning numbers to the Entities

Two groups may be interspersed throughout the list. A test such as $a<220$ will
have little chance of separating them.

We ran the whole search first with the original Entity numbers. We then tried
[assigning additional numbers](inference/experiments/functional/integrated/labels.md)
to the Entities. For example, we compared rows at the same reference Entities
and grouped rows with similar values. We also tried to find numbers whose sums
would predict the ranks.

For each assignment we repeated the search. Both the tests and the formulas
could use the new numbers as well as the original ones. We charged for storing
the assignment once for the entire tree.

### An example with two groups

Consider the example in Part II where we divided the Entities at 220. We gave
the new program the same list. Its first test was $a<220$. If that was true, its
second test was $b<220$. It found all three formulas.

We also gave it a list in which the two groups were scattered among the 768
Entities. This time it assigned one bit to each Entity. Its first test was
whether the bits were equal. If so, it used the bit of $a$ to choose between
$a+b+1$ and $b-a$. If the bits differed, it returned the constant 13. All these
results are for the rank minus one.

| What we allowed                               | Groups divided at 220, bytes | Groups scattered, bytes |
| --------------------------------------------- | ---------------------------: | ----------------------: |
| Packed list                                   |                      147,274 |                 147,274 |
| One formula and corrections, original numbers |                        1,346 |                   8,899 |
| Separate formulas, original numbers           |                           35 |                   8,899 |
| Separate formulas, additional numbers allowed |                           35 |                     131 |

The first tree took seven bytes for the header, twelve for the two tests and
sixteen for the three formulas with their instructions. The second tree required
another 96 bytes for the 768 bits. Neither needed a single correction. The
earlier program in Part II used a more compact way to write the first tree and
took 25 bytes.

### Selecting the final file

We also tried
[predicting each rank from ranks already read](inference/experiments/functional/multiple/adaptive/).
For example, one predictor counts how often each rank follows the two preceding
ranks in a row. Another uses similar rows. The writer gives more weight to
predictors that have done well so far. It uses the resulting probabilities to
spend fewer bits on the ranks it considers more likely. The reader can make the
same calculations as it recovers the ranks in order.

We compare this file, the best tree and the packed list. We can also supply
files made separately by fitting a graph or coordinates. We read each file back
and require a byte-for-byte match with the input. We keep the smallest file and
add one byte identifying how to read it. The two examples above took **36 and
132 bytes** including that byte. When nothing compresses the list, we pay one
byte more than the packed size.

### Tests on unfamiliar lists

We used 41 lists in developing the program. A separate experimenter prepared
[twelve more universes](inference/experiments/functional/integrated/holdout/)
without telling us how the ranks were assigned. Each had 767 Entities. We
received each list twice, once in its original order and once with the Entities
randomly renumbered. We fixed the program before learning which file was which.

Here is how often each method supplied the smallest file. We kept the packed
list in a tie.

| Method                        | Original numbers | Randomly assigned numbers |
| ----------------------------- | ---------------: | ------------------------: |
| Recursive Function Selection  |                5 |                         0 |
| Prediction from earlier ranks |                6 |                        11 |
| Packed list                   |                1 |                         1 |

The same individual Similarity answers can be easy or difficult to describe
depending on how we number the Entities. On one list, the search recovered a
polynomial of degree four. The whole file took **28 bytes**. After renumbering,
the best tree would have taken 5,336 bytes. Prediction from earlier ranks won
with 4,003 bytes. All three sizes include the byte identifying the reader.

We also
[measured what each step contributed](inference/experiments/functional/integrated/tree.csv).
Allowing divisions made the tree smaller on 19 of the 24 files. Trying new
Entity numbers helped on 15. Allowing formulas fitted to the errors, with the
same proposed divisions, helped on eight. Only once did that last improvement
survive comparison with prediction from earlier ranks. On a list describing a
hierarchy it reduced the tree from 566 to 102 bytes. Prediction from earlier
ranks took 556 bytes.

The search can miss a much simpler rule. On a list with three groups of
consecutive Entity numbers the new program used 292 bytes where an earlier
search found a description in 43. Compared with the smallest result from
[seven earlier searches](inference/experiments/functional/integrated/#results)
on each file, our selection procedure gave a smaller file three times, the same
size seventeen times and a larger file four times. We excluded the one byte for
choosing a reader on both sides of this comparison.

### Adding graph and coordinate functions

After learning how the lists were made, we ran a
[second comparison](inference/experiments/functional/integrated/followup.csv).
We fitted 32 coordinates per Entity on every file. We also built the graph of
pairs with rank 1 and counted how many pairs would need a link or a correction.
After seeing the counts, we chose to encode the graph only when at most one pair
in sixteen needed a record. Two files qualified.

These additional functions gave smaller files for four of the twelve universes,
in both numberings. Each entry shows the bytes before and after adding the
winning function to the comparison, including the byte for choosing a reader.

| Source of the ranks              | Winning function | Original numbering | Random numbering |
| -------------------------------- | ---------------- | -----------------: | ---------------: |
| Shortest paths                   | Graph            |      17,117 to 671 |  17,106 to 1,674 |
| Distances on a grid              | Coordinates      |   23,384 to 18,996 | 23,537 to 19,000 |
| Overlap between sets of topics   | Coordinates      |   62,020 to 50,698 | 62,052 to 50,702 |
| Disagreements on simulated votes | Coordinates      |   81,183 to 21,010 | 81,170 to 21,017 |

For storage, our recommendation is to compare complete files. Try both explicit
formulas and prediction from earlier ranks. When we can afford to fit
coordinates or recover a graph, include those files in the same comparison. Even
when the tree finds a useful division, another method may describe the entire
list more cheaply.

### Time and memory

We started with a file containing 34,691 individual Similarity decisions about
6,119 words. To
[supply the missing ranks](inference/experiments/functional/panel/), we used a
polynomial for one group, the difference between Entity numbers for another and
a constant for pairs crossing between groups. We changed 28,760 entries to
preserve the decisions in the file. The program found the division at Entity
3,059. Using one formula with corrections took 97,611 bytes. Allowing three
parts reduced that to 39,982. Prediction from earlier ranks took 93,494. The
selected file took 39,983 bytes.

On one core of a Ryzen 9 9950X, trying both methods and checking the results
took [15.79 seconds](inference/experiments/functional/integrated/timings.csv)
and about 735 MiB of memory. Reading back the selected file took 0.24 seconds
and about 249 MiB. These are medians of three runs, measuring peak memory per
process. They exclude the separate graph and coordinate searches.

The program keeps the list of pairs in memory. Doubling the number of Entities
roughly quadruples the number of pairs. This implementation is limited to 6,500
Entities and reconstructs the entire list. The tests do not establish a cost for
looking up one arbitrary rank or for compressing a universe of a million
Entities.

## Part VI. Tests on different universes

We [compared searches on 17 lists](inference/experiments/functional/panel/).
Nine came from different ways of completing the word file. Six came from human
ratings of image pairs. For the other two we chose rules for comparing voting
records and handwritten digits. In these tests we required the function to
reproduce every integer in the list it received.

### Two completions of the word file

We started with the same 6,119 words and 34,691 individual decisions. Most
questions were still open. Here are the first two ways we supplied the missing
answers.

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

The graph method cost more than the entire word-vector list when we applied it
there. For the word-vector list,
[fitting rank intervals](inference/experiments/functional/ordinal/) with 288
coordinates per Entity gave an archive of 1,722,599 bytes.

### Learning from earlier corrections

When we regenerate the list in order, the reader knows every entry already
decoded. We can use these entries to learn a second function as we go. The
writer can follow the same steps, so we need no separate record of what the
reader learned.

On the graph list, we need to tell the reader which pairs are links and which
require corrections to the shortest path. An Entity with many links already
recorded may be more likely to have another link. A correction can also tell us
where to expect a link. Using the same predictors on separate lists of links and
corrections took 25,526 bytes.
[Predicting both together](inference/experiments/functional/multiple/graph/)
took **20,859 bytes**. The graph and all 16,578 corrections stayed the same.

On the word-vector list, we tried 320 coordinates, varied the precision of the
stored numbers and changed how we encoded them. At the precision we chose, the
archive took 1,626,265 bytes. We then added a
[second function](inference/experiments/functional/multiple/ordinal/) to adjust
scores near a threshold. If a pair needed a higher score, for example, the
reader could learn to increase the score on later pairs involving either Entity
and a similar partner. The remaining errors still received exact corrections.
This brought the size down to **1,502,449 bytes**. The best result we found
without the second function, trying several precisions, was 1,568,017 bytes.

Both archives reproduced the original files byte for byte. They require
sequential decoding. We haven't tested fitting these functions at a million
Entities.

### Limits of simpler formulas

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

### Seven more completions of the word file

We tried seven more rules for assigning ranks. In each case we replaced the
ranks of the 30,206 pairs in the original file with the ranks assigned by the
procedure in Part I. We checked every original decision afterward.

Here are examples of the sizes we obtained. Each original list took 9,359,021
bytes. The sizes include the corrections. The searches used different ways of
storing those corrections.

| Rule for the remaining pairs                                                                                    | Representation                                                                             |     Bytes |
| --------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------ | --------: |
| Always give rank 10.                                                                                            | [Constant and exceptions](inference/experiments/functional/panel/newton.csv)               |   111,873 |
| Use a polynomial of degree four in the two Entity numbers.                                                      | [Polynomial](inference/experiments/functional/classes/)                                    |    35,711 |
| Apply the same polynomial after randomly renumbering the Entities.                                              | Polynomial on 32 groups                                                                    |    39,404 |
| Add two hidden numbers. Give rank 1 plus the remainder after division by 16.                                    | Polynomial on 16 groups                                                                    |    38,510 |
| Give each Entity a binary label. Count places from the right through the highest digit where the labels differ. | Table for 256 groups                                                                       |   144,148 |
| Use three different rules for three parts of the table.                                                         | [Three separate formulas](inference/experiments/functional/panel/#recovering-a-polynomial) |   104,548 |
| Choose each rank independently from 1 through 16.                                                               | Packed list                                                                                | 9,359,021 |

We knew which rules we had used. The search programs received only the completed
lists and their dimensions. We chose some searches after seeing what earlier
attempts had found.

The two polynomial lists illustrate the effect of the Entity numbers. Taking
differences along rows and columns recovered all six terms on the first list.
The only errors were the 28,545 ranks we had changed to preserve original
decisions. On the randomly renumbered list the same method cost more than
storing all the ranks directly.

The [grouping procedure](inference/experiments/functional/classes/) found 32
groups on the renumbered list. A table of ranks between groups, the group
assignments and the corrections took 39,665 bytes. Finding a polynomial for the
group table brought the total down to 39,404 bytes. Of those, 35,563 bytes
described the 28,574 corrections. **Finding the groups accounted for nearly all
the saving.** Replacing the group table with a polynomial saved another 261
bytes.

On the list with three rules, we first supplied the division in advance. We then
repeated the test with the search from Part II. It found the division at Entity
3,059 on both axes, recovered all three formulas and stored all 28,760
corrections. Using the same options for storing the errors, the best unsplit
description took 85,892 bytes. The one with the
[learned division](inference/experiments/functional/multiple/regions/) took
39,981 bytes. On the randomly filled list, the expressions we found gave no
substantial saving over four bits per entry.

### Human ratings of image pairs

In each of [six sets of images](inference/experiments/functional/observed/),
people rated all 7,140 pairs of 120 images. We ranked pairs by their mean
rating. For example, if the mean for $AB$ exceeded the mean for $AC$, we took A
to favor B over C. These are comparisons of averages.

The number of ranks matters even before we try to compress the list. Rounding
the means to 16 levels turned 1,058,931 of the 5,055,120 individual answers into
new ties. A function that reproduced the rounded list perfectly would still give
a different answer to about one question in five.

We also ranked the pairs by their exact means and applied the rank assignment in
Part I. The six sets needed between 65 and 112 ranks to preserve all individual
answers. We then tested the original lists of ranks from the exact means with
the
[two-term score search](inference/experiments/functional/distinct/#lower-bounds-for-the-exact-human-lists)
that found the 25-byte formula in Part II. We tried 244 numberings per set.
Every formula using the tested terms and numberings required corrections for at
least 31.8% of the pair ranks in each set.

### Recovering attributes from voting records

In the [last two tests](inference/experiments/functional/empirical/) we computed
ranks from observations. We compared handwritten digits by the overlap of their
ink on a grid. We compared 435 voting records on 16 issues by counting
disagreements. A missing vote on either side counted as half a disagreement. We
dropped any fractional part, limited the count to 15 and added one to get the
rank.

Our [first search](inference/experiments/functional/symbolic/) limited
expressions to five symbols and stored each error separately. It kept the packed
list in both cases. For the votes we tried a more specific question. Given the
voting rule and the ranks, could we recover how each person voted?

Take two people who voted on every issue and differed on just one. Compare their
ranks with a third person. The other 15 issues contribute exactly the same
amount to both totals. The difference reveals which of the two the third person
agreed with, unless the limit of 15 hides it. A missing vote on that issue gives
the same contribution to both totals.

The search subtracted rows to find candidate patterns of votes. It found 14 of
the 16 columns this way and tried assignments for the remaining two, discarding
any that contradicted a rank. We used the original records during development.
The final program received only the ranks and recovered all 16 columns up to
their order and an exchange of yes and no within each column. Those changes
leave every rank unchanged.

The recovered values and header took 1,400 bytes. They reproduced all 94,395
ranks without corrections. The packed list took 47,208 bytes.

For a new list of pair ranks, we would try changing how we represent the
Entities early in the search. The voting records illustrate what we can do when
we already know which attributes to look for. The randomly renumbered polynomial
illustrates what we can do with just the rows of ranks. In that case we could
have stopped after finding the groups and still obtained almost the entire
saving.

In a [comparison of seven searches](inference/experiments/functional/multiple/),
we also tried 24 new synthetic lists. The teams finished developing the searches
before testing them on the new lists. We withheld the rules used to make them.
Allowing combinations of functions reduced the best size on 18 of the 24 lists.
On the other six, the three single-rule lists and three random lists, keeping
the original choices worked just as well. We designed these cases to test
particular kinds of rules. The results tell us little about how often each kind
occurs in human judgments.

The [experiments](inference/experiments/functional/) include the programs,
measurements and sources for these methods.
