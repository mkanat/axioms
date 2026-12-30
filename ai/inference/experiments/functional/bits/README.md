# Binary decision diagrams for rank lookup

A decision diagram can find a rank by inspecting at most 26 bits in these
experiments. **On the vector completion the smallest diagram saved only 2.6% of
the packed file and took more memory to query.** On two structured controls it
represented over 18 million ranks in fewer than 170 bytes.

## Constructing a function

[Bryant's binary decision diagrams](https://www.cs.tufts.edu/comp/150FP/archive/randall-bryant/bdds.pdf)
use a fixed order of tests and merge repeated subgraphs. We use the
[multi-terminal version for matrices described by Clarke and colleagues](https://www.cs.cmu.edu/~emc/papers/Technical%20Reports/MultiTerminal%20Binary%20Decision%20Diagrams_An%20Efficient%20Data%20Structure%20for%20Matrix%20Representation.pdf).
An internal node asks whether one particular input bit is set. Its two children
give the next node for each possible answer. At a terminal, return the
corresponding rank.

For example, suppose the four ranks are 3, 5, 3, 5. At indices 00 and 01 we can
produce 3 and 5 by testing the low bit. At indices 10 and 11 we need exactly the
same test with the same children. Reuse the first test. Now both branches of the
high-bit test lead to that one node. Delete the high-bit test and start at the
low bit.

1. Choose the bit order and place each rank at its input address. Leave unused
   addresses empty.
2. Combine adjacent positions in pairs, working from the last bit tested toward
   the first. If only one side is occupied, reuse that side. The missing address
   will never be queried. If both are empty, keep the combined position empty.
3. For equal children reuse the child. For different children use a dictionary
   keyed by the two child IDs, separately for each bit. Create a node only on
   the first occurrence.
4. Repeat until the root is known. Encode each candidate and measure it. Include
   ordinary packed ranks as a fallback.

The number of nodes depends on the order and the choice of outputs for unused
addresses. This search tried four orders and one rule for empty branches. It
does not guarantee the smallest diagram.

## Measured sizes

We used only the frozen rank files from the
[shortest-path completion](../../algorithms/compiler/functions/) and
[vector completion](../../algorithms/compiler/functions/semantic/). The
[program](diagram.cpp) also permuted the vector ranks as a control preserving
their histogram. Two further controls use input pairs $a<b$. The hierarchy rank
is the bit length of the bitwise exclusive OR of $a$ and $b$, giving smaller
ranks to longer shared prefixes. The periodic rank is $1+((b-a)\bmod 16)$.

All five lists use 6,119 Entities, 18,718,021 ranks and a packed baseline of
9,359,021 bytes. In the table, index uses the 25 bits of the list position, high
bit first. Rows uses the 13 bits of $a$ followed by the 13 bits of $b$, both
high first. The two interleavings alternate one bit of $a$ with the
corresponding bit of $b$.

| Input                 |     Index |       Rows | Interleaved high first | Interleaved low first |
| --------------------- | --------: | ---------: | ---------------------: | --------------------: |
| Shortest paths        | 4,709,201 |  3,407,415 |              4,964,314 |             7,571,667 |
| Word vectors          | 9,247,577 |  9,339,770 |              9,116,184 |            12,227,895 |
| Permuted word vectors | 9,967,117 | 10,096,512 |              9,989,226 |            12,674,453 |
| Hierarchy             |    96,992 |     25,668 |                    155 |                   672 |
| Periodic              |    31,061 |     31,226 |                    265 |                   167 |

Each entry is the length in bytes of an actual serialized representation. The
program decoded each of the 20 diagrams and checked **every pair** against its
target. The [results](results.csv) include node counts. The best hierarchy
diagram needed 31 internal nodes and the best periodic one needed 60. For those
examples, if the original arithmetic expression were known, it would suffice by
itself.

The implementation unpacks each node into two 32-bit child IDs plus one byte
identifying the bit. For the smallest shortest-path and vector diagrams the node
arrays therefore contain 12,890,538 and 36,447,309 bytes respectively, excluding
allocation slack and metadata. The lookup bound counts tests after unpacking.
Each follows a pointer, so it does not establish a speed advantage over direct
indexing.

## Encoding

The 13-byte header stores a four-byte signature, one order byte, the Entity
count and the root ID. IDs 0 through 15 are implicit terminals representing
ranks 1 through 16. Internal nodes are numbered consecutively by layer from the
last test back to the first, in order of first occurrence within each layer.
Each layer stores a 31-bit count, a flag and a child stream padded to a byte
boundary. Child IDs use enough bits for every earlier node or terminal.

For each layer we also try predicting each child ID by keeping a counter. Start
at the first ID of the preceding layer, or zero at the bottom. After each child,
increase the counter to at least one past its ID. When prediction saves space,
use a one-bit indicator for each child and write a literal ID only on a miss.
The layer flag selects this variant. It has no effect on the expanded diagram.

## Reproduction

Run from the axioms root with the two synthetic files described above. The
SHA-256 digests are
`5717cf785cd2ff93a9b95c814a55c56620cff6e259d9901849a13d84e44aa0cf` and
`36cb5b20a3d375080c911ff57f1c8cabd5e50fc1fef42fddbddb812917cfe7e0` respectively.
The process peaked at 434,344 KiB on Linux. Construction allocates a complete
address space before merging. This implementation targets the fixed 6,119-Entity
experiment.

```sh
d=ai/inference/experiments/functional/bits
out=$(mktemp -d)
g++ -std=c++20 -O3 -Wall -Wextra "$d/diagram.cpp" -o "$out/diagram"
taskset -c 6 prlimit --as=1258291200 -- "$out/diagram" tmp/word-ranks/ranks.bin tmp/semantic-ranks/ranks.bin > "$out/results.csv"
diff "$d/results.csv" "$out/results.csv"
```
