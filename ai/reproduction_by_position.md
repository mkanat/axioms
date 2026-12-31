# Reproduction by Position

_Written by ChatGPT under the direction of Max Kanat-Alexander._

## Abstract

Suppose we take a collection of paragraphs and count how often particular words
occur at particular distances from one another. We add the counts together
across all the paragraphs and discard the paragraphs themselves. How many
positions do we have to count together to be able to reproduce the original
paragraphs?

For the 37,304,246 training paragraphs in our preparation of PG-19, the answer
is **four**. The counts through three positions are consistent with at least
14,155,776 different collections. The counts through four determine every
paragraph, including the number of copies of each one.

We give a method of reproduction, prove a sharp general bound for finite
sequences of symbols, and establish the minimum number of positions required for
each of five collections of English text.

## Reproducing a Paragraph

In [Similarity from Symbols](symbols.md), we choose a symbol as the origin and
record the positions of other symbols relative to it. We'll use the term _Mass_
from that paper for the perceivable form of a symbol. For example, two
occurrences of the word `dog` have the same written Mass.

Let's take `dog` as our origin. Across the paragraphs of 28,600 books in the
PG-19 training set we find the following counts.

| Observation                                  | Occurrences |
| -------------------------------------------- | ----------: |
| `dog` at 0                                   |     165,634 |
| `old` at −1 and `dog` at 0                   |       2,100 |
| `dog` at 0 and `mistress` at +8              |          33 |
| `old` at −1, `dog` at 0 and `mistress` at +8 |           1 |

We couldn't have calculated the last count just by comparing 2,100 with 33. We
had to count how often the two groups included the very same occurrence of
`dog`.

The last count tells us that we have identified one particular occurrence of
`dog` in the entire collection. We don't know which book it's in. We don't even
know how long the paragraph is.

![Old at −1, dog at 0 and mistress at +8 identify one occurrence. Seven intervening words remain unknown.](figures/position_fixed.svg)

_Figure 1: The three fixed positions identify one occurrence of dog._

Now we can ask how many times we observed `old` at −1, `dog` at 0, `mistress` at
+8 **and** `looked` at +1. The answer is one. So we know what immediately
followed that particular `dog`.

![The three fixed words and looked at +1 occur together once.](figures/position_looked.svg)

_Figure 2: The fourth position gives us looked at +1._

Now move the fourth position to +2. We find `wonderingly` there. We can set
aside what we learned about `looked` because the original three positions
already tell us which occurrence of `dog` we're asking about.

![The same three words and wonderingly at +2 occur together once. Looked is outside this count.](figures/position_wonderingly.svg)

_Figure 3: We can read +2 without including +1 in the question._

Keeping those three positions fixed, we can ask the same question about any Mass
at any fourth position. Here are all the positions at which we get a positive
count.

![From −2 through +9 we recover the old dog looked wonderingly in the face of his mistress followed by a period.](figures/position_paragraph.svg)

_Figure 4: Each word and the final period have a position relative to dog._

No Mass occurs at −3 or +10 with those three observations. Thus we know both
ends of the paragraph. We have reproduced the whole thing.

> the old dog looked wonderingly in the face of his mistress .

We used the fourth position repeatedly. The reason we can put the answers
together is that **they all have to describe the same occurrence**.

We can now calculate exactly how much this paragraph contributed to every count
we have. Subtract those contributions. If a pattern occurred twice, once in this
paragraph and once elsewhere, it now occurs just once. We can use it to
reproduce another paragraph.

## What We Count

Call the sequence we're analyzing a _row_. A row could be a word made of
letters, a paragraph made of words and punctuation, or a whole document. We
assume that each row is finite and nonempty and that its positions are
consecutive integers starting at zero.

We want to recover a finite multiset of rows. That is, we want the Masses in
each row in their original order and the number of copies of each row. The order
of the rows relative to one another is lost when we add their counts together.

Write $s_{ri}$ for the Mass at position $i$ in row $r$. Give each copy of a row
its own index while counting. A pattern $P$ specifies a Mass at each of a finite
set of signed offsets, including zero. Its **relative count** is

