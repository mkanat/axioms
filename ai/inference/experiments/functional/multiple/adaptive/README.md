# Changing predictors during reconstruction

We can let the decoder choose a function for each pair. Every time it decodes a
rank, it can check how well **all** the functions predicted that rank. The
encoder repeats exactly the same calculation. Neither has to send the other a
list of which function to use where.

This approach reduced the archive on **18 of 24 blind tests** compared with the
smallest single predictor or the packed list. The median saving was 4.07%. Among
17 development inputs the median saving was 1.97%. The method works
sequentially. It has to reconstruct the preceding ranks to reproduce the choice
of function.

## How the calculation works

Suppose one function gives a rank a probability of 1/2 and another gives it 1/8.
If we start with equal weights, their mixture gives it probability 5/16. Once
the decoder learns this was the actual rank, multiply each function's weight by
the probability it assigned to the rank. The first function now has four times
the weight of the second. Give both functions a small extra weight so a losing
function can recover when the pattern changes.

The [implementation](mix.cpp) has six predictors. Each uses a frequency table
that changes on every observation. The predictors differ in which entries they
count together.

1. **Global** counts all ranks in one table.
2. **Previous** chooses a table by the two preceding entries in this row.
3. **Parents** predicts each pair from two earlier pairs, one obtained by
   replacing the first Entity by its parent, the other by replacing the second.
   Choose a table using those two predictions.
4. **Offset** chooses the more reliable parent prediction or averages the two if
   equally reliable. Count the difference between the actual rank and this
   estimate modulo 16. Choose a table using the two reliability groups.
5. **Crossing** uses the same estimate. Split the tables further by the
   estimate, the disagreement of the two predictions and how far the estimate is
   from a prediction using the pair of parents.
6. **Trend** also encodes the difference. Choose the table by the reliability
   groups, the upper two bits of the estimate and the signs of the last
   prediction errors involving each Entity.

We try two orders. In the supplied order each Entity's parent is its immediate
predecessor, with no adjustment and equal reliability. In the other order we
build a tree on the rows as in the [reordering experiment](../../reorder/). We
compare up to 512 columns. For each child, the median difference from its parent
over all columns adjusts predictions from the parent. The fraction of exact
predictions sets a reliability group with boundaries at 50%, 80% and 99%. Each
Entity costs five bytes for the new order, parent, adjustment and reliability.
All references are to entries already decoded, reflecting the table across its
diagonal when needed. The program specifies defaults when a reference is
missing.

The encoder tries the six predictors separately and three ways of combining
them. For each there are 32,768 slots representing the possible ranks. A rank's
share of these slots is its predicted probability. More slots cost fewer bits
when the rank occurs. Every rank always has at least one slot, so a bad
prediction can never change an answer.

- **Hard** uses only the predictor with the highest weight. It keeps a separate
  set of weights for each combination of parent reliability groups and whether
  the two predictions agree.
- **Local** uses those same weights but combines all six distributions by taking
  the weighted average of their cumulative counts, rounding down.
- **All** takes a weighted average using one set of weights for the whole file.

Weights start equal. Multiply each by its predictor's slot count for the
observed rank, add about one part in 4,096 of their sum to each, then rescale
them together by a power of two. The exact updates use integer arithmetic. Every
predictor learns from every new observation, even if its weight is low.

## Measurements

The [trials](trials.csv) include both orders of each input. The
[summary](results.csv) takes the smaller order separately for each method. All
sizes are actual bytes. Single is the best of the six predictors. Baseline is
the smaller of Single and the packed list. Final is the smallest of Baseline,
Hard, Local and All. The savings above are medians of the percentage reductions
from Baseline to Final for each file. They describe these tests, including ties.
They do not estimate a population of universes.

| Input                 |  Baseline |      Hard |     Local |       All |     Final |
| --------------------- | --------: | --------: | --------: | --------: | --------: |
| Graph                 |   302,153 |   305,123 |   302,873 |   304,554 |   302,153 |
| Word vectors          | 4,217,515 | 4,225,445 | 4,213,204 | 4,214,185 | 4,213,204 |
| Three different rules |    94,343 |    93,494 |    93,892 |    95,198 |    93,494 |
| Votes                 |    13,945 |    13,373 |    13,134 |    13,304 |    13,134 |
| Digits                | 1,930,616 | 1,918,311 | 1,910,709 | 1,931,109 | 1,910,709 |
| Blind u104            |       606 |       252 |       296 |       352 |       252 |
| Blind u107            |     5,927 |     5,302 |     5,297 |     5,439 |     5,297 |
| Blind u108            |   147,274 |   147,373 |   147,318 |   147,318 |   147,274 |

On the list with three rules, in the **supplied order** the best individual
predictor used 1,126,172 bytes. Local reduced this to 829,533 bytes. Changing
the order alone let a single predictor reach 94,343 bytes. Combining the
predictors after that saved only 849 more bytes. A good order can account for
most of the benefit that we might otherwise attribute to switching.

The mixture beat the matched baseline on 16 of 17 development inputs. These
integer predictors still cost more than the specialized
[graph and word-vector archives](../../). The voting data also admit a much
shorter [attribute representation](../../empirical/) when we know the comparison
rule. Each comparison here uses the same six choices with and without switching.

## Encoding and checking

The encoder uses the range variant of asymmetric numeral systems from
[the row experiment](../../reorder/). Every compressed candidate includes the
original ten bytes of header, one byte selecting the order and method, optional
tree information, the encoded ranks and the four-byte final state. We keep the
packed file if no candidate is shorter. The file length then distinguishes a
packed file from a compressed one. Shared program code is excluded.

For each order the test harness decodes all nine candidate streams together. It
takes a proposed rank from the first stream. It checks that every other stream's
next slot is inside that rank's interval and consumes it. All streams must end
at their initial state with every byte consumed. Every rank is compared with the
input. A separate single-file decoder finds each rank by binary search using
just the selected stream. Use trusted inputs. The prototype accepts 2 to 6,500
Entities and keeps matrices and coding intervals in memory. The full development
run peaked at about 735 MiB.

## Reproduction

Prepare the [17 development files](../../panel/) and [blind files](../) first.
We fixed the predictors and source before running the blind files. From the
repository root with GCC 16.2 and Bash, run

```sh
d=ai/inference/experiments/functional/multiple/adaptive
out=$(mktemp -d)
export LC_ALL=C
g++ -std=c++20 -O3 -march=native -Wall -Wextra "$d/mix.cpp" -o "$out/mix"
"$out/mix" tmp/fc-panel/*.bin tmp/semantic-ranks/ranks.bin tmp/word-ranks/ranks.bin tmp/fc-multi/blind/*.bin > "$out/trials.csv"
diff "$d/trials.csv" "$out/trials.csv"
awk -f "$d/summarize.awk" "$out/trials.csv" > "$out/results.csv"
diff "$d/results.csv" "$out/results.csv"
"$out/mix" --encode tmp/fc-panel/votes.bin "$out/votes.mix"
"$out/mix" --decode "$out/votes.mix" "$out/decoded.bin"
cmp tmp/fc-panel/votes.bin "$out/decoded.bin"
```

To repeat the independent single-file check on the selected representations for
all inputs, run `bash "$d/check.sh" "$out/mix"`.
