# What can go between two words?

[Alignment of Collections](../../symbols.md#alignment-of-collections) compares
`the fox` with `the quick brown fox`. Can the distance between two given Masses
be predicted? If we know the distance, can we fill the interval? If we also know
the missing Masses, can we put them in order?

**The clearest result is the gap between choosing words and arranging them.** On
Brown, given the width, our combined rule recovered 3.29% of the original
two-word fills. Given the two words, even when neither order had occurred in
training, their positions relative to the endpoints recovered the order 77.66%
of the time. These are different tasks with different denominators.

## Setup

Run from the repository root. Use `--examples` for examples with new endpoint
pairs or a newly recovered interior. Row numbers start at zero.

```bash
python3 -m ai.training.corpus.prepare
python3 -m ai.training.collections.test_align
python3 -m ai.training.collections.run brown dev
python3 -m ai.training.collections.run brown test --examples
python3 -m ai.training.collections.run books test --examples
python3 -m ai.training.collections.run books dev
```

Each corpus uses its own training split. Brown development data informed the
main rules before either test run. The follow-up on retaining earlier origins
came later. Each test sentence with at least seven consecutive alphabetic tokens
supplies one window of seven. Take the zero-based sentence index modulo the
number of eligible starts, in reading order. This selects 4,306 of 5,775 Brown
and 3,456 of 5,303 Books sentences. The sample favors uninterrupted prose. It
differs from the shared one-word masks. Books holds out whole works, though the
training and test works share an author.

For each window and each width `k` from 0 through 3, expose the first two words
`X L`, hide the next `k`, then expose the next two `R Y`. The program answers
each question separately. The four results per sentence are correlated. Only the
width task uses `X` and `Y`. The word tasks use `L` and `R`. Each top tie of
size `t` earns `1/t` if the original is among the tied answers, otherwise zero.
Abstentions count as misses.

Masses are casefolded. The paper's matrix gives the signed positions and its
symbol-by-position table gives counts. Write `C(A,B,d)` for how many times `B`
occurred `d` positions after `A` in the same training sentence. A positive count
means `d` belongs to `M(B,A)`, equivalently `-d` belongs to `M(A,B)`. Count
every occurrence, including repeated Masses. Punctuation occupies positions. The
comparisons and choices below are experimental extensions of those tables. For
each side of a gap, the implementation indexes only the endpoints queried on
that side. Their occupants and counts come entirely from training.

## How far apart?

For each proposed width let `d = k + 1`. Look up four counts, in this order.

```
C(L,R,d)   C(X,R,d+1)   C(L,Y,d+1)   C(X,Y,d+2)
```

The endpoint rule maximizes the first count. The position rule counts how many
entries are nonzero. The count rule sorts the four counts low to high and
maximizes the tuple lexicographically, so the weakest evidence comes first. The
nearest rule prioritizes the first count, breaks ties by the two middle counts
sorted low to high, then by the last. As a direction control, repeat the nearest
rule on `Y R ... L X`. No evidence gives a four-way tie.

| Rule           | Brown exact width | Books exact width | Brown gap vs adjacent | Books gap vs adjacent |
| -------------- | ----------------: | ----------------: | --------------------: | --------------------: |
| Uniform choice |            25.00% |            25.00% |                50.00% |                50.00% |
| Endpoints      |            38.02% |            42.87% |                68.48% |                74.32% |
| Positions      |            30.48% |            31.49% |                58.45% |                59.49% |
| Counts         |            36.11% |            39.12% |                66.44% |                69.91% |
| Nearest        |            39.70% |            43.70% |                70.59% |                75.74% |
| Reversed       |            23.96% |            24.87% |                47.22% |                49.49% |

Exact width averages the four per-width accuracies. For gap presence give half
the weight to adjacent cases and split the other half equally among the three
nonempty widths. There are 17,224 Brown and 13,824 Books queries. The nearest
rule's Brown accuracies by width were 64.46%, 42.74%, 29.44% and 22.14%. Most of
the advantage comes from detecting short gaps. The binary question asks if the
writer actually inserted words. An adjacent observation leaves open the
possibility of insertion in another sentence. Shorter gaps leave more unshown
alphabetic words beyond `Y`, which may affect the mix of endpoints.

For distinct endpoints known separately but **never in the same training
sentence in either order**, endpoints alone tie on every width. The other
origins still raise nearest to 29.96% on Brown and 29.00% on Books. Sample sizes
by width are (617, 828, 911, 823) and (235, 295, 339, 323) respectively. The
reversed control scores 24.65% and 25.42% on these subsets.

## Which words?

For a known positive width, the choices are alphabetic training Masses. `W` is
an ordered sequence of `k` occupants. A row preserves which occupants occurred
together. Wherever two alignments are required, both must have witnesses.
Compare the smaller count first, then the larger.

- **Common**, **left**, **right** and **both** choose the most often observed
  `W`, `L W`, `W R` or `L W R`, respectively.
- **Join** looks for the same `W` after `L` and before `R`. The two observations
  may come from different training sentences.
- **Columns** fills slot `i` independently using `C(L,w,i)` and `C(w,R,k+1-i)`.
  The top answers form a Cartesian product.
- **Move** compares the strongest answers for the first and last slots. Place
  the stronger one, make it the new endpoint, and repeat on the shorter gap.
  Follow tied choices at either end and retain distinct completed sequences.
- **Priority** ranks joined sequences by the full-row count first, then the join
  rule. If no sequence joins, use Move.

| Rule                        | Brown 1 | Brown 2 | Brown 3 | Books 1 | Books 2 | Books 3 |
| --------------------------- | ------: | ------: | ------: | ------: | ------: | ------: |
| Common                      |   7.41% |   1.07% |   0.02% |   5.79% |   0.75% |   0.00% |
| Left                        |  14.96% |   2.41% |   0.15% |  16.15% |   2.45% |   0.47% |
| Right                       |  13.73% |   1.50% |   0.10% |  15.15% |   2.10% |   0.28% |
| Both                        |  11.45% |   1.28% |   0.17% |  18.92% |   3.51% |   0.68% |
| Join                        |  17.95% |   2.59% |   0.25% |  21.34% |   5.13% |   1.24% |
| Columns                     |  17.95% |   1.58% |   0.00% |  21.34% |   2.05% |   0.06% |
| Move                        |  17.95% |   2.44% |   0.09% |  21.34% |   2.84% |   0.14% |
| Priority                    |  19.57% |   3.29% |   0.38% |  25.81% |   5.91% |   1.09% |
| Nearest width then Priority |  10.91% |   1.18% |   0.10% |  14.54% |   2.54% |   0.25% |

All columns use 4,306 Brown or 3,456 Books queries. The last row requires
**both** the correct width and the entire original text. Multiply width credit
by fill credit on each query. Every other row supplies the width. The number of
gaps containing a word absent from training rises with width from 130 to 234 to
327 on Brown and 47 to 101 to 158 on Books.

For two-word Brown gaps, Columns admitted the true answer in 897 candidate sets,
Join in 392 and Both in 183. Join answers fewer queries than Columns (3,095 vs
3,749), yet more of its top choices are right. Priority returned a choice on
3,981, with 304 top ties, 140 uniquely correct fills and 141.67 total credit.
The script prints all coverage and tie counts. `None` in the admitted column
means the procedure builds only its top answers.

### What transfers?

For the 911 Brown two-word queries whose endpoints never co-occurred, Move
recovered 5.60%, Columns 3.18%, Join 2.95%, Left 5.10% and Common 2.31%. On the
corresponding 339 Books queries these were 5.16%, 2.14%, 2.80%, 3.48% and 3.24%.
Left alone is competitive. Endpoint novelty does not imply the interior is new.

- Brown test row 2444 has `our ___ ___ humor`. The only join was `sense of`,
  observed once after `our` and seven times before `humor`. Move placed `of`
  first, then chose `time` between `our` and `of`, losing the original evidence
  from `humor`. Nearest predicted no gap.
- Brown row 1994 has `memories ___ ___ ___ things`. Nothing joined. Move placed
  `of` on the left, `the` on the right, then `all` in the middle, recovering the
  text. All four widths tied.
- Brown row 95 has `confident ___ ___ would`. Join returned `that it`. The
  original was `the bill`. Several completions may read well. Exact recovery
  cannot tell us which alternatives preserve Meaning.

To try another pair, change the two casefolded words and choose a width from one
to three.

```python
from pathlib import Path
from ai.training.collections.align import Intervals, Mobility
from ai.training.collections.run import sentences

train = Path("tmp/symbols/brown/train.txt")
pair, width = ("our", "humor"), 2
print(Intervals(sentences(train), {pair}, width).join(pair))
print(Mobility(sentences(train), set()).move(pair, width))
```

On Brown, none of the rules recovered any of the 1,530 two-word or 3,364
three-word interiors absent as a contiguous span from training. On Books, none
recovered any of the 784 new pairs. Move recovered **one** of 2,211 new triples,
`waiting [for the end] of` in row 5054. It placed `for`, then `the`, then `end`.
Nearest predicted two missing words. For two slots, Move necessarily uses an
observed adjacent pair in its final step. Three slots permit a new combination
of known pairs.

Columns admitted the original unseen Brown interior in 120 of 1,530 two-word and
232 of 3,364 three-word cases. Even in those cases, its median number of
possible fills was about 666,380 for two words and 522,974,664 for three. On
Books, 84 of 784 new pairs and 301 of 2,211 new triples were admitted, with
medians of about 296,132 and 53,218,506. These are products of the individual
slot sizes. They count combinations that satisfy the two endpoint constraints at
each slot, including combinations whose words have never occurred together. The
observed positions can leave an enormous choice for a subsequent decision about
Meaning.

### Should earlier origins stay active?

After inspecting the test examples, I tried keeping every earlier endpoint when
Move ranks words. This exploratory variant, `retain`, still requires a witness
at both current endpoints. It adds the counts relative to earlier endpoints at
the implied distances before sorting all the counts low to high.

This repaired `our [sense of] humor` and broke `memories [of all the] things` by
replacing `all` with `and`. Two-word credit went from 105 to 96 on Brown test
and 98 to 100 on Books test. On Books development, untouched when this variant
was designed, it fell from 113 to 92.5 out of 4,250, while three-word credit
stayed at 9. Keeping all the earlier evidence this way gave no consistent gain.

## Can the system arrange words it cannot supply?

Supply the unordered missing Masses. Require all of them and both endpoints to
be known, all interior Masses distinct, and **no permutation** of the interior
to occur as a contiguous training span. Rank all permutations by their evidence
for each required position. Compare the number of satisfied endpoint
constraints, the sorted counts from both endpoints, the same rule with endpoint
pairs rotated by half the eligible sample rounded down, signed positions between
interior Masses alone, and the sorted counts of all endpoint and internal
constraints together.

| Evidence           | Brown 2 | Books 2 | Brown 3 | Books 3 |
| ------------------ | ------: | ------: | ------: | ------: |
| Eligible queries   |   1,155 |     617 |   2,784 |   1,878 |
| Uniform choice     |  50.00% |  50.00% |  16.67% |  16.67% |
| Endpoint positions |  68.79% |  71.31% |  35.88% |  36.39% |
| Endpoint counts    |  77.66% |  80.23% |  48.91% |  51.75% |
| Rotated endpoints  |  55.11% |  49.51% |  17.08% |  17.53% |
| Interior counts    |  50.00% |  50.00% |  49.16% |  53.26% |
| Combined counts    |  77.66% |  80.23% |  61.54% |  64.06% |

For Brown row 199, both `private practice` and `practice private` were absent.
Inside `his ___ ___ was`, the former has 9 and 1 witnesses relative to `his`,
and 2 and 1 relative to `was`. The reversed order has 0, 1, 0, 0. In row 61 the
same rule wrongly orders `strain began` as `began strain` between `and` and
`to`. The reversed order has all four positions attested, while one of the true
order's positions has no witness.

With two words, excluding both orders leaves no interior evidence, so all their
ordering signal comes from the endpoints. With three words, some internal pairs
have still occurred at the required distances. The two sources of evidence
complement each other. This control holds the Masses fixed and shows what their
observed Mobility can contribute. It cannot establish that the system
understands the sentence.
