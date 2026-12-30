# Predicting graph links and corrections together

On the [graph completion](../../../algorithms/compiler/functions/), we
reproduced all 18,718,021 integers from **20,859 bytes**. The original graph
archive took 37,588 bytes. Both have exactly the same graph and the same 16,578
corrections to its shortest paths. The saving comes from predicting which pairs
need records and what those records contain.

## Two kinds of functions

The first function computes a rank. Connect the 11,623 pairs with rank 1. For
each pair return the shortest path length capped at 16, using 16 when there is
no path. Replace any disagreement with the observed rank. The [program](mix.cpp)
extracts this information from the list alone.

The other functions predict the data needed by that first function. Use zero to
mean that a pair needs no record, 1 to mean a link and any larger value to mean
a correction. Both links and corrections count as contacts. The table of
contacts is much sparser than the rank list.

Take each Entity $j$ in numerical order. Read its pairs with $j-1,j-2,\ldots,0$.
For a pair with $i$, ask whether it has a record. If so, ask whether that record
has value 1, then 2, and so on until the value is determined. The predictors use
only answers already decoded.

- **Gaps.** Use $j-i$, the gap from the previous record in this row, the number
  of records so far and the previous record's value.
- **History.** How many contacts did $i$ have before this row? How recently did
  it appear, and what was its last recorded value?
- **Neighbors.** Consider the contacts of $j$ already found in this row. Count
  how many are connected to $i$ through one or two earlier records. For two
  steps count all such walks. Include earlier values on these walks.
- **Shared contacts.** Among earlier Entities with a record for $i$, find one
  sharing the most contacts with the current row so far. Use that overlap, the
  record value and how recently this Entity appeared. Also track how many
  records are links.

For example, rows 5,500 through 5,503 each contain the same four records with
earlier Entities. They have a link to 3,714 and corrections to rank 2 with 912,
1,204 and 2,251. As soon as a row begins to repeat this group, the link helps
predict the corrections. Separate streams lose this source of information.

## Combining predictions

Use a separate model for each yes or no question. Each active feature, such as a
particular range of gaps, contributes a signed weight to a sum. Some weights
describe combinations such as a gap range and a count. Convert the sum to a
probability with an integer approximation to the logistic function. A
[binary arithmetic coder](../../context/code.cpp) adapted for this experiment
encodes the actual answer using that probability. Frequent correct predictions
therefore cost very little. Even an unexpected answer has positive probability
and decodes exactly.

After each decision add the observed bit minus its predicted probability,
divided by 64 for record presence or 48 for value tests, to each active weight.
Both sides start with the same weights and perform the same integer updates. We
tried eight rates on this list and kept the best for the full model. The decoder
reconstructs the fitted weights as it goes. No weights, group assignments or
separate selector bits have to be sent. The header contains a four-byte format
identifier, two bytes for the number of Entities and one byte selecting the
predictor combination and scan direction.

## Results

All sizes include headers. Modes 47 and 79 fit the same predictors to two
separate streams, testing only the relevant values. The split case pays for two
headers. Mode 0 uses just the prior frequencies of the binary answers with a
half count for each alternative.

| Mode | Functions                                                                                         |  Bytes |
| ---: | ------------------------------------------------------------------------------------------------- | -----: |
|      | [Original graph archive](../../../algorithms/compiler/functions/) using XZ on gaps sorted by rank | 37,588 |
|    0 | Frequencies alone                                                                                 | 44,510 |
|    1 | Gaps                                                                                              | 32,925 |
|    3 | Gaps and history                                                                                  | 25,560 |
|    5 | Gaps and neighbors                                                                                | 23,021 |
|    7 | Gaps, history and neighbors                                                                       | 21,265 |
|   15 | All four together                                                                                 | 20,859 |
|   31 | All four together, reading each row in increasing order                                           | 21,170 |
|   47 | All four, links alone                                                                             | 10,476 |
|   79 | All four, corrections alone                                                                       | 15,050 |

Combining the streams saved 4,667 bytes over the 25,526 bytes needed for
independent models. The change in coding method alone therefore does not explain
the entire improvement over XZ.

To check how much depends on the original numbering, we repeated the
[measurements](results.csv) after three random permutations. Each permuted list
was itself the target, so we stored no inverse permutation. The full model in
mode 15 took 28,339 to 28,443 bytes. The gap model alone needed 42,169 to
42,282. The original order helps considerably, and the relationships between
contacts remain useful after renumbering.

This is an archive. A single rank lookup would first require decoding the
contact records. The experimental reader uses quadratic working memory and scans
every pair, including the empty ones. The cost of visiting neighbors can grow
substantially on denser graphs. These measurements apply to one synthetic
completion with sparse links and corrections. We designed the predictors after
inspecting this list. The code is shared across runs and excluded from the
sizes.

## Reproduction

Prepare the
[original rank file](../../../algorithms/compiler/functions/#files-and-reproduction).
From the repository root with Bash and GCC 16.2, run

```sh
set -eo pipefail
d=ai/inference/experiments/functional/multiple/graph
out=$(mktemp -d)
g++ -O3 -std=c++20 -Wall -Wextra -march=native "$d/mix.cpp" -o "$out/mix"
for seed in 0 101 102 103; do
    "$out/mix" tmp/word-ranks/ranks.bin "$out" "$seed"
done | awk 'NR==1 || !/^seed,/' > "$out/results.csv"
diff "$d/results.csv" "$out/results.csv"
"$out/mix" decode "$out/0-15.bin" "$out/rebuilt.bin"
cmp tmp/word-ranks/ranks.bin "$out/rebuilt.bin"
```

The program reopens each stream and checks every record and every rank. The last
command independently checks the original packed file after a separate decoding
process. Seed zero preserves the input order. Nonzero seeds use the standard
library's shuffle and can differ across libraries. Use this research decoder
only on files created by the program.