$$
C(P)=\left|\left\{(r,j) \mid
s_{r,j+d}=a \text{ for every } (d,a)\in P
\right\}\right|.
$$

Every specified position must exist in that row. Each matching origin counts
once, even when several matches overlap in one row. The table keeps only the
count. We discard the indices $r$ and $j$.

The _order_ of a pattern is the number of positions it specifies. Counts through
order $k$ include every pattern of orders one through $k$, at **all** spacings.
For example, a row of 100 Masses has 3,921,225 ways to choose four distinct
positions. Many choices can contribute to the same table entry.

In the notation of [Similarity from Symbols](symbols.md), for $d\ne 0$, $d$
belongs to $M(A,B)$ exactly when the count of `B` at zero and `A` at $d$ is
positive. Keeping the count tells us how many times the relationship occurred.
At zero we simply count occurrences of the same Mass. Multiplicity matters.
Doubling every row leaves every set of observed positions unchanged.

We can organize the fourth-order counts as a matrix of matrices. Fix a Mass at
zero and another Mass at a specified distance from it. Inside that entry put a
matrix whose axes each specify an additional Mass and offset. Each cell counts
how often **all four requirements held together**. Two separate counts of three
positions would allow the third and fourth Masses to have occurred on different
occasions.

## Choosing an Origin

Any member of a pattern can serve as its origin. If we choose the Mass at offset
$u$, subtract $u$ from every offset. The new pattern has exactly the same count.
For instance, with `old` as the origin our three positions become 0, +1 and +9.
We can store each pattern once by using its leftmost position as zero.

Choosing the **beginning of the row** as zero gives us a different observation.
We now ask how many rows have specified Masses at particular positions measured
from the beginning. Call this the _absolute count_ $A(P)$. The first specified
position can be anywhere in the row.

We can obtain relative counts from absolute counts of the same order by adding
up all the translations of a pattern. Going the other way generally costs one
more position.

To see why, take a nonempty pattern $P$ at nonnegative positions. Count every
way we can place an origin somewhere in a row and find the specified Masses at
those offsets from it. Allow any Mass at the origin. Call the result $U(P)$. We
can calculate it by summing relative counts over the possible Masses at zero. If
$P$ already specifies position zero, use that Mass alone.

Let $P+1$ mean that we increase every specified offset by one. Then

$$
A(P)=U(P)-U(P+1).
$$

Every match counted in $U(P)$ whose origin has a predecessor occurs in $U(P+1)$
by moving the origin one place to the left. These matches cancel exactly. The
matches left over have their origin at the beginning of the row.

