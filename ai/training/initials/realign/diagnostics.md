# After the main scores

These checks were specified **after** reading the primary results and exploring
the concentration of the training cycle by abbreviation. The test articles and
consensus readings have been used. These diagnostics decompose the outcome. They
do not supply additional independent tests or choose a preferred rule.

## Are the two phases two stable answers?

Write `A` and `B` for all ambiguous assignments in article portions 0 and 1, and
2 and 3 respectively. With each side's original evidence and marks fixed, the
simultaneous update has the form

```text
A_next = f(B)
B_next = g(A)
```

If passes 7 and 8 repeat in a cycle, then `A7 = f(B8)` and `B8 = g(A7)`.
Consequently **(A7, B8)** is a fixed point. Likewise **(A8, B7)** is another.
Updating one side immediately after the other would reach one of these two
answers. Neither the fact that an answer can persist nor the number of passes
certifies which is correct. This claim requires the two independent update
functions. It need not apply if both sides revise shared marks between passes.

Replay each pair and test all assignments. Count how many positions, starts,
pages and short forms differ. Show the most repeated changed short form and
compare its supporting counts in each half at each stage. Measure changes
between these fixed alternatives on the agreed word readings and independent
Reverse starts. Show what happens to the original known-form and open pair
outputs when the only change is the mixed assignment. Keep all other marks and
triggers as in the main study.

## How much does seeing the initials help?

The main position reader sees `L ( S )` and has to assign the letters. The
writer sees only the preceding words and the opening mark. Compare each writer's
proposed bit string directly to the agreed word indices. Keep all 2,375 definite
consensus readings, including words outside the allowed projection. Also compare
spelling success, successes from a different set of words, and the mask and
spelling of the actual checked pair projections. A literal continuation has no
projection to examine. Keep it separate.

Inspect the exact changes in the 406,365 open responses and the extent to which
they came from changed switching decisions. On natural `S (` openings, report
how often the complete response and first two tokens remain correct when a
reverse expansion is substituted for the existing short-prefix literal fallback
only where no 2–10-token direct phrase is available. Preserve both gains and
losses to the original writer on this subset. The first check of broad `S (`
expansion added full completions where its own benchmark abstained. That does
not imply an advantage over the original first-token writer, which can continue
differently.

## Do small omission lists suffice?

As an extra control compare the word readings against avoiding the two and four
most omitted lowercase spellings in the unique training paths and avoiding all
lowercase marked words. Use the same vote and nearest tie rule as Keep. These
controls use the [previous study's comparisons](../plan.md). Report the actual
spellings and paired gains and losses against single. Do not search list sizes
or change the writer.
