# Can token comparisons determine the weights themselves?

**Yes, given enough known reference vectors and a specified way to compare
tokens.** We removed all 15 rows for the
[original words](../../../behavior/failed/judgments/words.py) from Pythia-70M's
input embedding. A separate process identified all 7,680 missing binary16 values
from other tokens' vectors and judgments of the form “cat is nearer to token $p$
than to token $q$.” Every bit matched.

This is a test of **deducibility**. In the smallest whole-row experiment, even a
simple binary list of the questions and their answers takes ten times the space
of the missing rows. The result could help if the judgments were already
available. It gives no storage saving for a standalone checkpoint.

## What does the paper supply?

In [Inference from Similarity](../../../../../inference.md) the Entities give
judgments about other Entities. Here all three are tokens. A smaller squared
Euclidean distance between input rows wins. The paper lets us retain just the
consecutive comparisons in an anchor's ranking and infer the rest. With 50,262
known tokens that takes 50,261 judgments per anchor for 1,263,109,191 possible
comparisons.

The paper alone leaves the coordinates open. For example,
[reflecting all the vectors](../../../behavior/failed/witness/) preserves every
judgment. We add three assumptions.

1. We know the other tokens' numerical vectors in the original coordinate
   system.
2. We know exactly how the model's input vectors were compared. These are
   geometric judgments we measured, independent of any prompted answers.
3. Each missing coordinate is a finite binary16 number. The two signs of zero
   give identical distances, so the solver refuses to infer either sign.

We exclude the 27 padding rows that have no tokenizer ID. All 15 target rows are
missing together. A target never serves as a reference for another.

## Three ways to supply the judgments

[Measurement](observe.py) writes a table of 50,262 reference rows in token ID
order and a CSV of triples `anchor,nearer,farther`. [Recovery](restore.py) reads
those two files. It sorts and deduplicates the triples. It has no model, hidden
row, numerical distances, gap sizes or digest to check guesses against. The
fixed list of target IDs is public.

| How we choose the premises                                          | Total judgments | Missing coefficients proved |
| ------------------------------------------------------------------- | --------------: | --------------------------: |
| All consecutive neighbors in each ranking                           |         753,915 |                       7,680 |
| Keep the 2,560 smallest squared distance gaps per anchor            |          38,400 |                       7,680 |
| Select a subset using only the rankings and known reference vectors |          38,656 |                       7,680 |

The first run avoids selecting particular questions by gap size. The second lets
the observer choose especially informative comparisons. Their **identities**
convey information even when the numerical gaps stay hidden. The solver uses
only the indicated inequalities. It never assumes that an omitted comparison had
a larger gap.

In the third run, another process took the first run's files and estimated which
inequalities were tight. It tried 2,560 per anchor. Fourteen rows were
certified. The retry with 2,816 succeeded for `car`. We chose those budgets
after exploratory trials. We have no proof that `car` requires more than 2,560
comparisons. We checked each proposed row against the full ranking, then ran a
fresh recovery using just the subset and reference table.

For each run the original checkpoint was available again only at verification.
We assembled the table from the reference rows, restored rows and untouched
padding. All **51,511,296 bytes** were identical. The rest of the model stays
unchanged. This check establishes exact restoration of this tensor independently
of any sampling. The model still uses the rows when it runs.

## Why the choice of questions matters

In the second run the 38,400 premises imply just 41,646 comparisons by
transitivity at the same anchor, including the supplied ones. A run of $k$
consecutive retained links gives $k(k+1)/2$ comparisons. Knowing the reference
coordinates and allowed numerical values goes much further.

We checked an easier problem first. Hide one coefficient at a time, keeping the
other 511 coordinates in that row. Each judgment restricts the hidden
coefficient to an interval. If both adjacent binary16 values are ruled out then
every alternative value is ruled out. Each method uses 2,560 judgments per
anchor.

| How we choose the comparisons                           | Individually determined out of 7,680 |
| ------------------------------------------------------- | -----------------------------------: |
| Random disjoint pairs chosen before measuring distances |                                    3 |
| Random consecutive neighbors in the ranking             |                                7,671 |
| Consecutive neighbors with the smallest gaps            |                                7,680 |

The two random controls use one seeded draw each. A narrow gap can make the
answer sensitive to a small change in one coordinate. Individual uniqueness does
not guarantee uniqueness when the other coordinates can also change. That
requires a joint argument.

## Proof for a whole row

Use units of $2^{-24}$, so every finite binary16 coordinate is an integer. Write
$x$ for an unknown row and $p,q$ for two known rows. Each judgment is equivalent
to an integer linear inequality.

$$
\|x-p\|^2 < \|x-q\|^2
\iff 2(q-p)^\top x \leq \|q\|^2-\|p\|^2-1.
$$

Collect these as $Ax\leq b$. [The search](solve.py) uses floating point to
propose an integer center $c$ and nonnegative integer combinations $W$ of these
inequalities. [The verifier](proof.py) checks the bounds with integer
arithmetic, checking for overflow before fixed-width operations.

Let $y=x-c$, $V=WA$ and $B=W(b-Ac)$. Then $Vy\leq B$. For each coordinate $i$
require two rows, one for each sign. In each such row $k$ let $d_k>0$ be the
magnitude of its coefficient on $i$ and $o_k$ the sum of the absolute values of
its other coefficients. Require $d_k>o_k$.

