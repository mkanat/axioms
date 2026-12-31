# Every pair as a view of the occurrences

A 19.40 GB position index already represents **801 billion ordered pairs**
inside the prepared PG-19 training paragraphs. Giving each pair a copy of its
row would put **61 quadrillion** third positions into those copies. The choice
of row matters. One 360,498-token row contributes 76.26% of those positions.

## What is recoverable?

Keep the [occurrence index](../../completion/index.py) of casefolded Mass IDs,
row boundaries and the positions for each ID. Within row $r$ write $P_r(A)$ for
A's positions. The pair cell for A and B contains exactly the disjoint union
over rows of $P_r(A) \times P_r(B)$. A witness $(i,j)$ addresses the original
row. At any $k$ in it, read the third Mass and both offsets $(k-i,k-j)$.
Alternatively index by $j-i$ and $k-i$, since the second offset follows by
subtraction. A fixed gap $d$ only requires checking whether position $i+d$ has B
in the same row. For multiple fixed offsets all checks must use the same $i$.

For example, in `a b a`, the cell for `a` twice has four witnesses
$(1,1),(1,3),(3,1),(3,3)$. The two zero gaps have different third-position
views. The [distance set](../../../symbols.md#4-combining-the-matrices) alone
merges these and drops the row address. With the index one can regenerate the
full aligned rows, use only distinct endpoints or consider only their strict
interior. The index preserves token and row identity after preprocessing. Case,
whitespace, document IDs and inferred meanings are outside it.

## Expansion costs

Include punctuation and the diagonal, as in the definition of M. Exclude
sentinels. For a length $n$ row there are $n^2$ directed endpoint pairs and
$n^3$ third positions across all their aligned rows, including endpoints. The
totals below sum actual row lengths raised to each power.

| Input        |       Rows |        Tokens |    Index bytes |           Pairs |        Third positions |
| ------------ | ---------: | ------------: | -------------: | --------------: | ---------------------: |
| Pooled Brown |     57,207 |     1,160,837 |     10,395,681 |      33,364,687 |          1,263,155,627 |
| PG-19 prefix |    151,651 |    10,000,071 |     82,886,054 |   2,128,273,835 |      1,189,075,456,629 |
| PG-19 train  | 37,304,246 | 2,379,580,332 | 19,400,002,223 | 801,408,552,506 | 61,430,792,694,208,554 |

On all PG-19 training rows, two 32-bit position numbers per pair would require
6.41 TB before indexing. One 32-bit Mass ID per third position would require
245.72 PB. Requiring three distinct positions still leaves
61,428,393,227,711,700 ordered triples. These are exact counts from row
boundaries and projected payload sizes for these layouts. Explicitly writing
every result requires time proportional to the output. The totals say little
about how many distinct third-Mass patterns occur.

**Actual materialization on Brown.** We built the directed sparse pair index and
kept it beside the occurrence store. Of $49{,}815^2$ cells, 7,863,755 (0.317%)
had witnesses. Across those cells there were 18,300,929 distinct (Mass, Mass,
signed gap) entries. The pair index took **330,026,804 additional bytes**
including two 32-bit position numbers per witness, 32-bit row offsets, sorted
target codes and list boundaries. Its list offsets would need widening at full
PG-19 scale. Both total witnesses and the sum of their row lengths agreed with
the row formula. Build and load took 20.29 CPU seconds including the gap and
length checks. The occurrence store alone took 0.44 s to build and open on Brown
and 4.84 s on the PG-19 prefix.

## Query costs and checks

[The benchmark](cost.py) sorts the less frequent Mass's postings into row order,
finds its occurrences in each row and scans that row once for the other Mass. It
expands the Cartesian product for the requested cell. A direct reference scans
the text by batches of up to 128 queries. The packed pair table copies each
requested list from memory. Timings include producing the complete packed
outputs and exclude comparison. All **1,025 requests per corpus** returned
identical ordered position lists to the reference, including duplicates. Only
Brown had a packed table.

| Input and query group | Pairs returned | Direct scan s | Posting join s | Packed copy s |
| --------------------- | -------------: | ------------: | -------------: | ------------: |
| Brown common          |      1,306,472 |         0.329 |          0.783 |       0.00049 |
| Brown long            |        187,262 |         0.130 |          0.166 |       0.00011 |
| Brown mixed           |      1,342,362 |         1.026 |          0.985 |       0.00170 |
| PG-19 prefix common   |     89,825,275 |        17.314 |         11.729 |               |
| PG-19 prefix long     |        878,564 |         1.050 |          0.434 |               |
| PG-19 prefix mixed    |     99,873,040 |        39.890 |         22.474 |               |

Common takes the 16 ordered pairs of the top four Masses by frequency (`the`,
comma, period, `of` in Brown, comma first in PG-19). Long takes the nine ordered
pairs of the first, middle and last tokens of the longest row (180 and 5,244
tokens), then queries them across all rows. Mixed pairs each of the first 1,000
Mass IDs with the most frequent Mass. Requests can overlap. Even the direct scan
beats separate joins for the common Brown batch. Materializing frequently reused
results can save time.

## When counting needs no expansion

For every third Mass C under A and B the frequency is
$\sum_r |P_r(A)| |P_r(B)| |P_r(C)|$. Scan a contributing row once, adding the
product of its A and B counts for each token. This gives the full histogram when
the question ignores offsets. Using the most frequent Mass twice, every bin
matched the histogram computed by visiting every third position.

| Input        | Third positions |  Masses | Weighted s | Expanded s |
| ------------ | --------------: | ------: | ---------: | ---------: |
| Brown        |       7,484,985 |  43,620 |      0.129 |      0.309 |
| PG-19 prefix |   7,713,653,720 | 123,119 |      1.156 |    222.405 |

**Every equal-Mass interval at once.** In a
[supplementary query](sweep-plan.md), each pair of identical Masses at $i<j$
becomes an origin. How many such intervals strictly contain each occurrence? At
$k$ the answer is $\sum_A L_A R_A$, where $L_A$ and $R_A$ count A strictly left
and right. When moving over a token only its Mass changes this sum. Remove
intervals that end here, record the count, then open intervals that start here.
Also sum the interior lengths per endpoint Mass at $j$ by multiplying its
earlier count by $j-1$ and subtracting the sum of its earlier positions.

[This sweep](sweep.py) needs expected linear time with hash tables. On Brown,
4,517 endpoint Masses yielded 3,022,159 triples covering 601,563 interior
occurrences. Every row's counts matched direct enumeration, which was faster on
these short rows (0.464 s against 0.643 s). On the PG-19 prefix, 27,247 endpoint
Masses yielded **5,092,244,963 triples** covering 9,298,555 occurrences in 4.74
s. There we checked that the two totals agreed. Times here cover only the row
functions. These two totals omit which interval covered which occurrence. The
underlying index still permits that lookup. None of these shortcuts guarantees a
small output for arbitrary recursive questions or decides which observations
warrant a Similarity inference.

## Reproduce

Follow the [corpus preparation](../../corpus/README.md) and use the
[PG-19 position index](../../completion/README.md) for the full counts. The
[original plan](plan.md) pools Brown train, dev and test purely for storage
accounting. These splits have seen prior use. There is no training or predictive
evaluation here. The prefix includes the whole row crossing ten million training
tokens.

```sh
python3 -m unittest ai.training.allpairs.storage.test_cost
python3 -m ai.training.allpairs.storage.cost brown
python3 -m ai.training.allpairs.storage.cost pg19
python3 -m ai.training.allpairs.storage.cost full
python3 -m ai.training.allpairs.storage.sweep brown
python3 -m ai.training.allpairs.storage.sweep pg19
```

Times are single-run process CPU seconds on Linux, CPython 3.14.11, Ryzen 9
9950X. File sizes are logical bytes. Peak resident memory during the benchmark,
including reference outputs, was 652,696 KiB on Brown and 931,724 KiB on the
PG-19 prefix. The synthetic checks cover repeated rows, repeated Masses, empty
rows and every binary string through length nine for the sweep.
