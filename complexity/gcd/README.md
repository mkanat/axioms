# Greatest common divisor

Start with three fixed points A, X and B on a line. How much work must the
Observer do to produce a segment that measures both arms exactly and is as long
as possible?

## The Computational Complexity of GCD

[Read the synthesis](the_computational_complexity_of_gcd.md) ·
[PDF](the_computational_complexity_of_gcd.pdf) ·
[TeX](the_computational_complexity_of_gcd.tex)

Two extra points suffice for logarithmic work through any chosen cutoff. Why can
keeping more points make the calculation faster? The synthesis brings the lower
bounds, constructions and experiments together and explains where each
conclusion applies.

## The Cost of Finding the Greatest Common Divisor

[Read the original paper](the_cost_of_finding_the_gcd.md) ·
[PDF](the_cost_of_finding_the_gcd.pdf) · [TeX](the_cost_of_finding_the_gcd.tex)
· [Lean checks](lean/README.md)

The original paper develops the model and the proofs, including how to
[construct the input](the_cost_of_finding_the_gcd.md#8-constructing-the-input),
[verify an answer](the_cost_of_finding_the_gcd.md#9-verifying-the-gcd) and
[decide whether one algorithm can meet a set of budgets](the_cost_of_finding_the_gcd.md#1012-what-is-the-exact-test-when-we-allow-all-three-actions).

## GCD by Linear Comparisons

[Read the paper](gcd_by_linear_comparisons.md) ·
[PDF](gcd_by_linear_comparisons.pdf) · [TeX](gcd_by_linear_comparisons.tex) ·
[Lean proofs](lean/README.md#gcd-by-linear-comparisons)

Computing the GCD of two positive integers of at most $b$ bits each takes
between $2b-2$ and $2b$ binary affine comparisons in the worst case for
$b\geq4$. The paper relates that cost to the number of parallel rounds and the
space needed to store an explicit decision tree.

## Further reading and experiments

- [Eleven papers on GCD](papers/README.md) give the individual constructions,
  lower bounds and cost comparisons, with links to their Lean checks.
- [Search for an algorithm](search/README.md) under limits on reads, imposed
  decisions and creations, or compare procedures at different prices.
- [Inspect the saved algorithms and results](search/results/README.md) to see
  which minima are proved and which costs are achieved upper bounds.