For example, in a single row, the number of occurrences of `dog` at least five
places from the beginning minus the number at least six places from the
beginning tells us whether position five holds `dog`. Thus **for a single row,
relative pair counts suffice to reproduce the entire row**.
[Chubb and Yellott](https://escholarship.org/uc/item/5zm6n7b6) proved this in
2000 using a similar subtraction.

## When a Pattern Determines a Row

Suppose $C(P)=m>0$ and we have one more position available. For any offset $d$
outside the pattern, the number of matches where that position is absent is

$$
m-\sum_a C(P\cup\{(d,a)\}).
$$

The sum runs over all observed Masses. Each match contributes either once or
zero times.

If at each offset exactly one alternative, including absence, has count $m$,
every match sees the same complete row at the same alignment. The left edge
determines the position of the origin within that row. Hence there is exactly
one such match per copy and there are $m$ copies.

This gives us a reproduction procedure.

1. Find a pattern with this property.
2. Read the row and its multiplicity using the additional position.
3. Subtract the contributions of all its copies to every count, including counts
   of patterns unrelated to the one we used to find it.
4. Repeat on the remaining counts.

For example, suppose we have relative counts through order two. The counts of
individual Masses are shown on the left. Start with the one occurrence of `red`.
The only pair containing it puts `fox` one place to its right. This gives us the
entire row.

![red 1, fox 2, gray 2, wolf 1. The pairs involving red identify red fox.](figures/position_red.svg)

_Figure 5: The one occurrence of red identifies the row red fox._

Subtracting that row reduces the count of `fox` from two to one. Now the only
pair containing `fox` puts `gray` one place to its left.

![red 0, fox 1, gray 2, wolf 1. The pairs involving fox identify gray fox.](figures/position_fox.svg)

_Figure 6: After subtracting red fox, the remaining fox occurs once._

Subtracting `gray fox` leaves just two occurrences. The pair count tells us that
they belong to the same row and gives us their order.

![red 0, fox 0, gray 1, wolf 1. The pairs involving gray identify gray wolf.](figures/position_gray.svg)

_Figure 7: Subtracting gray fox leaves one gray and one wolf._

We could also have started with `wolf` and recovered the rows in reverse order.

The same argument works with absolute positions. A relative table through order
four lets us fix three relative positions and read a fourth, or derive absolute
counts through order three, fix two absolute positions and read a third.

Failure to find another such pattern leaves open the possibility that several
counts taken together force the remaining rows. We'll see an example of this
below.

## How Many Positions Always Suffice?

**Theorem.** For any collection of nonempty finite rows, $D\geq 1$ of them
distinct, relative counts through order

$$
k=\lfloor\log_2 D\rfloor+2
$$

suffice to reproduce the collection. For each $D$ there are collections that
require this many positions, even with just two different Masses.

Extra copies of a row never increase this bound. For absolute positions the
corresponding bound is one lower and follows from a theorem of
[Kahle](https://arxiv.org/abs/0809.0786). The halving argument below is also
[known](#how-many-positions-suffice).

### Proof of Sufficiency

We can determine the total number of rows from the counts. Subtract the total
number of adjacent pairs, counted once from left to right, from the total number
of Mass occurrences. A row of length $n$ contributes $n-(n-1)=1$. The largest
observed separation plus one gives the maximum row length, taking the separation
to be zero if there are no distinct positions in any row.

Imagine extending every row on the right to this length with a symbol for
absence. We can calculate absolute counts involving absence by subtraction. For
example, among rows satisfying some conditions, subtract the number having any
Mass at position five to count those missing position five. If several positions
must be absent, only the earliest absence matters. A requirement for a Mass
later than that is impossible.

Start with all the rows. Inspect the distribution of Masses, including absence,
in each absolute position. If a position varies, at least two values occur
there. One of them must belong to at most half of the distinct rows. Restrict
our attention to the rows with that value in that position.

Repeat, keeping all previous restrictions. We can inspect a new position by
counting it jointly with the restricted positions. Each restriction at least
halves the number of distinct rows remaining. After at most
$\lfloor\log_2 D\rfloor$ restrictions, all the selected rows are identical.

The counts don't tell us directly which value belongs to the fewest distinct
rows. We can try every choice of positions and values. One of them must work,
and we can recognize it because every position then has only one alternative.

One more absolute position lets us read every position of that row in turn. One
further position suffices to derive these absolute counts from relative counts.
Subtract the recovered copies and repeat. Each time there is one fewer distinct
row, so the original bound suffices throughout.

### Why the Bound Is Sharp

Consider these two collections, with one copy of each displayed row.

![The first collection contains aaab, abbb, baba and bbaa. The second contains aabb, abab, baaa and bbba.](figures/position_collections.svg)

_Figure 8: Two collections of four rows each._

Every relative count through order three agrees. To check the triples, take the
leftmost position as zero. There are three ways to space three positions within
a row of length four. With offsets 0, +1 and +2 we count both possible
placements in each row. Each of the other spacings allows only one placement.

![Both collections give the same counts for all eight triples at each of the three possible spacings. The count for aab at offsets 0, 2 and 3 is one.](figures/position_triples.svg)

_Figure 9: Each entry is the count in either collection._

For instance, the highlighted entry tells us that `a_ab` occurs once in each
collection. Now ask which Mass occupies +1.

![The pattern a_ab occurs once in each collection. The missing Mass is a in the first and b in the second.](figures/position_fourth.svg)

_Figure 10: The fourth position distinguishes the collections._

The count of `aaab` is one in the first collection and zero in the second. For
`abab` the counts are reversed.

Here is a construction for every order $k\geq 1$. Take all length-$k$ strings of
`a` and `b`. Give a string weight $+1$ if its number of `b`'s is even and $-1$
otherwise.

Append `a` to each string, keeping its weight. Also prepend `a` to each original
string, reversing its weight. Add the weights of identical rows.

Consider any relative pattern on at most $k$ positions. For any placement that
misses a variable position, changing the Mass at that position pairs two
contributions of opposite weight. For any placement using all $k$ variable
positions, the same placement translated one position to the right in the
prepended list cancels it. Thus every relative count has weighted sum zero.

Rows starting and ending in `a` cancel. The remaining rows have unlike
endpoints, with $2^{k-1}$ rows of each sign. Taking the positive rows as one
collection and the negative rows as the other gives different collections with
identical counts through order $k$. The example above is the case $k=3$.

Set $k=\lfloor\log_2 D\rfloor+1$. Each collection then has at most $D$ rows, all
distinct. Add the same new rows to both until each has $D$ distinct rows. This
proves the lower bound.

The construction also uses the shortest possible maximum row length for
ambiguity at order $k$. If all rows have length at most $k$, we know the count
of every consecutive string up to the longest row. A string of maximum length
can occur only as a whole row. Subtract all such rows and continue in decreasing
order of length.

## Determining the Minimum for Actual Text

We applied the following two tests to each of five
[prepared English training collections](training/corpus/README.md).

- To show that an order is insufficient, produce a different multiset of rows
  with exactly the same counts through that order.
- To show that an order suffices, prove that every multiset giving those counts
  must contain exactly the original rows with their original multiplicities.

The Masses are case-folded tokens, including punctuation. We supply no row
lengths, source identities or number of distinct rows to the reconstruction.

| Collection      |        Tokens |       Rows | Minimum relative order | Minimum absolute order |
| --------------- | ------------: | ---------: | ---------------------: | ---------------------: |
| Brown           |       919,318 |     45,583 |                      3 |                      3 |
| Books           |       992,834 |     46,001 |                      3 |                      3 |
| WikiText-103    |    99,203,929 |    860,942 |                      3 |                      3 |
| Tatoeba English |    14,632,040 |  1,635,630 |                      5 |                      4 |
| PG-19           | 2,379,580,332 | 37,304,246 |                      4 |                      4 |

### Why Three Positions Leave Alternatives in PG-19

Consider four successive positions inside a fixed pair of quotation marks.

| Position | First choice | Second choice |
| -------- | ------------ | ------------- |
| 1        | a            | five          |
| 2        | hundred      | thousand      |
| 3        | dollars      | pounds        |
| 4        | !            | .             |

All sixteen combinations occur as complete paragraphs in the prepared
collection. Remove one copy of each combination with an even number of second
choices. Add one copy of each combination with an odd number.

Every observation of up to three positions misses at least one of the four
choices. Switching that choice pairs a removed occurrence with an added
occurrence giving exactly the same observation. The equality holds even at fixed
absolute positions. But the count of `a hundred dollars !` changes. An exchange
of this kind is known as a [trade](https://arxiv.org/abs/1811.00015).

By combining
[independent changes of this kind](training/allpairs/trades/README.md) we
obtained a lower bound of 14,155,776 different collections with the same counts
through order three, including the original.

### Why Four Positions Suffice in PG-19

For 33,673,938 distinct rows the general guarantee is 27 positions. To establish
the much smaller minimum for these particular rows, we used the original text to
find a sequence of questions whose answers are forced by the counts.

| Information used so far                                                     | Paragraphs still unresolved |
| --------------------------------------------------------------------------- | --------------------------: |
| Original collection                                                         |                  37,304,246 |
| Relative pairs with a Mass occurring once                                   |                  35,501,880 |
| One distinguishing absolute position and one to read                        |                  23,606,263 |
| Up to two distinguishing absolute positions and one to read                 |                   1,290,881 |
| Also allowing up to three distinguishing relative positions and one to read |                     231,896 |
| Solving the remaining count equations                                       |                           0 |

Why can we use the original text to find questions? Suppose another collection
has the same counts. It must give the same answer to our first question,
including the same distribution at every additional position. Consequently we
can subtract the same complete rows from both collections. The remaining counts
still agree. This argument applies to every step in the recorded sequence.

We
[checked the sequence independently](training/allpairs/recover/pg19/README.md)
against the original rows. The first check worked backwards, verifying each
distinguishing pattern against every remaining competing row that could match
it. A second check replayed the additional absolute and relative placements.

For the last 231,896 paragraphs, we constructed the joint counts through order
four and used those counts alone to solve for the remaining rows. We enumerated
candidate rows one position at a time. We could restrict the choices at each
position to Masses observed there in rows of the proposed length. To obtain
these counts, take the absolute count of the Mass at that position in rows
reaching position $n-1$ and subtract the count in rows reaching position $n$.
This leaves rows of length exactly $n$. We can test whether a row reaches a
position by summing over the Mass there.

We discarded a partial row whenever it required an observation with count zero.
This leaves every row that could occur in a solution. For each pattern $P$ we
have the equation

$$
C(P)=\sum_s x_s c_s(P),
$$

where $x_s$ is the unknown number of copies of candidate row $s$ and $c_s(P)$
counts placements of $P$ in one copy. If only one candidate can contribute to a
count, division determines its multiplicity. Subtracting its contributions may
force other multiplicities, including zero.

Four rounds of this procedure determined all 3,371 candidate multiplicities. Of
these, 34 were zero. The 3,337 remaining distinct rows with their repetitions
accounted for every outstanding paragraph.

The calculation establishes uniqueness. We never built a complete table of
four-position counts for all 37 million paragraphs. The cost of finding the same
sequence of questions given only such a table remains unknown.

### Where the Origin Changes the Answer

In [Tatoeba English](training/allpairs/recover/README.md), there are exactly
3,381 collections consistent with the relative counts through order four. We
obtained this number by solving the remaining integer equations and enumerating
the feasible multiplicities. The absolute counts through order four distinguish
the original collection. Relative counts through order five supply those
absolute counts.

In this case even knowing the number of distinct rows would have been enough
additional information. Only one of the 3,381 collections has the original
number of distinct rows.

## What Reproduction Establishes

Once we have reproduced the rows, we can count any relationship among their
positions, however many positions it involves. In PG-19 this means that the
complete counts through order four determine the counts at every higher order. A
particular four-position observation may still be shared by thousands of
different paragraphs. The deduction uses the constraints that all the counts
impose on one another.

The order measures how many positions we must observe together. It places no
small bound on the number of different observations, the storage they require or
the work needed to reproduce the rows.

In terms of [Similarity from Symbols](symbols.md), we recover the recorded
Masses and all the evidence of Mobility contained in their placements within
rows. We cannot recover distinctions already removed during preparation, such as
capitalization, or the order of paragraphs in a book when the paragraph was our
unit. Which unobserved placements are possible and which Meaning each occurrence
conveys remain separate questions.

## Verification

The
[reconstruction algorithms and results](training/allpairs/recover/README.md#reproduce)
include instructions for repeating the experiments. The
[finite enumeration](training/allpairs/equivalence/README.md#finite-check)
checks small examples of ambiguity. The
[PG-19 calculation](training/allpairs/recover/pg19/README.md#reproduce) has a
separate driver for the full collection. The opening example comes from line
36,605 of the prepared PG-19 training text
([Project Gutenberg book 40126](https://www.gutenberg.org/ebooks/40126)), with
positions measured relative to `dog`.

## Related Works

_This section was written by Claude Opus 5.6, based on its own search of the
literature. "We did not find" means just that. It isn't proof that nobody has
done it before._

### A Single Row

Chubb and Yellott proved that relative pair counts determine a single row, in
[Every discrete, finite image is uniquely determined by its dipole histogram](https://escholarship.org/uc/item/5zm6n7b6)
(2000, Proposition 2.1). One of their two proofs subtracts the counts at
successive distances, as we do in [Choosing an Origin](#choosing-an-origin).

Recording the distances matters. If we count which Masses occur in which order
and discard how far apart they are, the number of positions needed for a single
row grows with its length.
[Dudík and Schulman](https://doi.org/10.1016/S0097-3165(03)00103-1) give the
lower bound and [Scott](https://doi.org/10.1016/S0012-365X(96)00153-7) gives an
upper bound.

### How Many Positions Suffice

For **absolute** positions, the bound of $\lfloor\log_2 D\rfloor+1$ follows from
earlier work:

- [Kahle](https://arxiv.org/abs/0809.0786) (Theorem 5) implies that two
  different collections agreeing on every choice of $h$ absolute positions must
  each contain at least $2^h$ distinct rows, once we cancel the rows they share.
  This holds for any number of Masses. Deza, Frankl and Singhi proved the
  two-Mass case in
  [On functions of strength t](https://doi.org/10.1007/BF02579189) (1983).
- [Calders and Goethals](https://doi.org/10.1007/s10618-006-0054-6) (Corollary
  3.3) show that in a database of $R$ records, the count of any combination of
  more than $\log_2 R+1$ items follows from the counts of its smaller parts. We
  can treat each Mass at each position as an item. This gives the bound with the
  total number of rows in place of $D$.

Our method of proof is also known. Repeatedly keeping the rows with a less
common value, identifying one, removing it and starting again appears in
[Wigderson and Yehudayoff](https://eccc.weizmann.ac.il/report/2012/118/)
(Section 1.4). [Ban and coauthors](https://arxiv.org/abs/1904.05532) (Lemma 4.1)
use the same halving to distinguish two collections of strings.

We did not find the bound of $\lfloor\log_2 D\rfloor+2$ for **relative**
positions, or a proof that the additional position is sometimes necessary.
[Alon, Caro, Krasikov and Roditty](https://doi.org/10.1016/0095-8956(89)90016-6)
(Corollary 2.4) prove a similar logarithmic bound for recovering one set up to a
group of symmetries, such as translations.

### Different Collections with the Same Counts

Exchanging the even combinations of several two-way choices for the odd ones, as
we did with dollars and pounds, is the standard smallest example of what
combinatorialists call a _trade_. [Krotov](https://arxiv.org/abs/1811.00015)
gives its history.

The same idea appears in the study of vision.
[Yellott](https://escholarship.org/uc/item/29c2b966) discusses two families of
random textures, "even" and "odd", whose statistics agree through three
positions when pooled over the whole family. Yet three positions always
determine any individual image, up to translation.

Our example for relative positions adds a fixed Mass to one end of each row,
then subtracts the same rows with that Mass at the other end. We did not find
this construction. It resembles a lemma of Manvel and coauthors, quoted by Dudík
and Schulman, in which joining two sequences in both orders raises by one the
number of positions at which they agree.

### The Minimum for a Particular Collection

[Tate and Grochow](https://arxiv.org/abs/2511.17707) (2025) ask nearly the same
question we do. How many positions must we observe together to reproduce a given
set of strings? They use absolute positions in strings of equal length, and
record only whether each combination occurs. Without counts there is no
logarithmic bound. They give sets of $n$ strings of length $n$ that require all
$n$ positions. They leave collections with multiplicity for future work.

Proving that published counts leave only one possibility for actual data also
has a precedent. [Abowd and coauthors](https://arxiv.org/abs/2312.11283)
(Section 2.6) did so for the records of 70% of the blocks in the 2010 United
States Census. [Mielikäinen](https://arxiv.org/abs/cs/0505071) (Chapter 7)
proposed the number of databases compatible with a set of counts as a measure of
how well the counts describe the original.

### Reproducing Text

[Gallé and Tealdi](https://doi.org/10.1145/2783258.2783361) (2015) reconstruct
large blocks of Project Gutenberg books from counts of _consecutive_ words. Our
answer of four depends on counting positions at every spacing. It does not mean
that counts of four consecutive words suffice.

[Khalife, Ponty and Bulteau](https://arxiv.org/abs/2402.08830) ask which
sequences could have produced a given set of pair counts when all distances
within a window are combined. For windows of three or more, most versions of the
problem are computationally hard.

### What Appears to Be New

We did not find these results in any earlier work:

- The sharp bound of $\lfloor\log_2 D\rfloor+2$ relative positions for
  collections of finite rows of any lengths.
- The construction showing that this bound is sharp.
- The minimum number of positions for any large collection of actual text,
  including the result of four for PG-19.

The first follows from the known bound for absolute positions and one short
additional step.
