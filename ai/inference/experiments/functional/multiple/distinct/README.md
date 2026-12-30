# Discovering a switch between two score formulas

The [search](switch.cpp) recovered two formulas, their relative scale and the
rule for choosing between them from 2,096,128 distinct ranks. The description
took **28 bytes**, including three for the selector. Randomly renumbering the
Entities increased the total to **2,844 bytes**. These are planted examples. We
chose the candidate families knowing how we made the lists. The fitting program
receives only the ranks in pair order and the number of Entities.

## Separating the pairs and merging the scores

In the first example the search found the following score for Entity numbers
$1\le x<y\le 2048$.

$$
S(x,y)=
\begin{cases}
163(y^2-x^2) & y-x\le 743,\\
249xy & y-x>743.
\end{cases}
$$

Sort the scores together. Break ties by smaller $x$, then smaller $y$. Number
the pairs in the resulting order to recover the ranks. A second example keeps
equal scores tied and gives each distinct score the next consecutive rank. The
two branches have overlapping score ranges. Finding the Ordering within each
branch alone would leave open how to compare pairs from different branches.

The tied example illustrates how to recover the scale. The pair $(1,82)$ uses
the first branch and gives $82^2-1=6723$ before scaling. The pair $(3,1467)$
uses the other branch and gives $3\cdot1467=4401$. The ranks say these pairs
tie. Keep the first branch unchanged and multiply the second by
$6723/4401=249/163$. Clearing the denominator gives the two coefficients above.

## Finding the switch

We extend the [single score search](../../distinct/). Write $d=y-x$ and use
twelve possible terms

$$
x,\ y,\ x+y,\ d,\ x\mathbin{\oplus}y,\ xy,\ x^2+y^2,\ y^2-x^2,\ d^2,
\ x^3+y^3,\ y^3-x^3,\ d^3
$$

where $\oplus$ is bitwise exclusive OR. The first five are also candidates for
the quantity $H$ that decides which branch to use.

1. Try the supplied numbering. Also try a walk starting from each endpoint of
   one lowest-ranked pair. At each step visit the remaining Entity with the
   lowest rank relative to the current one, breaking ties by input ID. Use the
   visit order as the new numbering.
2. For each numbering try a single term and a sum $F+zG$ of any two terms. We
   try either sign on each term and require $z>0$. If those fail, try $F$ when
   $H\le c$ and $zG$ otherwise. Test retaining ties and, for lists without ties,
   breaking equal scores by pair order.
3. To find possible thresholds $c$, draw 1,024 pairs with replacement, remove
   duplicates and sort the sample by the supplied ranks. For each consecutive
   comparison that $F$ gets wrong, both pairs cannot be in its region. Thus $c$
   must be smaller than the larger of their two values of $H$. If $G$ gets a
   comparison wrong, $c$ must be at least the smaller value of $H$. Try every
   remaining integer threshold from 0 through twice the number of Entities. This
   covers every possible division by these five terms.
4. For each candidate write every score as $A+zB$, putting zero in the unused
   component for a switch. Subtract the scores of consecutive pairs in rank
   order. A tie gives an equality. An increase requires a positive difference,
   or a nonnegative one if the pair order would break a score tie correctly.
   Intersect these constraints on $z$, first for the sample and then for the
   whole list. Stop at the first contradiction. If the interval survives, add
   the endpoint numerators and the denominators separately to get a fraction in
   it, treating infinity as $1/0$.
5. Clear the denominator, serialize the rule and regenerate every rank. Keep the
   smallest successful layout, allowing the original packed list as a fallback.
   Decoding sorts all pair scores, taking $O(m\log m)$ time and $O(m)$ space for
   $m$ pairs.

The sample only eliminates impossible candidates. The complete search covers the
indicated terms and thresholds on the tested numberings. A different numbering,
vocabulary or treatment of exceptions might permit other formulas.

## Measurements

The [results](results.csv) count the actual byte arrays. Packed lists have an
eight-byte header and use the minimum fixed number of bits per rank starting at
zero. A global rule has a seven-byte header including the tie policy and
numbering flags, two one-byte term IDs and two signed eight-byte coefficients. A
switch adds a one-byte selector ID and a two-byte threshold. A new numbering
uses eleven bits per Entity for 2,048 Entities. The common decoder and temporary
sorting arrays are excluded.

