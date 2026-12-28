# Can the necessary weights identify a meaning?

[Which answers are Necessary?](../../../../../inference.md#discovering-a-particular-answer)
and “Which weights survive deletion?” have different answers. We can change the
second while keeping the first fixed.

## A model we can read in full

Here are all the weights of a [constructed model](control.py). Each row is a
point. It compares two distances from an anchor. For a Collection we put a mark
halfway between its members, following
[the drawing rule](../../../../../../space/space_from_reason_alone.md#371-the-euclidean-representation-theorem).
There is no transformer.

| Entity      | Coordinates   |
| ----------- | ------------- |
| $B$, bank   | $(8,0,0,0)$   |
| $L$, lender | $(22,0,0,4)$  |
| $S$, shore  | $(-10,0,0,4)$ |
| $M$, money  | $(5,4,0,-2)$  |
| $W$, water  | $(-8,4,6,-3)$ |

$(B,M)$ favors lender. $(B,W)$ favors shore. In both triples, lender and shore
favor the contextual mark over one another. This reproduces the
[pattern of the prompted triple](../senses/triple.md).

Turn the whole drawing so that the first axis points in direction $u$. Every
distance stays fixed. Taking midpoints commutes with turning the drawing, so
even **every possible nested Collection question** has the same answer.

In each drawing the bank row starts with four nonzero coefficients. Try every
subset of that row, setting the other entries to zero. Require all 30 individual
answers and the six contextual answers to survive. Each cell below counts
successful subsets.

| New direction $u$ | Keep 0 | Keep 1 | Keep 2 | Keep 3 | Keep 4 | Minimum |
| ----------------- | -----: | -----: | -----: | -----: | -----: | ------: |
| $(49,5,5,7)/50$   |      0 |      1 |      3 |      3 |      1 |       1 |
| $(7,7,1,1)/10$    |      0 |      0 |      1 |      2 |      1 |       2 |
| $(4,4,4,1)/7$     |      0 |      0 |      0 |      1 |      1 |       3 |
| $(1,1,1,1)/2$     |      0 |      0 |      0 |      0 |      1 |       4 |

We can see the constraint from just one answer. After keeping indices $K$, the
projection of bank along $u$ is $8p$, where $p=\sum_{j\in K} u_j^2$. The
midpoint with money must project beyond the lender–shore bisector at 6. Thus
$(8p+5)/2>6$, or $p>7/8$. The answers stay identical under the turn. The
operation “set these entries to zero” changes its effect.

## An Ordering still leaves a Collection answer open

Keep the initial drawing and vary just bank's first coordinate $b$. All ten
individual distances retain the same strict Ordering, including disjoint pairs.

$$
BM<SW<MW<BL<SM<BW<BS<LM<LW<LS.
$$

Yet $(B,M)$ favors shore at $b=27/4$, gives equality at $b=7$ and favors lender
at $b=8$. Its first coordinate is $(b+5)/2$. The same individual Ordering
permits **all three** answers. This is a further distinction beyond
[Orderings vs Similarity](../../../../../inference.md#orderings-vs-similarity).
[Separate measurements](measurement.md) of the positions of bank and money can
resolve it.

## Turning actual token tables

We repeated the change of axes on the
[15 input rows](../../../compression/tokens/) from four checkpoints. Within each
block of four coordinates we used a Hadamard matrix divided by two.
[The program](tables.py) keeps twice the result as integers and verifies every
squared distance exactly. All 1,365 individual judgments and the chosen minimum
premises survived on each model.

How many columns could we then delete individually, across all 15 rows, while
preserving every individual answer?

| Checkpoint            | Premises | Original | Turned | Same column index in both |
| --------------------- | -------: | -------: | -----: | ------------------------: |
| Pythia-70M            |      167 |        5 |      4 |                         0 |
| SmolLM2-135M          |      161 |      112 |    105 |                        26 |
| SmolLM2-360M-Instruct |      160 |        7 |      4 |                         0 |
| GPT-2                 |      160 |       63 |     26 |                         2 |

This checks the geometry of the input rows only. Passing those rows through a
fixed transformer introduces other operations. A
[single reflection](../witness/) can change the model's preferred next token
while preserving all token distances.

## Moving the origin inside Pythia

The [earlier deletion test](../senses/triple.md) needed two entries from
Pythia's ` bank` input row to preserve 20 choices between lender and shore. To
test the interpretation of that minimum we made a change that preserves the
entire model function in exact arithmetic.

Add the same constant $c$ to every coefficient of every input row. All token
differences stay fixed. The [pinned Pythia model](../witness/#reproduce) has
untied input and output tables. In each
[parallel block](https://github.com/huggingface/transformers/blob/v4.57.3/src/transformers/models/gpt_neox/modeling_gpt_neox.py#L198-L218),
LayerNorm subtracts the mean before attention and the feedforward network.
Adding $c$ to every component changes that mean by $c$. Both branches get the
same inputs. The residual connection carries the constant through to the next
block. The
[last normalization](https://github.com/huggingface/transformers/blob/v4.57.3/src/transformers/models/gpt_neox/modeling_gpt_neox.py#L448)
removes it before the unchanged output table.

[The experiment](translation.py) moved all 50,304 rows in a private copy and
checked every translation exactly after promoting the binary16 weights. The
unmasked models agreed on all 60 restricted and unrestricted winners in both
binary32 and binary64. The largest absolute difference across their logits was
0.01441 or less in binary32 and below $2\times10^{-11}$ in binary64.
Floating-point computation can still change a close decision.

Next we kept the listed coefficients in the translated bank row and set the rest
to **numerical zero**. Here are the matches out of 20. The other 40 prompts
never read that input row.

| Translation | None | Only 90 | Only 253 | Both | Minimum |
| ----------- | ---: | ------: | -------: | ---: | ------: |
| 0           |   14 |      18 |       19 |   20 |       2 |
| $+1/32$     |   14 |      20 |       14 |   18 |       1 |
| $-1/32$     |   14 |      16 |       20 |   20 |       1 |

In the original model every singleton fails one Necessary answer. After each
translation, zero retained entries fail and one suffices. We chose these
translations after trying a range of powers of two on five candidate columns.
This is an existence result. All counts agreed at both precisions.

For the decisive control, set the deleted entries to **$c$**. The mask now means
the same thing in every drawing. Every original decision for all four masks
returned. The two-entry minimum characterizes an intervention with a specified
baseline. It gives no count of the definitions of `bank`.

## Reproduce

Use the
[four local checkpoint directories](../../../compression/tokens/#reproduction).
The first command requires only Python 3.12 or later.

```sh
python3 -m ai.inference.experiments.behavior.failed.landmarks.control
uv run --locked --group inference --with transformers==4.57.3 --with safetensors==0.7.0 python -m ai.inference.experiments.behavior.failed.landmarks.tables pythia smol instruct gpt2
uv run --locked --group inference --with transformers==4.57.3 --with safetensors==0.7.0 python -m ai.inference.experiments.behavior.failed.landmarks.translation pythia --check-minimum
uv run --locked --group inference --with transformers==4.57.3 --with safetensors==0.7.0 python -m ai.inference.experiments.behavior.failed.landmarks.translation pythia --check-minimum --float64
```