Choose a coordinate attaining $r=\max_i|y_i|$ and the row with its sign. Then
$(d_k-o_k)r\leq B_k$. We do not know which row that is, so use

$$
R=\max_k\left\lfloor\frac{B_k}{d_k-o_k}\right\rfloor \geq r.
$$

For every row the other terms can now contribute at worst $-o_k R$. With $s_k$
the sign of the coefficient on $i$ this gives

$$
s_k y_i \leq \left\lfloor\frac{B_k+o_k R}{d_k}\right\rfloor.
$$

Intersect both bounds with the 63,487 distinct finite binary16 numbers. Whenever
just one value remains, substitute it and repeat. For example, in the smallest
run the seven rounds for `cat` proved 253, 152, 68, 26, 9, 3 and 1 coefficients
respectively.

If the remaining box contains at most 1,024 possible vectors, the solver can
also enumerate them against all supplied judgments and retain only values common
to every feasible vector. A final exact check of all inequalities establishes
existence. If the proposals do not suffice the solver stops without guessing. A
failed search leaves uniqueness undecided.

### Finding the combinations

We first estimate the tightest constraints by least squares, refitting on
violations for up to 16 rounds when many comparisons are available. For a chosen
submatrix $A$ we approximate a left inverse $P=(A^\top A)^{-1}A^\top$ and a
positive vector $z$ with $z^\top A$ close to zero. Add multiples of $z^\top$ to
the rows of $P$ and $-P$ to make them nonnegative, then scale and round to
integers. Ideally this gives rows nearly confined to one coordinate. None of
these approximations is trusted by the proof.

## How much information did we keep?

The target rows occupy 15,360 bytes. With the anchors and counts agreed in
advance, two ordered 16-bit reference IDs encode both question and answer.

| Supplied information                     |   Bytes |
| ---------------------------------------- | ------: |
| Original 15 rows                         |  15,360 |
| 38,400 judgments as ordered pairs of IDs | 153,600 |
| 38,656 judgments as ordered pairs of IDs | 154,624 |
| Actual CSV for the 38,400 judgments      | 646,209 |

Even indexing an arbitrary subset of 2,560 questions among all possible pairs
for a single anchor and storing a bit for each answer takes
$\lceil\log_2\binom{1263109191}{2560}\rceil+2560=54{,}663$ bits, compared to
8,192 bits for the row. This is a cost for that representation. It does not rule
out a better method.

### Can we avoid storing the question identities?

[An adaptive test](adaptive.py) hides just the **first coefficient** of each of
15 rows. Both sides keep the other 511 coefficients, the reference tokens and a
fixed rule for choosing the next question. For an unknown scalar $t$ the squared
distance to reference $i$ has the form $a_i-2t p_i+t^2$, where $p_i$ is that
reference's first coordinate. The difference of two such distances is linear in
$t$.

Split the remaining possible numbers at a chosen cut. Find two actual reference
tokens whose strict order reverses between the two adjacent values at the cut.
One answer then determines the side of the cut. The procedure can fail if it
finds no such pair. On these examples we could replay the answer bits alone,
regenerating the same questions and all 15 exact values.

| Question policy                                                        | Original 15 tokens | [Another 15 tokens](../../../behavior/failed/judgments/replication.md) |
| ---------------------------------------------------------------------- | -----------------: | ---------------------------------------------------------------------: |
| Split the numerical levels by count                                    |           240 bits |                                                               240 bits |
| Weight each level by 1 plus 16 times its frequency in the known column |           209 bits |                                                               203 bits |

The raw values take 240 bits per set. Some individual transcripts took 18 bits.
The weighted result is exactly what direct binary questions about the scalar
would give with the same splits. The saving comes from the frequency assumption.
The experiment shows that on these inputs, questions about **real tokens** can
implement those splits. It gives no advantage over directly encoding the numbers
by that rule.

## Reproduce

Run from the repository root with `PYTHIA` set to the
[pinned checkpoint directory](../../../behavior/failed/witness/#reproduce). Use
new directories for the observations. The recovery commands take no checkpoint
argument.

```sh
measure_token_comparisons() {
  uv run --locked --group inference --with transformers==4.57.3 --with safetensors==0.7.0 python -m ai.inference.experiments.compression.failed.recovery.observe "$PYTHIA" "$@"
}
restore_token_rows() {
  OPENBLAS_NUM_THREADS=2 uv run --locked --group inference python -m ai.inference.experiments.compression.failed.recovery.restore "$@"
}

measure_token_comparisons tmp/nearest-gaps
restore_token_rows tmp/nearest-gaps
measure_token_comparisons tmp/nearest-gaps --verify
measure_token_comparisons tmp/rankings --all-neighbors
restore_token_rows tmp/rankings
measure_token_comparisons tmp/rankings --verify
restore_token_rows tmp/rankings --reduce-to tmp/subset
restore_token_rows tmp/subset
measure_token_comparisons tmp/subset --verify

uv run --locked --group inference --with transformers==4.57.3 --with safetensors==0.7.0 python -m ai.inference.experiments.compression.failed.recovery.adaptive "$PYTHIA"
uv run --locked --group inference python -m unittest ai.inference.experiments.compression.failed.recovery.test_proof
```

The [tests](test_proof.py) include every bit pattern for binary16, a direct
enumeration of a two-coordinate problem, jointly forced values, the
indistinguishable signs of zero, and rejection of invalid multipliers and
overflow.
