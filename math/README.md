# The Requirements of a Mathematical Problem

[Read the paper](the_requirements_of_a_mathematical_problem.md) ·
[PDF](the_requirements_of_a_mathematical_problem.pdf) ·
[TeX](the_requirements_of_a_mathematical_problem.tex) ·
[Lean proofs](lean/README.md)

If we forget which of three individuals was selected, can we still meet the
goal? One final arrangement can satisfy any two of the requests. No arrangement
within the limits satisfies all three.

![A result for X1 or X2. X1 now favors A and the new individual H marks the midpoint between B and X2.](figures/two_cases.svg)

[How much do we have to remember?](the_requirements_of_a_mathematical_problem.md#4-how-much-can-we-forget)
For this family, if we can retain $k$ distinct states, change at most $d$ of the
specified answers and add at most $c$ individuals, the exact condition for $n$
possible requests is $n\leq k(d+c)$.

[What does GCD require?](the_requirements_of_a_mathematical_problem.md#6-what-does-gcd-require)
If the first number disappears before we learn whether the second number will be
6 or 10, eight states suffice for every positive first number. Seven cannot
work, however much computation we allow.

The paper begins with [Space From Reason Alone](../space/README.md). It
separates what the goal requires from the work of
[finding a result](../complexity/algorithm/the_cost_of_an_algorithm.md).

## Research note

[Can We Count Before We Have Space?](counting.md) compares two ways of telling
whether creation histories agree. We can pair the individuals left at the end,
or we can ask what a finite register could have learned along the way.
