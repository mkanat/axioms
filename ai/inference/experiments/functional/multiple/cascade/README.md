# Fitting a sequence of functions to the remaining errors

Where two functions return the same integer, either can supply it. We can use
that freedom to shorten the rule that chooses between them.

On the blind input **u112**, one function with corrections took 2,352 bytes. Two
functions with instructions to switch only on the first function's errors took
509 bytes. Allowing switches even when both functions agree reduced the entire
description to **34 bytes**. The improvement was unusual. Adding functions
helped on seven of 24 blind inputs and only one of the original 17.

## The recovered rule

Number the Entities from zero. For a pair $a<b$, look at the sixth binary digit
from the right in each number. If the digits agree, take $b-a$. Otherwise take
$b+a$. Divide by 16, keep the remainder and add one. This gives the exact rank
for all 294,528 pairs of the 768 Entities in u112.

For example, let $a=8$ and $b=32$. Their sixth digits differ. The two
expressions give 24 and 40, both with remainder 8. Either answer gives rank 9.
If we only record a switch when subtraction fails, our switch pattern contains a
hole here. The same problem occurs wherever $a$ is a multiple of eight, because
the expressions differ by $2a$.

The [program](cascade.cpp) found the two expressions from the ranks. It found
the digit test by fitting a table to the remainder of the exclusive OR of the
two numbers divided by 64. Its first 32 bits were zero and its last 32 bits were
one. It needed no exceptions. The file contains a nine-byte header, two
five-byte expressions, a 14-byte switch and a one-byte instruction that no
corrections remain.

## Fitting and combining the functions

1. Start with all pairs. Fit a function to the original integers, here stored as
   the rank minus one. Remove the pairs where it succeeds.
2. On the remaining pairs, fit a second function to the required integers. Try
   replacing the preceding prediction wherever the new one is correct and the
   preceding one is wrong. Keep these decisions as a bit per pair, called a
   selector. Repeat on the remaining errors, up to five functions.
3. For each selector, try storing the bits directly and predicting them from a
   repeating pattern. Try periods 2 through 64 on the Entity numbers, list
   position, sum, gap, product, exclusive OR, count of differing bits or total
   count of set bits. Fit each bit by majority vote over a sample of 8,192
   pairs. Charge a penalty of one sample error per complete byte of pattern.
   Test the best pattern on the whole list and store all required bit flips.
4. Also try the same search leaving a bit free when the old and new predictions
   agree. A free bit can take the preceding bit's value to lengthen a run, or
   take whatever the selected pattern predicts.
5. For promising combinations of at least three functions, work backward from
   the last switch. Once we know a later switch will replace an entry, all
   earlier switches at that entry are free. This applies even when the earlier
   predictions differ. Try this when fewer than a tenth of the pairs remain
   wrong or the forward method improves on the single-function candidate so far.
6. For each prefix, store its remaining errors. Try both a four-bit difference
   modulo 16 at every position and a bitmap followed by the four-bit required
   values for marked positions. Keep the smallest complete archive. Decode and
   compare every rank.

The choice of functions is greedy. Fitting uses at most 8,192 remaining pairs,
sampled with a fixed seed. The score estimates the number of correct predictions
minus twice the number of bytes in the proposed function. A byte could otherwise
hold two literal ranks. We retain intermediate functions even when they do not
immediately save space. Actual serialized sizes decide which prefix wins.

The small expressions choose a feature of the pair, optionally discard low bits,
then multiply, add and keep the low four bits. We also try tables indexed by the
low four or five bits of each Entity number, or by two four-bit labels from the
Entities' scaled average ranks. We compute these labels once on the full list.
We fit a table on alternate sampled pairs and test it on the rest. A table must
clear an extra margin of one percent of the remaining pairs before considering
its storage cost. We refit a winning table on all remaining pairs. Storing a
second table with the same labels pays for the labels again.

## Controls

We [generated four lists](controls.csv) of 1,178,880 entries each. The first
three share three possible functions. Start with $b-a$. Replace it with $ab$ if
$a+b$ is divisible by seven. Then replace the result by the number of differing
bits of $a$ and $b$ if the pair's zero-based position is divisible by 23. Keep
the low four bits.

