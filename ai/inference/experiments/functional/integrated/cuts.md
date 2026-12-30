# Choosing where to divide a list of ranks

Suppose we number 1,024 Entities from 0 to 1,023. For each pair of numbers
$a < b$, the value we want to store is the rank minus one, between 0 and 15.
Suppose that value is the last four bits of $a+b$ when $b < 512$, and the last
four bits of $b-a$ otherwise.

One way to describe the whole list is to store the test $b < 512$ and the two
formulas. To retrieve a value, we apply the test to the pair and use the formula
on the selected side. If some values differ from the prediction, we also store
enough information to correct them.

The [split search](cuts.hpp) tries to find a useful test given a sample of pairs
and a list of [candidate formulas](functions.md). The [encoder](search.cpp) then
fits each side separately and compares the resulting file sizes.

## Candidate tests

The test above divides the list at a particular Entity number. If the two groups
of Entities are interleaved, a test on the original numbers may be less useful.
The encoder can also assign labels to the Entities. Write $x$ for the label of
$a$ and $y$ for the label of $b$. Labels can coincide, and $x$ can exceed $y$.
For instance, the test $|x-y| < 1$ selects all pairs whose labels agree.

A test takes one quantity from the table, optionally transforms it, and selects
pairs for which the result is strictly less than a threshold.

| First byte | Quantity                                                |
| ---------- | ------------------------------------------------------- |
| 0, 1       | $a$, $b$                                                |
| 2, 3, 4    | Difference $b-a$, sum, or bitwise XOR of $a$ and $b$    |
| 5, 6       | $x$, $y$                                                |
| 7, 8, 9    | Absolute difference, sum, or bitwise XOR of $x$ and $y$ |
| 10, 11     | Smaller or larger of $x$ and $y$                        |

The second byte specifies the transformation. A zero leaves the quantity
unchanged. Values from 1 through 16 select a single bit, with 1 selecting the
least significant bit. The value $32+m$ takes the remainder on division by $m$.
The search tries divisors 3, 4, 5, 7, 8 and 16. It skips transformations for the
last two quantities and skips label tests when both labels match the original
numbers throughout the initial sample.

The last two bytes give the threshold, low byte first. For example, the bytes
`1 0 0 2` encode $b < 512$. The tree also records one byte for the node type and
one for the test length.

## Estimating the savings

1. Take up to 4,096 pairs from the beginning of the randomized sample. For each
   formula, subtract its prediction from the stored value modulo 16. The result
   is the correction. Start with the constant zero formula and keep up to 12
   formulas in total. If two sequences of corrections differ only by a constant
   modulo 16, keep the cheaper of the two. Adding a constant merely rearranges
   the correction frequencies.
2. Group the pairs by the quantity under test, after transformation. For each
   candidate formula, count the occurrences of each of the 16 corrections in
   each group. Move one group at a time across the threshold, updating the
   counts on both sides. Skip thresholds that leave too few pairs on either
   side. The minimum is the sample size divided by 12 and rounded down, with a
   lower limit of 4 and an upper limit of 40.
3. On each side, estimate the number of bits needed to store a formula and its
   corrections. For $n$ pairs, a formula of $d$ bytes and counts $c_j$ for the
   corrections, the estimate is

   $$
   8d + n\log_2 n - \sum_{j:c_j>0} c_j\log_2 c_j.
   $$

   If all corrections are the same, only the formula contributes to the
   estimate. If all 16 corrections are equally common, the estimate adds four
   bits per pair. The estimate omits the cost of recording the correction
   frequencies or a constant correction.
4. Choose the least expensive formula independently on each side. Add the two
   estimates and keep the test with the lowest total. Require a saving of at
   least 32 bits for the four bytes of the test. Compare against the cheaper of
   four bits per pair and the best single formula with corrections.
5. If the winning test uses an untransformed quantity and more samples are
   available, repeat the threshold search for that quantity on the whole sample
   of up to 98,304 pairs. Use only the two winning formulas and require the same
   minimum saving. This gives a more precise estimate of the boundary when few
   sampled pairs were near it.

This procedure proposes at most one test. It can miss a small group absent from
the sample or a division that saves space only after a second division. The
encoder applies the proposed test to every pair in the region, searches again on
each side, and counts the actual bytes including the tree, formulas and
corrections. It keeps the smaller representation. A poor estimate can cost space
relative to another possible division, but every retained representation must
reproduce the original list exactly.
