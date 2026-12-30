# Exact recurrences for a list of ranks

We tried to generate each integer from earlier integers, keeping the
[two lists](../) in their original order. Both contain 18,718,021 ranks. We
asked for exact reproduction without corrections.

| Requirement                                                           |      Graph | Word vectors |
| --------------------------------------------------------------------- | ---------: | -----------: |
| Shortest period, allowing a partial last repetition                   | 18,718,021 |   18,718,021 |
| Smallest window for any function of consecutive preceding ranks alone |     30,484 |        5,853 |
| Lower bound on window size for a fixed weighted sum plus a constant   |  9,359,010 |    9,359,009 |

Window size measures how far back a formula must reach. A large window can still
have a short formula, for example one that uses only its first and last values.
These bounds don't apply to a program that takes two Entity numbers as input.

## Functions of a fixed window

Suppose the first $k$ ranks are given. For each subsequent rank use the same
function of the last $k$ ranks, with no position, other state or corrections.

On the graph list, 30,483 consecutive ranks starting at position 9,219,762 agree
exactly with the 30,483 starting at 8,049,177. One block is followed by rank 1
and the other by rank 16. Any function of the preceding 30,483 entries or fewer
must give the same answer in both places. The word-vector list has 5,852
matching ranks starting at 1,574,584 and 1,592,143, followed by 9 and 10.
Positions start at zero.