For example, for $(0,70)$ at position 69 both conditions hold. Subtraction gives
6, multiplication gives 0 and the bit count is 3. Whatever we do at the
multiplication step, the last step will replace it with 3. Keeping the
multiplication switch on lets the rule for divisibility by seven apply without
an exception.

| Input                                                                            | Single function or direct | Switch only on errors | Allow free switches |
| -------------------------------------------------------------------------------- | ------------------------: | --------------------: | ------------------: |
| Two periodic switches                                                            |                    68,012 |                29,679 |                  41 |
| Also add one modulo 16 with probability 1/1,000                                  |                    73,033 |                33,034 |               3,071 |
| Replace the switches with independent random decisions of the same probabilities |                   195,518 |               135,557 |             135,557 |
| Uniform random entries                                                           |                   589,450 |               589,450 |             589,450 |

All costs are bytes. The first and third rows recovered the same three functions
without any remaining rank errors. Their selectors alone took 16 and 135,532
bytes respectively. A formula for the exceptions is most useful when we can also
describe where it applies.

These controls were constructed from available operations and used in
development. We froze the search before running the blind inputs.

## Other results

On the [17 earlier inputs](panel.csv), only the hierarchy completion benefited
from multiple functions. Two tables of predictions from average ranks reduced
the archive from 631,262 to 549,195 bytes, including 91,290 bytes of selectors.
The [earlier grouping method](../../classes/) did better at 144,148 bytes. The
graph and word-vector completions both kept one table.

On the [24 blind inputs](blind.csv), allowing multiple functions reduced total
storage from 1,163,413 to 1,148,388 bytes. Free switches helped on u111, u112
and u121. The other 21 inputs tied the method that switches only on errors. All
comparisons include the same fallback candidates. A tie can mean both methods
kept a literal or directly compressed list.

## Counting bytes and reproducing the tests

The CSV columns report cumulative choices. `direct` allows the original packed
list or its packed payload compressed directly. `single` also allows each
function we discovered used alone with corrections. `strict` adds arbitrary
prefixes with switches only on new successes. `final` also permits free
switches. These costs compare only the functions tried. Other programs can find
better single formulas.

For a selected cascade, `formulas`, `selectors` and `tail` plus nine header
bytes give `final`. The header contains a format tag, the Entity count and the
number of functions. Each selector stores a feature byte, period byte, any
pattern bits rounded up to whole bytes and a bitmap of flips. Each bitmap or
stream of four-bit values uses a four-byte length with a compression flag and
the shorter of raw or Zstandard level 1 data. An empty selector correction
stream uses just the length. The final corrections start with a one-byte mode.
The packed fallback uses its original ten-byte header. Code is shared across
inputs. These are sequential archives, with no random access index.

In `programs`, an expression such as `1x5s0+0` gives the multiplier, feature
number, number of discarded bits and addition. The [source](cascade.cpp) defines
the numbers in `feature`. Terms 5, 6 and 8 are the gap, product and count of
differing bits. `grid14`, `grid15` and `means` denote the tables indexed by
five-bit residues, four-bit residues and average-rank labels.

Prepare the [earlier inputs](../../panel/) and [blind inputs](../). Run from the
repository root with GCC 16.2, C++20 and Zstandard 1.6.0. The executable also
accepts individual four-bit SR01 files with a declared capacity of 16 and 32 to
8,192 Entities. The decoder checks its own in-memory archives and assumes
well-formed input.

```sh
d=ai/inference/experiments/functional/multiple/cascade
out=$(mktemp -d)
export LC_ALL=C
g++ -std=c++20 -O3 -march=native -Wall -Wextra "$d/cascade.cpp" -lzstd -o "$out/test"
"$out/test" > "$out/controls.csv"
"$out/test" tmp/fc-panel/*.bin tmp/word-ranks/ranks.bin tmp/semantic-ranks/ranks.bin > "$out/panel.csv"
"$out/test" tmp/fc-multi/blind/*.bin > "$out/blind.csv"
for list in controls panel blind; do
    diff "$d/$list.csv" "$out/$list.csv"
done
```
