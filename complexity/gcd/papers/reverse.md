# How far can we calculate the cost of bisection?

Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander.

We can compute exact worst-case cost combinations for the two
[bisection procedures](bisection.md) far beyond the range of direct enumeration.
We work backward from a report. For each combination of costs we ask for the
smallest arms capable of producing it.

The [results](../search/results/reverse.csv) include every power of two from 32
to 2^128. Here are selected maxima. W is taken on a single run.

|     N | R, either | F, four helpers | W, four | F, five helpers | W, five |
| ----: | --------: | --------------: | ------: | --------------: | ------: |
|   2^8 |        18 |              34 |      56 |              30 |      53 |
|  2^14 |        34 |              64 |     102 |              58 |      97 |
|  2^16 |        40 |              76 |     120 |              66 |     111 |
|  2^32 |        80 |             156 |     240 |             138 |     221 |
|  2^64 |       160 |             316 |     480 |             278 |     443 |
|  2^96 |       242 |             480 |     726 |             418 |     663 |
| 2^128 |       322 |             640 |     966 |             560 |     885 |

Every listed four-helper procedure reaches C = 4 and every five-helper one
reaches C = 5. The cost of saving one helper grows with the cutoff for these
procedures. At 2^14 the difference in W is 5. At 2^64 it is 37 and at 2^128 it
is 81. With reads and decisions at unit prices, the corresponding break-even
creation prices are 6, 38 and 82. [The growth proof](growth.md) explains the
difference for arbitrarily large N.

At N = 2^128 write r, f and c for nonnegative prices. The complete worst-case
price expressions are

    Four helpers     322r + 640f + 4c
    Five helpers     max(322r + 552f + 5c, 320r + 560f + 5c).

For the five-helper procedure the more read-intensive path takes over at r = 4f.
With all prices one, adding the separate maxima would give 887, two too many.
These formulas compare two procedures. They leave open whether other
prescriptions are cheaper. A cutoff of 2^64 means reduced arm sum at most 2^64.
Two unsigned 64-bit arguments can exceed that cutoff.

[Five recurring patterns](prices.md) give the leading cost at arbitrary fixed
prices.

## 1. Reverse one phase

Use sorted positive integer arms in units of their common measure. Let x ≤ y be
the next pair and s = x+y.

- A near phase came from (y,s). It adds one read and one placement.
- A long phase at scale i came from (s,b), where the two new arms are the
  distances from the reflected point to its enclosing multiples of s. Their
  smaller length is x. The smallest possible b is 2ⁱs + x. Indeed b is strictly
  above 2ⁱs and its residue modulo s is x or y. Taking the smaller residue
  works. The reflected point is then 2ⁱs − x, in the last interval of width s.
  This phase adds 2i+2 reads and 2i+1 placements before any extra midpoint for
  the smaller stock.

These are the only continuing cases. An equal pair ends at (1,1) with one read.
A terminal long phase has s = 1. For scale i its least input is (1,2ⁱ+1), taking
2i+2 reads and 2i placements. For i = 1 this is the top tie. For larger i the
point reaches the final midpoint tie. Earlier ties cannot cost more. A near
phase that ends in equality is already covered by reversing from (1,1).

[Reverse.lean](../search/Reverse.lean) checks the residue formula, the lower
bound on the predecessor, its attainment and monotonicity of both reverse maps.

## 2. Dropping larger inputs

Both reverse maps preserve coordinatewise order. At fixed read and placement
counts, if (a,b) is at least (x,y) in each arm, every continuation backward from
(a,b) can be matched within the same size limit from (x,y). Discard the larger
pair. A smaller sum alone does not justify this deletion.

Each reverse step increases the sum and the read count. Process groups in
increasing read order. Within a group keep just the nondominated arm pairs.
Truncate sums above the largest cutoff requested. At the root only the sum
matters, so keep a minimum-sum witness per charge pair.

The four-helper version needs care. Charge at most one extra midpoint on every
long phase except a terminal one at i = 1. That tie precedes the reflection. We
can omit the extra charge on the first phase because the anchor X is protected.
If the first phase is near, the next far endpoint is the original X, also
protected. The program generates the root cases separately, covering a terminal,
a near step before a terminal, a long phase with or without a preceding near
step, and two near steps before a suffix. Only in the suffix does it allow an
extra midpoint on every eligible phase. This separation is why dropping pairs
with different histories is safe for the upper bound.

## 3. When is the answer exact?

Use the stock cap as an upper bound on C and twice the placement count as F.
Keep every componentwise maximal charge pair at the requested cutoff. These
bounds cover every real execution by §§1–2. Then **execute each surviving
witness forward**, checking the actual reads, decisions, creations, vacancy and
report. If all three charges are attained together for each maximal pair, the
resulting list suffices for every nonnegative price vector.

If a witness fails this check, the program stops with an error. For example, at
N = 48 the five-helper upper estimate includes (12,20,5), but the candidate
(1,33) creates only four helpers. The
[direct enumeration](../search/results/trends/paths.csv) gives the answer there.
No unverified combination is accepted. Reverse search alone does not calculate
means because it discards nonextremal runs.

## 4. Reproduce the calculation

Run the commands in [the search directory](../search/README.md).

```sh
make build/reverse
./build/reverse build/reverse.csv 2^{5..128} 96 192 384 768 1536 3072 6144 12288
cmp results/reverse.csv build/reverse.csv
bash check-reverse.sh
python3 choose.py 2^64 --reverse
python3 choose.py 2^128 --reverse --vary C
./build/reverse --run 1864982491319084266 15124583215011366765
```

The [implementation](../search/reverse.cpp) uses GMP for both the search and the
[forward drawing](../search/bisect.hpp). The CLI limits the investigator to
2^128. The procedure itself has no such bound.
[The test](../search/check-reverse.sh) compares 36 complete lists of maximal
triples with direct enumeration through 16,384. It also checks rejection of the
unachieved upper estimate above. The large results rely on the mathematical
reduction and exact integer code. The Lean checks cover the arithmetic lemmas,
leaving the implementation and the correspondence between control histories and
phases to these tests and the written argument.
