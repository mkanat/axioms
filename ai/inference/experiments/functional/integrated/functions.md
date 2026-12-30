# Fitting functions within a region

[functions.hpp](functions.hpp) fits a function of a pair of Entity numbers or
their assigned labels. A region can contain any subset of the pairs. Each target
value is the rank minus one, from 0 through 15. This experiment uses four bits
per value.

## Formula representation

The first byte contains a constant. Each following pair of bytes contains a
feature number and its coefficient. Multiply each feature by its coefficient,
add the products to the constant, and take the remainder modulo 16. For example,
`03 02 01 10 0f` in hexadecimal represents
`(3 + abs(a - b) - (popcount(a) mod 4)) mod 16`. Here `popcount` counts the set
bits and the coefficient 15 acts as subtraction modulo 16.

Let `a` and `b` be the original Entity numbers in increasing order. Feature
numbers 128 to 255 use the assigned labels in the same order, even when the
first label is larger. Subtract 128 to look up a label feature in this table,
except for the three operations listed below it. Write `d` for the absolute gap
and `u(t)` for `t(t-1)/2`. Within each row the operations appear in increasing
feature number order.

| Decimal numbers | Features                                                                      |
| --------------- | ----------------------------------------------------------------------------- |
| 0–5             | a, b, d, sum, bitwise XOR, product                                            |
| 6–9             | bitwise AND, bitwise OR, set bit count of XOR, bit width of XOR               |
| 10–14           | u(a), u(b), u(a) times b, a times u(b), u(a) times u(b)                       |
| 15–17           | sum of set bit counts, set bit count of a modulo 4, same for b                |
| 18–21           | maximum, minimum, set bit count of a, same for b                              |
| 22–25           | a modulo 2, b modulo 2, a modulo 4, b modulo 4                                |
| 26–28           | d capped at 15, set bit count of d, sum capped at 15                          |
| 29–31           | bit width of d, d modulo 15, XOR capped at 15                                 |
| 32–127          | twelve groups of eight operations with right shifts from one to twelve places |

For each shift, the eight operations are the shifted gap, shifted sum, sum of
the shifted inputs, shifted XOR, set bit count of the shifted XOR, shifted gap
capped at 15, and the low bit of each shifted input in order.

For label features 157–159, each label provides two four-bit numbers and a group
number in the remaining high bits. Let L be the sum of the two low numbers
modulo 16 and H be the absolute gap between the two numbers in bits 4–7. Feature
157 returns H. Feature 158 returns L within a group and H between groups.
Feature 159 returns the smaller of L and H.

## Candidate selection

1. Take up to 1,024 evenly spaced entries from the supplied sample. If all their
   target values agree, return just that constant. Otherwise retain the three
   most frequent values, or fewer if fewer occur. Skip the label features if
   every sampled label equals its original Entity number.
2. Evaluate each feature that varies on the sample. Try coefficient one and also
   coefficients 2 through 15 for features 0–5 and 128–133. For each trial use
   the most frequent difference between target and prediction modulo 16 as the
   constant. Keep the best trial per feature.
3. Search both slopes of a linear function together, trying all pairs of nonzero
   coefficients for the two original numbers and separately for the two labels.
   A slope can be difficult to find on its own when the other term varies
   widely.
4. From each supplied three-by-three grid of consecutive Entity numbers, take
   first and second finite differences in both directions. This fits products of
   the basis functions 1, t and u(t) on the two axes. Keep formulas with at
   least two terms beyond the constant. When more than three different such
   formulas occur, require the same formula on at least two grids.
5. For steps 3 and 4 require exact matches on at least a twelfth of the sample.
   Keep the best linear function for each coordinate system and retain the best
   two candidates overall from these steps.
6. Add the best five single-feature predictions from step 2, skipping
   repetitions. When enabled, fit corrections to the best two of those
   predictions. Fill unused slots up to twelve with single-feature rules having
   the most exact matches. Return the candidates in score order, removing
   duplicate predictions on the sample.

The score estimates bits by adding the actual formula length in bits to the
sample size times the empirical entropy of the errors modulo 16. Smaller scores
are preferred. A constant shift permutes the error counts and leaves the entropy
unchanged. Choosing the most frequent shift increases the number of zero errors.
[search.cpp](search.cpp) compares complete encoded files for the shortlisted
choices. The sample score can miss a function that would give a smaller file.

## Fitting corrections

Subtract the current prediction from every sampled target modulo 16, including
pairs predicted correctly. Fit one more feature with coefficient one or 15 and a
new constant shift to this entire list of errors. Pick the lowest score and stop
unless it improves the previous score after charging two bytes for the new term.
Fold the shift into the existing constant, append the term and repeat for up to
three additions. Retain the final formula from each successful search. Errors
left after this step still need to be encoded exactly.
