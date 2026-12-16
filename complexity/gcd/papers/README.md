# GCD papers

[The Computational Complexity of GCD](../the_computational_complexity_of_gcd.md)
brings the results together. See the [GCD index](../README.md) for the papers,
downloads and solver.

[The Cost of Finding the Greatest Common Divisor](../the_cost_of_finding_the_gcd.md)
introduces the task, the permitted operations and the three costs. The following
papers study the algorithms and bounds in more detail.

## How much memory does GCD need?

1. [Two helpers suffice for every GCD cutoff](two_helpers.md) establishes the
   minimum number of creations.
2. [Logarithmic GCD work with two helpers](dyadic.md) shows how to keep work
   logarithmic at that minimum.
3. [The exact read minimum for affine GCD procedures](median.md) shows how to
   minimize reads and creations together.
4. [What does it cost to save the last few helpers?](two_helper_bound.md) proves
   that two helpers eventually cost more total work in the affine class.

## Which algorithm should we use?

- [Can six operations suffice through size five?](six.md) establishes the exact
  minimum at a small cutoff, including placements that can leave the line.
- [What changes as the GCD cutoff grows?](trends.md) compares sixteen procedures
  through N = 16,384.
- [Which GCD should we run on 64-bit integers?](native.md) compares native
  implementations on different input populations.

## What makes doubling and bisection expensive?

1. [Finding the GCD by doubling and bisection](bisection.md) gives the
   four-helper and five-helper procedures.
2. [How far can we calculate the cost of bisection?](reverse.md) finds the worst
   cases through N = 2^128 by working backward.
3. [Which inputs cost the most as the GCD cutoff grows?](growth.md) proves the
   leading costs of reads, imposed decisions and total work.
4. [Five worst-case patterns for every GCD bisection price](prices.md)
   determines which inputs dominate as the relative prices change.

## Reproducing the results

Run the commands in these papers from
[the solver directory](../search/README.md). It contains the source code, Lean
proofs, tests and [saved results](../search/results/README.md).
