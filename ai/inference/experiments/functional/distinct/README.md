# Recovering a score formula from ranks

All 2,096,128 ranks in one test were different. The [search](discover.cpp) found
a 25-byte rule reproducing the entire 5,502,344-byte list. After randomly
renumbering the Entities, it found the same rule and recovered the numbering.
That took 2,841 bytes in all.

On six [sets of human ratings](../observed/), every score formula in the tested
family needs corrections for at least 31.8% of the ranks. This result uses the
exact ranks of the mean ratings. No rounding to four bits is involved.

## Deriving a score

Suppose the numbers on two Entities are $x<y$, starting at 1. The first test
generated scores

$$
65537(y^2-x^2)+7927(y-x).
$$

Sort all scores from smallest to largest, giving the first distinct value rank
1, the next rank 2, and so on. Equal scores get the same rank. Supply only the
ranks in pair order and the number of Entities. The search found the score

$$
711(y^2-x^2)+86(y-x).
$$

Sorting this second set of scores reproduced every rank. The two coefficient
ratios differ. Even two million distinct ranks left room for a different rule.

Here is the search.

1. Try the original numbering and the order of row sums. Also try numbering an
   Entity first, then numbering the others in order of their rank with it,
   breaking ties by original ID. For up to 128 Entities, try every starting
   Entity. For larger lists try both endpoints of one lowest and one highest
   ranked pair. Try the reverse of each numbering too.
2. Let $d=y-x$. Choose one or two of the twelve terms $x$, $y$, $x+y$, $d$,
   $xy$, $x^2+y^2$, $y^2-x^2$, $d^2$, $x^3+y^3$, $y^3-x^3$, $d^3$ and the
   bitwise exclusive OR of $x$ and $y$. Try both signs for each term.
3. For two signed terms $F,G$ consider $F+zG$ for any positive real $z$.
   Dividing by the absolute value of the first coefficient always gives this
   form without changing the ordering. For one term take $G=0$.
4. Sort the pairs by the supplied ranks. For consecutive pairs subtract the
   first score from the second. The result $A+zB$ must be positive for a strict
   increase and zero for a tie. For example, $5-2z>0$ gives $z<5/2$. Keep the
   tightest lower and upper bounds and any value forced by ties. Discard a
   candidate on the first contradiction.
5. If there is no forced value, take a fraction strictly between the bounds. For
   bounds $a/b$ and $c/d$, use $(a+c)/(b+d)$, writing infinity as $1/0$. Clear
   denominators and divide out common factors. The search computes everything
   using integers. There is no coefficient grid or cutoff.

The adjacent tests suffice because transitivity gives every other comparison.
When all candidates fail, split the comparisons into five groups by taking every
fifth comparison with each possible starting offset. For each numbering and
group, try the first surviving formula on the entire list and store all
corrections. This extra search is heuristic. A single swap can affect at most
four adjacent tests in a list of distinct ranks, so at least one group will
avoid those tests. This does not guarantee recovery of the numbering or rule.

## Measurements

Each generated list has 2,048 Entities. The table reports
[actual byte array sizes](results.csv). The program decodes each array and
checks every entry.

| Generation rule or change             | Distinct ranks | Packed bytes | Chosen bytes |
| ------------------------------------- | -------------: | -----------: | -----------: |
| Quadratic example above               |      2,096,128 |    5,502,344 |           25 |
| Same, randomized Entity numbers       |      2,096,128 |    5,502,344 |        2,841 |
| Also exchange two ranks               |      2,096,128 |    5,502,344 |        2,861 |
| Shuffle all those ranks               |      2,096,128 |    5,502,344 |    5,502,344 |
| $(x+111)(y+111)$, randomized IDs      |      1,072,498 |    5,502,344 |        2,841 |
| Shuffle those product ranks           |      1,072,498 |    5,502,344 |    5,502,344 |
| $y^3-x^3+37(y^2-x^2)$, randomized IDs |      2,092,101 |    5,502,344 |        2,841 |
| $y-x$, randomized IDs                 |          2,047 |    2,882,184 |        2,841 |
| $y^4-x^4$, randomized IDs             |      2,096,050 |    5,502,344 |    5,502,344 |

For the product the search recovered $xy+111(x+y)$. The constant term drops out
of every comparison. The fourth-power case shows how even a short rule can fall
outside this search. The two [word lists](../) both fell back to packed ranks.

All sizes exclude the shared program. Packed ranks use an eight-byte header and
the minimum fixed width for rank minus one. A formula stores a seven-byte
header, two term numbers of one byte each and two signed eight-byte
coefficients. A changed numbering costs another 11 bits per Entity in this
experiment. Corrections cost four bytes for their count and eight bytes per
replacement.

### Looking up an individual rank

General decoding sorts all $m$ scores, taking $O(m\log m)$ time and $O(m)$
space. For the two uncorrected quadratic examples the header records that all
scores are distinct. We can compute any rank by counting the smaller scores.

Write $P(x)=711x^2+86x$. Given a target score $s$, start with $j=1$. For $i=1$
through $n-1$, raise $j$ to at least $i$, then advance it as long as $j<n$ and
$P(j+1)-P(i)<s$. Add $j-i$ to the count. The largest qualifying endpoint cannot
move backward because $P(i)$ increases. The count plus one is the rank. Both
indices advance at most $n$ times. The program checked this linear-time lookup
on 4,096 sampled pairs per list against the full sort.

## Lower bounds for the exact human lists

For each of the 244 numberings in each image set, start with every candidate.
Process the consecutive comparisons in rank order, shuffling only within ties.
When the last candidate fails, set aside all pairs in this group and begin the
next group at the next unused pair. Each completed group requires at least one
wrong rank. If every rank in it were correct, its comparisons would all hold. No
pair belongs to two groups.

Take the smallest count of such groups over the tested numberings. This gives
the following [lower bounds](bounds.csv).

| Image set   | Distinct ranks | Required replacements out of 7,140, at least |
| ----------- | -------------: | -------------------------------------------: |
| Animals     |            125 |                                        2,276 |
| Automobiles |            109 |                                        2,289 |
| Fruits      |            128 |                                        2,288 |
| Furniture   |            115 |                                        2,290 |
| Various     |            101 |                                        2,282 |
| Vegetables  |            137 |                                        2,287 |

These bounds apply to densely ranking one score from this dictionary on one of
the tested numberings. Other numberings, term sets, or rules that merge unequal
scores into one rank could give different results. The counts alone give no
lower bound on bytes.

## Reproduction

Prepare the [word lists](../) and run the
[image converter](../observed/ratings.py) first. From the repository root with
Bash and GCC 16.2, run

```sh
d=ai/inference/experiments/functional/distinct
out=$(mktemp -d)
g++ -std=c++20 -O3 -Wall -Wextra "$d/discover.cpp" -o "$out/discover"
prlimit --as=900000000 -- "$out/discover" \
  tmp/word-ranks/ranks.bin tmp/semantic-ranks/ranks.bin \
  tmp/fc-panel/observed/{animals,automobiles,fruits,furniture,various,vegetables}.txt \
  > "$out/results.csv" 2> "$out/bounds.csv"
diff "$d/results.csv" "$out/results.csv"
diff "$d/bounds.csv" "$out/bounds.csv"
```

Omit the file arguments to run only the generated tests.
