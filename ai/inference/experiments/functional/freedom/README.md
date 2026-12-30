# Choosing ranks that preserve all individual answers

A function can change a rank and still answer every individual question
correctly. For example, let $AB$ and $CD$ have ranks 1 and 2, with every other
pair at 3. We can give $AB$ and $CD$ the same rank. No subject compares these
two pairs. A subject comparing either pair with another still prefers the same
alternative.

We tested this freedom after fixing **all** individual answers, including all
ties. The test says nothing about preserving Collection answers or the original
list of integers.

## Measuring the remaining choices

1. In each row, group all pairs with the same rank. When a pair occurs in two
   rows, merge its two groups. In the result all pairs in a group must tie.
2. In each row draw an arrow from each group to the next in order of increasing
   rank. Respecting these arrows and the groups suffices to preserve every
   individual answer, by transitivity.
3. In the original rank order, assign each group its earliest rank. This is one
   plus the largest rank of its predecessors, or 1 if it has none. The largest
   resulting rank $H$ is the minimum number of distinct ranks because a chain of
   $H$ groups requires them all.
4. In reverse order, assign each group its latest rank. This is one less than
   the smallest rank of its successors, or $H$ if it has none. Both assignments
   preserve all answers. A pair can vary within ranks 1 through $H$ exactly when
   the two assignments differ at its group.

The [program](freedom.cpp) joins rows that share a pair at a given rank. It
needs one slot per Entity per possible rank. It checks every arrow for both
assignments. The [small test](small.py) independently checks the results by
enumerating all 4,683 Orderings on four Entities and grouping them by their
3,147 individual answer patterns.

| Input                           |      Pairs | Forced-tie groups | Minimum ranks | Pairs that can vary at this minimum |
| ------------------------------- | ---------: | ----------------: | ------------: | ----------------------------------: |
| Graph                           | 18,718,021 |               400 |            16 |                                 340 |
| Word vectors                    | 18,718,021 |               146 |            16 |                                  17 |
| Hierarchy                       | 18,718,021 |             1,657 |            14 |                           1,889,285 |
| Uniform                         | 18,718,021 |                16 |            16 |                                   0 |
| Voting                          |     94,395 |                58 |            16 |                                  16 |
| Handwritten digits              | 15,789,390 |               420 |            14 |                                 554 |
| Automobile ratings, exact means |      7,140 |               598 |            65 |                                 584 |

The [full results](results.csv) distinguish changing the original integers from
having a choice among assignments with $H$ ranks. For example, numbering the
digit ranks starting at 1 changes every entry, yet leaves only 554 variable
pairs. Many variable pairs must change together.

For the graph and vector lists we also counted all assignments using 16 ranks.
The base-two logarithms of the counts are 366.001 and 17.755, respectively. To
do this, discard arrows whose endpoints' intervals already guarantee strict
order. In each remaining connected component count ways to assign ranks in
increasing order. At each step keep track of which groups have already received
a rank. Choose any subset of the remaining groups whose predecessors are done
and whose intervals permit the current rank. Include every group at its last
chance. Multiply the counts across components. We skip the count for components
larger than ten groups or heights over 16, recording −1.

If we allow more ranks, every group can receive its own. A unique Ordering
requires an arrow between each two consecutive groups in a topological order.
Otherwise interchanging two adjacent groups without an arrow preserves all
answers. The uniform completion has a unique Ordering. The graph and vector
completions admit at least $2^{2447}$ and $2^{683}$ Orderings, respectively. To
get this lower bound, independently permute groups with the same original rank,
giving them successive distinct ranks. A rank with $k$ groups contributes a
factor of $k!$.

## Recovering a simpler function

The [control](control.cpp) assigns the Entities to shuffled positions on an
integer line. Each pair has a gap $d$ between its positions. We give every
smaller gap a lower rank. For a fixed gap, pairs that must tie form chains with
step $d$. We choose a random order of these chains and give each a distinct
rank. This leaves every individual answer unchanged.

The learner gets only the rank table. It looks for a row with no ties. On this
line either endpoint works, and every interior point ties its two immediate
neighbors. Sort the alternatives in this row and give them coordinates 1, 2, 3
and so on. Give the subject coordinate 0. Use the absolute difference of the two
coordinates as the new rank. To verify the function, check in every row that
equal predicted gaps have equal input ranks and that input ranks increase
strictly with predicted gaps.

For 1,024 Entities this produced a **1,281-byte function**. One byte gives the
coordinate width, ten bits, and therefore the number of Entities, $2^{10}$. Each
Entity takes ten bits. The original list had 262,144 distinct ranks and would
take 1,178,496 bytes at 18 bits per entry. The function changed 522,242 of
523,776 integers while preserving every individual answer. The test also
rejected a table with an introduced tie at the endpoint.

There are $\min(d,1024-d)$ chains at each gap. Multiplying the factorials of
those counts gives over $2^{1,797,235}$ distinct Orderings with these same
answers. That is a count across possible inputs. It gives no lower bound on the
size of a program for a particular generated list.

## Reproduction

From the repository root, first prepare the [two word lists](../),
[other completions](../panel/), [human ratings](../observed/) and
[empirical lists](../empirical/). Use GCC with libstdc++ for the same shuffles.

```sh
d=ai/inference/experiments/functional/freedom
out=$(mktemp -d)
g++ -std=c++20 -Wall -Wextra -O3 "$d/freedom.cpp" -o "$out/check"
g++ -std=c++20 -Wall -Wextra -O3 "$d/control.cpp" -o "$out/control"
"$out/control"
python3 "$d/small.py" "$out/check"
export LC_ALL=C
"$out/check" tmp/word-ranks/ranks.bin tmp/semantic-ranks/ranks.bin \
    tmp/fc-panel/*.bin tmp/fc-panel/observed/[a-z]*.txt > "$out/results.csv"
diff "$d/results.csv" "$out/results.csv"
```
