# Sharing repeated blocks in a rank list

An exact function can be a sequence of small table lookups. Start with the
[two frozen lists](../../algorithms/compiler/functions/) of 18,718,021 ranks.
The [compiler](grammar.cpp) sees only each packed list. It reads no word labels,
decisions, graphs or vectors.

## Deriving the function

Suppose the list is

```text
3 4 2 1 | 3 4 2 1 | 1 1 1 1 | 3 4 2 1
```

Use a dictionary containing the two distinct blocks of four ranks. The top table
contains the IDs of these blocks, in order. To read position $i$ starting at
zero, read the ID at $\lfloor i/4\rfloor$, then read position $i\bmod 4$ of that
dictionary entry. Repeating the procedure for larger blocks gives a grammar.
Each rule names a sequence of smaller blocks. Large inputs are needed to recover
the cost of the dictionaries.

The compiler first gives each distinct pair of consecutive aligned symbols an
ID. It gives each pair of these IDs an ID and continues up to blocks of length
65,536. Every block starts at a multiple of its length. At every level the
all-zero block has a reserved ID, even if absent. Pad the last incomplete block
with zeros. Ranks from 1 to 16 are stored as 0 to 15.

### Choosing the levels

We can skip levels. For example, a length-512 block may name 64 blocks of length
eight. We need to count all the child IDs and the dictionary of eight-entry
blocks too.

Let $u_s$ be the number of IDs at length $2^s$, including the reserved ID, and
$w_s=\max(1,\lceil\log_2 u_s\rceil)$. Set $w_0=4$ for literals. Storing $q$ IDs
of width $w$ costs $B(q,w)=6+\lceil qw/8\rceil$ bytes. The six directory bytes
specify the block exponent, ID width and byte offset of this packed array.

Let $D(s,d)$ be the least cost of expanding level $s$ to individual ranks in at
most $d$ dictionary lookups. We have $D(0,d)=0$ and $D(s,0)=\infty$ for $s>0$.
Otherwise

$$
D(s,d)=\min_{0\le t<s}\{B(u_s2^{s-t},w_t)+D(t,d-1)\}.
$$

With a budget of $k$ packed reads, the smallest grammar for $N$ entries takes

$$
14+\min_{1\le s\le16}
\{B(\lceil N/2^s\rceil,w_s)+D(s,k-1)\}
$$

bytes. This includes the ten-byte header with a distinct format tag, one byte
for the number of arrays and three bytes of padding for four-byte reads. The
compiler also considers keeping the input verbatim. The minimum here applies to
the tested layout, with one common sequence of levels for all positions. It says
nothing about the optimum over all grammars.

## Results

For the [graph-generated list](../../algorithms/compiler/functions/), the final
level saved just 1,268 bytes. The three-read version saved 39% of the original
table.

| Packed reads per rank | Block lengths       |     Bytes | Median ns per rank |
| --------------------: | ------------------- | --------: | -----------------: |
|                     1 | Literal list        | 9,359,021 |               8.27 |
|                     2 | 8, 1                | 6,937,536 |              53.61 |
|                     3 | 512, 8, 1           | 5,708,977 |              63.89 |
|                     4 | 512, 8, 4, 1        | 5,557,381 |              71.82 |
|                     5 | 4,096, 512, 8, 4, 1 | 5,556,113 |              81.89 |

For the [vector-generated list](../../algorithms/compiler/functions/semantic/)
and four controls of the same length we obtained the following minima. The table
shows the best grammar before comparing its size with the 9,359,021-byte literal
input.

| List                                      | Grammar bytes | Packed reads per rank | Smaller representation |
| ----------------------------------------- | ------------: | --------------------: | ---------------------- |
| Word vectors                              |     9,359,293 |                     2 | Literal                |
| Repeating a 1,024-entry random pattern    |           719 |                     6 | Grammar                |
| Repeating its first 1,023 entries         |        35,488 |                     7 | Grammar                |
| Number of set bits in the index modulo 16 |           511 |                     9 | Grammar                |
| Independent uniform pseudorandom nibbles  |     9,359,293 |                     2 | Literal                |

Removing one entry from the repeating pattern increased grammar size by a factor
of 49. The repetitions had moved relative to the power-of-two boundaries. A
separate period detector could encode either repeating sequence by storing just
one pattern and using a remainder. This is a reason to compare several families
of functions on the same input.

### Verification and timing

We reconstructed every byte of every tested encoding using the point lookup
routine after discarding the compiler's tables. See the
[encoded sizes](sizes.csv) and [query batches](queries.csv). For each list, we
randomized method order within each of 24 batches of 32,768 fresh uniform
positions after one discarded warm-up. Every method saw the same positions
within a batch. We timed the loop reading and writing answers to memory and
checked equality outside the timer. One packed read counts one symbol or ID,
excluding directory metadata. Lookups exclude file loading and converting pairs
to list positions.

On a Ryzen 9 9950X using GCC 16.2.1 the two-read grammar for the 1,024-entry
pattern took only 5,383 bytes, with a median paired time ratio of 0.54 relative
to the literal input. For the graph-generated list its two-read grammar gave a
ratio of 6.28. The machine was shared with other jobs and timings varied,
including for equally sized literal tables. Treat the times as illustrative.
This prototype keeps every level in memory during construction. The process
peaked at 256,248 KiB including verification, benchmark arrays and controls.

## Prior work

Kieffer and Yang describe a
[bisection grammar transform](https://www.mit.edu/~6.454/www_fall_2002/emin/kieffer_and_yang.pdf#page=6).
Kieffer, Yang, Nelson and Cosman use
[multilevel pattern matching](https://escholarship.org/content/qt39k54514/qt39k54514_noSplash_d86ef381da22267e4974fae6375892d8.pdf)
with arithmetic coding. We use fixed-width IDs at each retained level for direct
access. Bille and colleagues study
[random access in compressed grammars](https://arxiv.org/abs/1001.1565) in more
general settings. The aligned block sizes here let us choose a child by
inspecting bits of the position.

## Reproduction

Use the generator instructions for the
[graph](../../algorithms/compiler/functions/#files-and-reproduction) and
[vector](../../algorithms/compiler/functions/semantic/#reproduction) inputs.
Then run these commands from the repository root on Linux.

```sh
d=ai/inference/experiments/functional/grammar
out=$(mktemp -d)
g++ -O3 -std=c++20 -Wall -Wextra -pedantic "$d/grammar.cpp" -o "$out/measure"
taskset -c 9 prlimit --as=950000000 -- "$out/measure" tmp/word-ranks/ranks.bin tmp/semantic-ranks/ranks.bin > "$out/sizes.csv" 2> "$out/queries.csv"
cmp "$out/sizes.csv" "$d/sizes.csv"
```
