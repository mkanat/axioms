# Which weights can we remove?

The strongest guarantee here applies to a small network. On five fits of the
[comparison scorer](../../neural/), we reduced **1,348 bytes of weights to
627–965 bytes**, including the information needed to reconstruct a working
model. The reconstructed weights preserve every output bit for all binary32
inputs in the square $[-1,1]^2$ under the execution contract below.

On two pretrained language models we found a softmax identity that permits
deleting thousands of parameters in real arithmetic. The FP16 version of Pythia
changed its top choice at 131 of 2,048 token positions. Use the
[parent project's archive](../) when you need the original checkpoint bytes.

## Try a certified reduction

Run from the repository root using the `inference` dependency group.

```python
from pathlib import Path

import torch
from ai.inference.compression.finite.examples import trained_scorer
from ai.inference.compression.structural import binary32

torch.set_num_threads(1)
source = trained_scorer(0)
data = binary32.pack(source)
print(len(data))  # 627 on our CPU
with Path("scorer.sq32").open("xb") as out:
    out.write(data)
checked = binary32.restore(data, original=source)
deployed = binary32.restore(Path("scorer.sq32").read_bytes())
print(binary32.reference(deployed, torch.tensor([[1.0, -1.0]])))
```

[The encoder](binary32.py) verifies the output against the source before
returning. It refuses to emit an artifact that would increase or merely match
the raw parameter bytes. Passing `original=` recomputes the proof, checks the
masks and compares every restored parameter to its prescribed bit pattern.
Without the source, loading only checks the format. The file contains the three
layer widths, bit masks, retained binary32 coefficients and sign bits for
discarded terms, all included in the counts below. It requires no training data
or external weight table. The decoder restores the original matrix dimensions,
so runtime storage remains 1,348 parameter bytes.

| Training seed | Active widths from 16 and 16 | Weights if narrowed | Certified file bytes |
| ------------: | ---------------------------- | ------------------: | -------------------: |
|             0 | 10 and 10                    |                 151 |                  627 |
|             1 | 12 and 10                    |                 177 |                  731 |
|             2 | 14 and 9                     |                 187 |                  770 |
|             3 | 14 and 12                    |                 235 |                  965 |
|             4 | 14 and 9                     |                 187 |                  770 |

On a 129 by 129 grid per fit, all 83,205 outputs matched bit for bit with both
the explicit reference evaluator and the installed PyTorch CPU matrix kernels.
Each comparison used the same evaluator on both models. The reference
implementation gives a concrete evaluation order for the proof. The PyTorch
result is an empirical check.

### Execution contract and proof

Use a plain CPU `nn.Sequential` with two inputs, three biased `nn.Linear` layers
of widths 1 through 255 and an `nn.ReLU` between consecutive layers. Use finite
binary32 inputs in $[-1,1]^2$ and finite binary32 weights. The equations exclude
hooks, overridden operations, dropout, mixed precision and quantization. The
code rejects instance hooks, forward overrides and CPU autocast. It probes
subnormal handling and checks rounding at the two midpoints around one.

Evaluate under IEEE binary32 round-to-nearest-even with gradual underflow. For a
given shape, use the same expression tree for each corresponding dot product
before and after restoration. The tree adds a bias and the $d$ products, each
once, with no split products and at most $2d+1$ rounding steps. Fused
multiply-adds are allowed. ReLU maps strictly negative values to positive zero.
Backend choices such as value-dependent reassociation or reduced-precision
products fall outside this contract.

1. **Bound the ideal preactivation.** For the first layer check the four
   corners. Its ReLU break lines partition the square into polygons. Every
   second-layer preactivation is affine on each polygon, so its maximum is
   attained at a vertex. [Enumerate](square.py) intersections of pairs of lines,
   including the square edges, and keep those inside the square. Use exact
   rational arithmetic throughout.
2. **Account for rounding.** Suppose an ideal input coordinate has magnitude at
   most $v_i$ and its computed value differs by at most $e_i$. Initially these
   bounds are 1 and 0. Set $S=|b|+\sum_i |w_i|(v_i+e_i)$. If rounding errors in
   a dot have accumulated to at most $T$ in absolute sum, the magnitude before
   the next rounding is at most $S+T$. With $u=2^{-24}$ and $t=2^{-149}$, the
   next absolute error is at most $u(S+T)+t$. Iterating from zero gives
   $R=(S+t/u)((1+u)^{2d+1}-1)$. Require $S+R<2^{127}$ for every dot, including
   the output, to exclude overflow. The full preactivation error is bounded by
   $E=R+\sum_i |w_i|e_i$.
3. **Drop only strict negatives.** If the ideal maximum $M$ satisfies $M+E<0$,
   the ReLU always returns positive zero. Pass $(0,0)$ as its magnitude and
   error bounds. Otherwise retain the row and pass $(\max(0,M),E)$ since ReLU is
   1-Lipschitz.
4. **Preserve every surviving term.** Reconstruct each discarded row with zero
   input weights and bias $-1$. It still produces positive zero. In retained
   rows replace every coefficient multiplying such a zero with $+1$ or $-1$ of
   the original sign, including the sign of negative zero. Even the sign of the
   zero product is therefore unchanged. All other inputs, coefficients and
   biases of retained rows agree bitwise. Induction over the fixed expression
   trees proves equality of the final output bits.

The polygon calculation targets small networks. With $m$ first-layer and $n$
second-layer units it can require $O(m^3 n)$ rational operations and $O(m^3)$
storage.

### Why shrinking the matrices is different

`simplify_square(model)` returns a smaller runnable network and a sequence of
removals. `replay_square(model, proof)` checks those removals. These reductions
preserve **real arithmetic**. New matrix shapes can change the summation order
in floating point. On seed 4 all nine input pairs of signs kept their respective
output signs, but five scores changed bits. The following consistent histogram
of 17 intermediaries came from a search for nearly cancelling scores.

```text
[7, 2, 0, 1, 0, 6, 1, 0, 0]
```

Using the [original histogram order](../../neural/experiment.py), the aggregate
logit went from $-1.1921\times10^{-7}$ to $+5.9605\times10^{-7}$, reversing the
decision. The certified reconstruction preserved the original answer. This
deliberately selected example gives no estimate of how often that happens.

## Simplifying dense and gated blocks

The [general analyzer](core.py) accepts CPU binary16, bfloat16, binary32 and
binary64 matrices. For $B f(Ax+b)+c$ use

```python
from ai.inference.compression.structural import MatrixBlock, replay, simplify

block = MatrixBlock(A, B, "relu", b, c)
reduced, proof = simplify(block)
verified = replay(block, proof)
output = verified(x)
```

Pass `up=U, up_bias=u` to multiply the activated vector elementwise by $Ux+u$. A
proof step identifies a dead unit or a pair to merge. The checker examines full
affine rows as exact fractions, including biases. It permits positive
proportionality for ReLU, equality for SiLU and both GELU variants, and signed
proportionality for the parallel linear branch. Merging adds the scaled outgoing
column to the representative only when every new coefficient is exactly
representable. The search repeats within each candidate group after a successful
merge. It includes zero outgoing columns and identically zero inputs. On the
square it revisits the preceding layer after deleting a consumer. This greedy
search does not prove global minimality.

The default domain is unrestricted. An optional `Hull` specifies exact vertices.
`LayerNorm.from_tensors(scale, shift)` bounds a ReLU following a last-axis
LayerNorm with positive epsilon. Before gain and shift, the normalized vector
has zero sum and norm at most $\sqrt d$. For row $w$, let $v=w\odot\text{scale}$
and $a=b+w\cdot\text{shift}$. Cauchy–Schwarz on the centered vector gives the
inactivity test $a\le0$ and $a^2\ge d\lVert v\rVert^2-(\sum_i v_i)^2$. Supply
the same domain to `simplify` and `replay`. The caller must justify that all
inputs belong to it.

On three ordinary and three mixed fits of the
[comparison Transformer](../../transformer/) no feed-forward unit qualified. As
a positive control we trained three more fits with a group shrinkage step on
outgoing columns after each update. We chose a threshold of 0.00125 on seed 11
and measured seeds 12–14. Their 18,177 parameters shrank to 10,247, 9,987 and
12,392. On 4,096 examples per fit, 105, 2 and 0 logits respectively changed
bits, with no sign changes. Median batch time across those fits dropped from
1.35 to 1.11 ms per 128 on one Ryzen 9950X CPU thread. The ordinary and mixed
results illustrate the limits of applying this to a model trained without that
intervention.

## Pretrained language models

The [checkpoint adapters](hf.py) assume Llama-style SwiGLU, GPT-NeoX GELU or
GPT-2 transposed Conv1D with tanh GELU, inferred from tensor names. Verify these
conventions against the actual model. No feed-forward unit qualified among
46,080 SmolLM2-135M, 12,288 Pythia-70m and 36,864 GPT-2 units. This tests only
the rules above.

[Key biases](attention.py) admit a different reduction. For each query $q$, a
common bias on every key adds the same $q\cdot b$ to every score before scaling.
Softmax over the allowed keys cancels this shift. This assumes no extra
unshifted keys and no other consumers of the keys. With rotary positions we omit
only coordinates untouched by rotation. Start with an empty cache.
`omit_key_bias(module)` mutates a standard PyTorch `MultiheadAttention`. For a
verified fused QKV layout pass the group count and rotated prefix per group. The
parametrization stores the reduced vector and inserts zeros for the fused kernel
at execution. It adds reconstruction work.

| Model and CPU precision | Parameters removed | Positions | Largest absolute logit change | Top choice changes |
| ----------------------- | -----------------: | --------: | ----------------------------: | -----------------: |
| GPT-2 FP64              |              9,216 |       256 |                      2.62e-12 |                  0 |
| GPT-2 FP32              |              9,216 |     2,048 |                       0.00188 |                  0 |
| Pythia FP64             |              2,304 |       256 |                      2.80e-11 |                  0 |
| Pythia FP32             |              2,304 |     2,048 |                       0.02234 |                  0 |
| Pythia FP16             |              2,304 |     2,048 |                           3.0 |                131 |

These runs used PyTorch scaled dot product attention (SDPA), with two CPU
threads. Each model read the first indicated number of tokens of
[Inference from Similarity](../../../inference.md), in independent 64-token
contexts, four per batch. Top choices compare next-token predictions on the same
prefixes. A separate Pythia FP16 eager-attention diagnostic produced nonfinite
logits at every baseline position, so it has no valid comparison. See the
[full counts](language.csv). For the comparison Transformer, omitting 64 key
biases changed thousands of logits without a sign change on these tests. See
[results](experiment.csv).

## Reproduction

From the repository root with the pinned PyTorch 2.16 CPU environment, run

```sh
uv run --locked --group inference python -m unittest ai.inference.compression.structural.test_structural
uv run --locked --group inference python -m ai.inference.compression.structural.experiment
uv run --locked --group inference python -m ai.inference.compression analyze /path/to/model.safetensors --structural --detail
```

For the [language experiment](language.py), use the local directories `gpt2/`
and `pythia/` containing the original `config.json`, `tokenizer.json` and
`model.safetensors`. We used
[GPT-2](https://huggingface.co/openai-community/gpt2/tree/607a30d783dfa663caf39e06633721c8d4cfcd7e)
and
[Pythia-70m](https://huggingface.co/EleutherAI/pythia-70m/tree/a39f36b100fe8a5377810d56c3f4789b9c53ac42).
The feed-forward scan also used
[SmolLM2-135M](https://huggingface.co/HuggingFaceTB/SmolLM2-135M/tree/93efa2f097d58c2a74874c7e644dbc9b0cee75a2).

```sh
uv run --locked --group inference --with transformers==4.57.3 --with safetensors==0.7.0 python -m ai.inference.compression.structural.language /path/to/weights
```
