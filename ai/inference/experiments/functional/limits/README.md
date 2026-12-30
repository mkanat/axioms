# Limits of exact polynomial and matrix formulas

Take the 18,718,021 ranks in each of the
[graph](../../algorithms/compiler/functions/) and
[word vector](../../algorithms/compiler/functions/semantic/) completions. Keep
the original word IDs, the order of pairs and the exact integer values. What
kinds of formulas could reproduce them?

| Necessary quantity                                                                        |      Graph | Word vectors |
| ----------------------------------------------------------------------------------------- | ---------: | -----------: |
| Degree of a polynomial in the list index                                                  | 18,718,020 |   18,718,020 |
| Nonconstant terms in its expansion, at least                                              | 15,046,601 |   12,523,828 |
| Coordinates in a symmetric dot product returning ranks directly, at least                 |      2,587 |        3,059 |
| Coordinates if the smaller ID always comes first and the two factors can differ, at least |      1,721 |        3,057 |

All four bounds apply to real coefficients. The first two concern the position
in a list. The last two concern the two Entity IDs. A formula with a threshold,
an explicit correction or an auxiliary unknown can behave quite differently.

## Degree

Let $m=18{,}718{,}020$ and write $r_0,\ldots,r_m$ for the list. Suppose
$P(i)=r_i$. Replacing $P(x)$ by $P(x+1)-P(x)$ drops the degree by one until we
reach a constant. A further difference gives zero. So any polynomial of degree
below $m$ must have

$$
\sum_{i=0}^m (-1)^{m-i}\binom{m}{i}r_i=0.
$$

This is the result of taking $m$ differences and evaluating at zero. All the
values in this sum are integers, even if the coefficients of $P$ are real. We
only need to show that the sum is odd.

For example, if $m=5$, the binomial coefficients are 1, 5, 10, 10, 5, 1. Only
positions 0, 1, 4 and 5 count toward parity. Those are the sums of subsets of
the powers of two in $5=4+1$.

The same shortcut works for any $m$. Modulo two, squaring $1+x$ gives $1+x^2$.
Repeated squaring shows that $(1+x)^{2^k}$ gives $1+x^{2^k}$. Multiplying these
factors for the set bits of $m$ gives $(1+x)^m$. Each subset contributes a
distinct power of $x$. Its exponent gives an index whose binomial coefficient is
odd.

Our $m$ has 12 set bits, so the [check](check.py) visits just 4,096 positions.
**Both sums are odd.** Therefore the degree must be at least $m$. Interpolation
on $m+1$ distinct indices attains this degree.

## Number of terms

A high degree alone could come from one term. We can also count how often the
derivative must vanish. Let $d_i=r_{i+1}-r_i$. The mean value theorem gives a
point in each open unit interval $(i,i+1)$ where $P'$ takes the value $d_i$.

- Each zero step gives a distinct positive root of $P'$.
- Each consecutive pair of steps with strictly opposite signs gives another root
  between the two sample points. The open intervals between consecutive samples
  are disjoint and contain none of the samples themselves.

| Observation      |      Graph | Word vectors |
| ---------------- | ---------: | -----------: |
| Zero steps       | 10,718,761 |    3,905,695 |
| Strict reversals |  4,327,839 |    8,618,132 |

If the expansion of $P$ in powers of $x$ has $s$ nonconstant terms, $P'$ has $s$
terms. A nonzero polynomial with $s$ terms has at most $s-1$ distinct positive
roots. To see this, divide by the lowest power of $x$. This preserves every
positive root and produces a constant term. Differentiating now leaves $s-1$
terms and, by Rolle's theorem, at least one root between each two positive
roots. Repeat down to one term, which has no positive roots.

Thus $s$ is at least one plus the sum of the two rows. These counts concern
expanded monomials. A factored expression or a program can generate many terms
in a few steps.

## Direct matrix factorizations

Form the symmetric table $A$ of ranks. Suppose we can write

$$
A_{ab}=\sum_{j=1}^k u_j(a)v_j(b)
$$

for every distinct $a,b$. Every rectangular block with disjoint row and column
IDs has ordinary matrix rank at most $k$. We can ignore the diagonal entirely.
To get a lower bound, reduce a block modulo two and count its independent rows
by binary elimination. If the count is $t$, some $t$ by $t$ minor has odd
determinant. The same determinant is nonzero over the reals.

Odd IDs as rows and even IDs as columns give a 3,059 by 3,060 block. Its binary
ranks are 2,587 and 3,059. If a decoder sorts the inputs first and uses
different factors on the two sides, the formula need only hold for $a<b$. We
then take rows 0 through 3,058 and columns 3,059 through 6,118. These blocks
have binary ranks 1,721 and 3,057.

The
[word vector function](../../algorithms/compiler/functions/semantic/reader.py)
uses only 384 coordinates. Its dot product produces a score. Thresholds turn
that score into a rank, and some pairs have corrections. Neither operation is
required to preserve matrix rank. The bounds above leave that function and the
[implicit polynomial equation](../../algorithms/compiler/functions/#a-single-diophantine-equation)
for the graph completion available.

## Reproduction

Generate the two linked lists in their default directories under `tmp`. The
script checks both file digests and runs small examples before reporting the
counts. It uses only the Python standard library.

```sh
taskset -c 13 prlimit --as=536870912 -- python3 ai/inference/experiments/functional/limits/check.py
```