| Input, 2,048 Entities                         | Distinct ranks | Global rule or packed | Allow switch | Allow switch and new numbering |
| --------------------------------------------- | -------------: | --------------------: | -----------: | -----------------------------: |
| Single quadratic score                        |      2,096,128 |                    25 |           25 |                             25 |
| Gap threshold                                 |      2,096,128 |             5,502,344 |           28 |                             28 |
| Gap threshold with ties                       |      1,108,336 |             5,502,344 |           28 |                             28 |
| Sum threshold                                 |      2,096,128 |             5,502,344 |           28 |                             28 |
| Exclusive OR threshold                        |      2,096,128 |             5,502,344 |           28 |                             28 |
| Gap threshold, shuffled IDs                   |      2,096,128 |             5,502,344 |    5,502,344 |                          2,844 |
| Same, with ties                               |      1,108,336 |             5,502,344 |    5,502,344 |                          2,844 |
| Shuffled IDs and two distinct ranks exchanged |      2,096,128 |             5,502,344 |    5,502,344 |                      5,502,344 |
| Shuffled ranks                                |      2,096,128 |             5,502,344 |    5,502,344 |                      5,502,344 |

The global column also allows the walks. The middle column holds the original
numbering fixed. Twenty further examples with 512 Entities used seeded choices
of terms and coefficients, four per selector. All twenty used 28 bytes.
Exchanging just two ranks in the shuffled-ID example defeated the search because
we required every comparison to hold without corrections.

## Limits from ties in the image data

On six [sets of image ratings](../../observed/) we used the exact ranks of the
mean scores. The search retained the packed integers on all six. We can bound
the errors even if a selector can assign each pair to any branch for free.

Assume each branch applies a strictly monotone function to one of the twelve
terms. For a group of $t$ pairs with the same true rank, all correctly predicted
members assigned to one branch must have exactly the same value of its term. Let
$M$ be the greatest frequency of any one value of any term in this group. Then
$k$ branches can get at most $kM$ members of the group right. At least
$\max(0,t-kM)$ replacements are necessary. Add the bounds across groups. For two
branches we tighten this by using the two terms' own maximum frequencies,
summing the errors and then minimizing over choices of those two terms. A group
of size $t$ also requires at least $\lceil t/M\rceil$ branches to avoid
corrections.

| Input       | Errors with 2 branches, at least | With 4 | With 8 | With 16 | Branches for zero errors, at least |
| ----------- | -------------------------------: | -----: | -----: | ------: | ---------------------------------: |
| Animals     |                            6,124 |  4,833 |  3,119 |     542 |                                 24 |
| Automobiles |                            6,373 |  5,602 |  4,594 |   2,914 |                                 36 |
| Fruits      |                            6,340 |  5,400 |  3,992 |   1,851 |                                 32 |
| Furniture   |                            6,321 |  5,373 |  4,001 |   1,870 |                                 33 |
| Various     |                            6,355 |  5,397 |  4,011 |   2,073 |                                 34 |
| Vegetables  |                            6,282 |  5,431 |  4,139 |   2,032 |                                 37 |

Each list has 7,140 entries. We took the smallest bound across the tested
numberings. The bounds allow overlapping choices in counting the possible
correct predictions and may be loose. They do not apply to other numberings,
arbitrary functions of both Entity numbers or methods that can give unequal
scores the same rank.

## Reproduction

Run the [image converter](../../observed/ratings.py) first. From the repository
root with Bash and GCC 16.2, run

```sh
d=ai/inference/experiments/functional/multiple/distinct
out=$(mktemp -d)
g++ -std=c++20 -O3 -Wall -Wextra "$d/switch.cpp" -o "$out/switch"
prlimit --as=1350000000 -- "$out/switch" \
  tmp/fc-panel/observed/{animals,automobiles,fruits,furniture,various,vegetables}.txt \
  > "$out/results.csv"
diff "$d/results.csv" "$out/results.csv"
```

Omit the file arguments for just the synthetic examples.
