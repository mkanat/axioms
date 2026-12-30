# Finding periodic rules in the remaining errors

This search was developed after seeing how the three sparse cases in the
[blind experiment](../) were made. We gave it a family of possible rules. It
received no periods, coefficients or exception positions. It found a 14-byte
description of each 147,274-byte input without any remaining errors.

## Recovering rules

Work with ranks minus one, numbered from 0 to 15. Write $a<b$ for the Entity
numbers. For example, in u120 the search found the following rules.

1. Use $b-a$, taking the remainder on division by 16.
2. Wherever $13a+b$ is divisible by 19, replace the value with the remainder of
   $a+b$ on division by 16.
3. Wherever $3a+b$ is divisible by 193, replace the value with 11.

The last applicable rule wins. The second rule is equivalent to the generator's
test that $a+3b$ is divisible by 19, since multiplying by 13 gives $13a+39b$ and
$39b$ differs from $b$ by a multiple of 19.

The [search](search.cpp) works as follows.

1. Choose the most accurate prediction among the 16 constants, sum, gap, bitwise
   exclusive OR and product, each reduced to four bits.
2. Within each row measure the gaps between successive wrong predictions. Keep
   the eight most frequent periods from 2 to 255. An overlap or an accidental
   correct prediction can hide some of the repetitions.
3. For each period $m$ and each slope $t$ from 0 to $m-1$, find the most
   frequent remainder $c$ of $ta+b$ on division by $m$ among the current errors.
   This proposes a set of pairs to receive a new rule.
4. Test all 20 functions on the **whole set**. Subtract the number of previously
   correct pairs that the change would spoil from the number of errors it would
   fix. Keep the largest net gain.
5. Repeat up to six times. Stop if fewer than two errors would be saved, if
   fewer than four errors remain or if over a fifth of the list is wrong. The
   last two limits reduce search work. Save any remaining errors.

## Costs and limits

The six-byte header gives the format, Entity count, initial function and rule
count. Each rule uses four bytes for its function, period, slope and remainder.
Each leftover correction uses four bytes for the position and value. Lookup can
try the rules in reverse order after checking for a stored correction. The
program decodes the entire description and compares each rank.

We also generated 30 additional lists with randomized periods, slopes,
remainders and functions in the same family. In [26 of 30 trials](results.csv)
the final rule left no errors. In four it still needed 43 to 178 corrections.
This greedy search can overlook a useful rule if another rule masks its matches.
Recovering the list exactly does not identify a unique generator.

In the CSV the first integer under rules names the starting function. In each
following group the four integers give the function, period, slope and
remainder. Function numbers 0 through 15 are constants, then come sum, gap,
exclusive OR and product in order. The single column uses the same explicit
correction format. The chosen size also allows the original packed input. This
diagnostic format favors sparse errors and is inefficient on dense ones.

## Reproduction

Prepare [the 24 inputs](../) first, then from the repository root run

```sh
d=ai/inference/experiments/functional/multiple/periodic
out=$(mktemp -d)
g++ -std=c++20 -march=native -O3 "$d/search.cpp" -o "$out/search"
"$out/search" tmp/fc-multi/blind/*.bin > "$out/results.csv"
diff "$d/results.csv" "$out/results.csv"
```
