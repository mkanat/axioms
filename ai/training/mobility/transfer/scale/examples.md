# How do three supplied pairs rank?

At 10 million and 100 million PG-19 training tokens, `jumped` and `leaped`
ranked **first for each other** when comparing the immediate neighbors witnessed
together. Using directional coverage, `and` outranked every supplied partner in
both directions at both sizes.

This descriptive check uses the [same training prefixes](README.md) and
case-sensitive tokens. Only `dog` belongs to the original 2,048-word vocabulary.
Here every observed lowercase alphabetic word except the query itself competes,
including words seen only once. That gives 23,001 candidates per query at 1M,
66,305 at 10M and 208,616 at 100M. The supplied pairs select which ranks to
report. They give no preference to any candidate.

- **Coverage** divides distinct shared signed neighbors by the number seen for
  the source word. A left neighbor and a right neighbor count separately.
- **Union** divides the same intersection by the union size (Jaccard).
- **Joint union** applies Jaccard to ordered pairs of immediate neighbors
  observed in a single occurrence. These frames require both neighbors. All
  methods keep punctuation and stop at paragraph edges.

Each entry gives the rank, then the exact score as shared positions over
denominator. Ranges show every tied place. Even symmetric scores can give
different ranks as the other competitors change.

| Training | Query → partner |           Coverage |              Union |        Joint union |
| -------- | --------------- | -----------------: | -----------------: | -----------------: |
| 1M       | dog → cat       | 1,682–2,047 (9/66) |     706–712 (9/77) |           9 (6/77) |
| 1M       | cat → dog       |     152–298 (9/20) | 1,998–2,000 (9/77) |         265 (6/77) |
| 1M       | jumped → leaped | 1,899–3,933 (2/15) |     709–780 (2/21) |  596–23,001 (0/16) |
| 1M       | leaped → jumped |    743–2,576 (2/8) | 1,236–1,271 (2/21) |  136–23,001 (0/16) |
| 1M       | fence → wall    | 1,770–3,962 (3/15) | 4,500–4,679 (3/39) | 1,102–1,118 (2/33) |
| 1M       | wall → fence    | 5,302–7,528 (3/27) | 5,909–6,000 (3/39) |     582–620 (2/33) |
| 10M      | dog → cat       |   949–998 (66/336) |        75 (66/415) |        15 (43/546) |
| 10M      | cat → dog       |    89–100 (66/145) |       114 (66/415) |        52 (43/546) |
| 10M      | jumped → leaped |   277–311 (36/102) |         2 (36/166) |         1 (27/213) |
| 10M      | leaped → jumped |   287–312 (36/100) |         1 (36/166) |         1 (27/213) |
| 10M      | fence → wall    |     58–71 (55/111) |   121–122 (55/325) |       375 (26/411) |
| 10M      | wall → fence    |   884–929 (55/269) |         8 (55/325) |        67 (26/411) |
| 100M     | dog → cat       | 767–774 (323/1662) |      29 (323/1984) |      15 (293/3488) |
| 100M     | cat → dog       |    63–65 (323/645) |      15 (323/1984) |      25 (293/3488) |
| 100M     | jumped → leaped |  493–499 (182/648) |       4 (182/1095) |       1 (194/1786) |
| 100M     | leaped → jumped |  379–385 (182/629) |       3 (182/1095) |       1 (194/1786) |
| 100M     | fence → wall    |  102–105 (271/521) |     178 (271/1662) |     119 (233/3183) |
| 100M     | wall → fence    | 950–954 (271/1412) |      28 (271/1662) |      17 (233/3183) |

At 100M, `climbed` ranked second for `jumped` (170/1,738) and `sprang` ranked
second for `leaped` (244/2,539) using joint Jaccard. For `dog`, `cat`, `fence`
and `wall` the joint winners were `horse`, `devil`, `hedge` and `walls`
respectively.

The [rank records](examples.tsv) include all best rivals excluding the supplied
partner, their score (one representative fraction for ties), token frequencies
and initial vocabulary membership. The additional frequency comparison ranks
candidates seen half to twice as often as the query. A dash means the partner
falls outside that band. This uses occurrence counts, whereas the matched choice
in the main study uses position counts.

## Mutual winners across the vocabulary

The verb result motivated an exploratory search for every pair where each word
is the other's unique best by joint Jaccard, sharing at least 100 distinct
frames at a score of at least 0.10. The thresholds were chosen after seeing
these examples. These data measure training overlap alone. Grammatical
substitution requires a separate test.

| Training | Lowercase words | With ≥100 frames |       Mutual pairs |
| -------- | --------------: | ---------------: | -----------------: |
| 1M       |          23,002 |              563 |   [1](mutual1.tsv) |
| 10M      |          66,306 |            4,434 | [59](mutual10.tsv) |
| 100M     |         208,617 |           18,038 |  [606](mutual.tsv) |

For two sets of sizes $m \le n$, Jaccard is at most $m/n$. A qualifying word
needs at least 100 frames, so no rival with fewer than ten frames can challenge
a qualifying score. Sort by set size and count shared frames once per unordered
pair, considering all rivals within a factor of ten. Scores below 0.10 cannot
beat or tie a qualifying score. A rival sharing fewer than 100 frames **can** do
so and participates in ranking. Apply the shared-count cutoff after finding the
unique maxima.

At 100M, the ranking of `jumped` and `leaped` over all 208,616 candidates agrees
with the mutual search. Their 1,011 and 969 frames intersect in 194, giving a
union of 1,786. At 10M the pair wins both ways but has only 27 frames in common.
Only `him` and `me` qualified at 1M. Direct set intersections against the full
vocabulary confirmed that result and every reported 1M rank. A separate recount
of each of the 606 listed pairs at 100M confirmed every intersection and union
size.

## Reproduce

After [preparing PG-19](../../../corpus/README.md), run from the repository
root. The Python pass writes neighbor pairs as native 64-bit integers for the
local C++ pass. The TSV files contain aggregate counts only.

```sh
folder=ai/training/mobility/transfer/scale
mkdir -p tmp/mobility-scale
python3 -m ai.training.mobility.transfer.scale.examples
g++ -std=c++20 -O3 "$folder/mutual.cpp" -o tmp/mobility-scale/mutual
for n in 1 10 100
do
  python3 -m ai.training.mobility.transfer.scale.mutual "$n"
  tmp/mobility-scale/mutual "tmp/mobility-scale/$n" > "tmp/mobility-scale/$n.tsv"
done
cmp tmp/mobility-scale/1.tsv "$folder/mutual1.tsv"
cmp tmp/mobility-scale/10.tsv "$folder/mutual10.tsv"
cmp tmp/mobility-scale/100.tsv "$folder/mutual.tsv"
```