We found these examples by
[sorting all suffixes](https://profs.scienze.univr.it/~liptak/ALBioinfo/files/sequence_analysis.pdf#page=115)
and scanning the common prefixes of adjacent suffixes. Every group with the same
prefix is contiguous. If there are different next ranks, two adjacent members of
the group must have different next ranks. A suffix ending exactly at the prefix
comes first and imposes no condition.

The [scan](memory.csv) also proves that adding one entry to each of the two
window lengths suffices. Every window of the resulting length with a successor
is unique. A lookup table would then have to give a separate answer for every
remaining position.

Separately, the
[prefix table](https://cs.brown.edu/courses/csci1810/fall-2023/resources/ch2_readings/kmp_strings.pdf#page=12)
found no nonempty proper prefix that is also a suffix of either list. A period
$p$ in a list of length $n$ requires a match of length $n-p$. Even a partial
second repetition of the whole pattern is impossible.

## Fixed weighted sums

Let $a_i$ be the rank at position $i$. We allow arbitrary real coefficients in
the rule

$$
a_{i+r}=b+\sum_{j=0}^{r-1} c_j a_{i+j}
$$

for every $i$ with $0\le i<n-r$. Subtracting consecutive equations eliminates
$b$. The $m=n-1$ differences $u_i=a_{i+1}-a_i$ must obey the same recurrence
with constant term zero.

Write $F(x)=\sum_{i=0}^{m-1} u_i x^i$. A solution of order $r$ gives polynomials
$P,Q$ satisfying

$$
FQ\equiv P\pmod{x^m},\qquad \deg P<r,\quad \deg Q\le r,\quad Q(0)=1.
$$

In fact $Q(x)=1-\sum_j c_j x^{r-j}$ cancels every coefficient from $r$ through
$m-1$. This is a
[Padé approximation](https://kaltofen.math.ncsu.edu/bibliography/86/Ka86_stoc.pdf#page=10)
problem. The same test covers a rational generating function with numerator
degree below $r$ and denominator degree at most $r$ for the original ranks,
since its coefficients would satisfy such a recurrence.

### Testing all real coefficients

Drop $Q(0)=1$ and ask whether any nonzero pair $P,Q$ satisfies the remaining
conditions. They are homogeneous linear equations with integer coefficients. A
nonzero real solution implies a nonzero rational one by elimination. Clear
denominators and divide out any common powers of two. At least one coefficient
is now odd. Thus ruling out nonzero solutions modulo two suffices.

The [calculation](pade.cpp) works with polynomial coefficients modulo two. Begin
with the two rows $(x^m,0)$ and $(F,1)$. Repeatedly cancel the leading term in
the higher-degree first column by subtracting a shifted copy of the other row.
Stop as soon as one first-column degree falls below $m/2$. Label the rows
$(A,B)$ and $(C,D)$ so $\deg A=t\ge m/2$ and $\deg C<m/2$.

Three facts follow from these operations.

1. $A\equiv BF$ and $C\equiv DF$ modulo $x^m$.
2. The determinant is $x^m$.
3. Both $B$ and $D$ have degree at most $m-t$. To see this, the two cross
   products $AD$ and $CB$ each have degree at most $m$ at every step. For
   example, replacing $C$ by $C-x^s A$ also replaces $D$ by $D-x^s B$, where
   $s=\deg C-\deg A$. The extra term in $AD$ has degree $\deg C+\deg B\le m$.
   The same bound holds for the extra term in $CB$. Immediately before the last
   cancellation, both first-column degrees were at least $t$. After the
   cancellation, $B$ is unchanged and $AD$ still has degree at most $m$.

If $r<m-t$, then $AQ-BP$ and $CQ-DP$ are divisible by $x^m$ by fact 1. Both have
degree below $m$ by fact 3 and $t\ge m/2$. They vanish, so fact 2 forces
$P=Q=0$. Thus $r\ge m-t$. The [two values of $t$](pade.csv) were 9,359,010 and
9,359,011 for $m=18,718,020$.

The code batches cancellations using the high 128 coefficients of each
polynomial, accumulating a two-by-two matrix of polynomial multipliers that fit
in 64 bits. It checks the result against single cancellations on small random
inputs before processing the long lists.

## Polynomial coefficients and nonlinear terms

We also tried
[guessing polynomial recurrences](https://arxiv.org/abs/2202.07966) of the form

$$
b(i)+\sum_{j=0}^r p_j(i)a_{i+j}=0,
$$

where every polynomial has degree at most $d$. Each position gives one linear
equation in $(r+2)(d+1)$ unknowns. The [search](search.cpp) takes twice that
many windows spaced across the list and computes the matrix rank modulo 65,521.
Full column rank proves impossibility even over the reals, since a nonzero minor
modulo this prime is a nonzero integer.

All the following $(r,d)$ choices had full rank on both lists. Each test also
excludes smaller orders and degrees within its two limits.

| Order  | 1,022 | 510 | 254 | 126 | 62 | 30 |  14 |   6 |   2 |
| ------ | ----: | --: | --: | --: | -: | -: | --: | --: | --: |
| Degree |     1 |   3 |   7 |  15 | 31 | 63 | 127 | 255 | 511 |

Another test included all monomials of degree at most two in 62 consecutive
ranks with constant coefficients. All 2,016 columns were independent. This rules
out even an implicit quadratic equation of that form. The [results](results.csv)
give the ranks for all tests.

### Recovering hidden rules

We gave the same elimination routine two lists of integers with no description
of how they were produced. For these controls we searched homogeneous rules with
$r$ from 1 to 64 and $d$ from 0 to 1. We took a one-dimensional solution space
modulo 65,521, tried small multiples to obtain signed integer coefficients, and
regenerated every entry after the initial $r$ by exact integer arithmetic.

- A million ranks generated by adding one to the sum of $(i\bmod p)\bmod 6$ for
  $p=11,13,17$ had period 2,431. The search recovered a recurrence of order 39.
  The 39 starting ranks fit in 20 bytes and the 40 coefficients in 40 signed
  bytes. These are parameter sizes only. The original formula is shorter.
- The first 30 central binomial coefficients gave $(i+1)a_{i+1}=(4i+2)a_i$ with
  $a_0=1$.

## Reproduction

From the repository root, prepare the [inputs](../#input-files). The polynomial
calculation uses AVX-512 and VPCLMULQDQ. We used GCC on a Ryzen 9 9950X. Both
programs are single-threaded.

```sh
d=ai/inference/experiments/functional/recurrences
out=$(mktemp -d)
g++ -std=c++20 -O3 -march=native "$d/search.cpp" -o "$out/search"
g++ -std=c++20 -O3 -march=native "$d/pade.cpp" -o "$out/pade"
prlimit --as=850000000 -- "$out/search" "$out/memory.csv" tmp/word-ranks/ranks.bin tmp/semantic-ranks/ranks.bin > "$out/results.csv"
prlimit --as=850000000 -- "$out/pade" tmp/word-ranks/ranks.bin tmp/semantic-ranks/ranks.bin > "$out/pade.csv"
for f in results memory pade; do diff "$d/$f.csv" "$out/$f.csv"; done
```
