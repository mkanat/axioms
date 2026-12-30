# Recovering hidden attributes from pair ranks

For 435 voting records, a search given only the pair ranks recovered **all 16
voting columns up to order and sign**. The resulting function used 1,400 bytes
and returned all 94,395 ranks exactly, without corrections.

We knew the number of attributes, their three possible values and the rule for
computing ranks. We consulted the original attributes while developing the
method. The [final search](recover.py) reads just the ranks. A
[separate check](check.py) compares its output to the source observations. This
tests parameter recovery within a known family. It leaves open whether we could
discover the family itself.

## Inputs

We made two additional Universes from observations. The comparison rules and the
division into ranks are our choices. Neither dataset contains judgments of
Similarity. We kept the original row orders and omitted the class labels.

| Input                | Entities |      Pairs | Packed bytes | Occupied ranks |
| -------------------- | -------: | ---------: | -----------: | -------------: |
| House voting records |      435 |     94,395 |       47,208 |        1 to 16 |
| Handwritten digits   |    5,620 | 15,789,390 |    7,894,705 |        2 to 15 |

For **votes**, assign $+1$ to a yes, $-1$ to a no and 0 to an unknown position.
An issue contributes 0 for agreement, 1 for disagreement and 1/2 whenever either
position is unknown, including when both are unknown. Round the total down, cap
it at 15 and add 1. For rows $a$ and $b$ this gives

$$
r(a,b)=1+\min\left(15,\left\lfloor\frac{16-a\cdot b}{2}\right\rfloor\right).
$$

For **digits**, each picture has 64 counts of ink pixels, each between 0 and 16.
Take the smaller count in each corresponding cell and add those minima to give
$I$. Add the maxima to give $U$. The rank is
$1+\min(15,\lfloor 16(U-I)/U\rfloor)$. We concatenated the training and test
files in that order. Each image is an Entity regardless of which digit it
depicts.

The [five-token expression search](../symbolic/) chose literal storage for both
files. Its best tested expressions missed 85,978 vote pairs and 11,574,104 image
pairs. We tried the following more specialized method on the votes.

## Identifying one attribute at a time

Suppose two complete records differ on only one vote. Compare their ranks to
every third record. The disagreement totals for that record share 15 terms. The
remaining term changes by $+1$, $-1$ or 0 according to the third record's
position on this one issue. Rounding down preserves these integer changes.
Clipping at the upper limit can hide a difference.

We can search for such columns without knowing which records have this property.

1. Make a table of ranks minus one with zeros on the diagonal. Find pairs with
   rank 2. Subtract their rows. Keep differences containing only $-1$, 0 and
   $+1$, with at most a third of the entries zero.
2. Identify columns differing only by sign. Try columns with fewer zeros first,
   breaking ties lexicographically. Skip a candidate if it differs from a
   selected column or its negative in fewer than 43 places. Keep at most 16.
3. Test the selected columns. If they fail, drop the last column and search for
   a replacement. Allow up to three columns to be replaced.
4. For two missing columns each Entity has nine possible ordered pairs of
   values. Pick an Entity with the fewest remaining choices and try one. For
   every other unassigned Entity, eliminate choices that would contradict the
   given rank with this Entity. If any Entity runs out of choices, backtrack.
   Limit the search to 10,000 nodes per prefix of columns.
5. Serialize the coordinates. Decode and compare every pair to the original.

The first 14 candidate columns and two recovered by search gave an exact result
in the original numbering and five successive random permutations. These
permutations test sensitivity to numbering on the same data. The heuristic could
fail on other records, for instance if too few pairs differ on just one issue.

The file stores a four-byte format tag selecting this rule, a four-byte Entity
count and five ternary values per byte in row order. The 6,960 values use 1,392
bytes. Each query needs only two rows. Flipping one column's sign throughout or
permuting columns leaves all ranks unchanged. The ranks alone cannot tell us the
issue names or which side was yes.

## Sources and reproduction

Both UCI Machine Learning Repository datasets are available under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The
[generator](generate.py) performs the transformations above and verifies the
archive checksums. The data stay local.

- [Congressional Voting Records](https://doi.org/10.24432/C5C01P) (1987),
  donated by Jeff Schlimmer, from the 1984 Congressional Quarterly Almanac.
- E. Alpaydin and C. Kaynak,
  [Optical Recognition of Handwritten Digits](https://doi.org/10.24432/C50P49)
  (1998).

Run from the repository root with Python 3.12 or newer and NumPy.

```sh
d=ai/inference/experiments/functional
out=tmp/fc-empirical
panel=tmp/fc-panel
mkdir -p "$out"
curl -fsSL 'https://archive.ics.uci.edu/static/public/105/congressional+voting+records.zip' -o "$out/votes.zip"
curl -fsSL 'https://archive.ics.uci.edu/static/public/80/optical+recognition+of+handwritten+digits.zip' -o "$out/digits.zip"
.venv/bin/python "$d/empirical/generate.py" "$out" "$panel"
.venv/bin/python "$d/empirical/recover.py" "$panel/votes.bin" "$out/votes.tv"
.venv/bin/python -m ai.inference.experiments.functional.empirical.check "$out/votes.tv" "$out/votes.zip"
g++ -O3 -Wall -Wextra -std=c++20 "$d/symbolic/search.cpp" -o "$out/search"
"$out/search" "$panel/votes.bin" "$panel/digits.bin"
```

| File       | SHA-256                                                            |
| ---------- | ------------------------------------------------------------------ |
| votes.bin  | `a865a3588bed55d56fd1ff4cc1e71beff323cbb7648621d1be2cd282d52764a5` |
| digits.bin | `cee5494d81c51a10e2079fb1c538b886937bbdd4cd2898ce9aa765fd1d8c5cd8` |
