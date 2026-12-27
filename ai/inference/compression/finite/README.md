# Exact compression on a finite input domain

The [compiler](compiler.py) can replace a trained network with a smaller
function when the deployment inputs are finite and small enough to exhaust. It
reconstructs a candidate from the serialized bytes, compares **every supported
output bit** against the source, and rejects the candidate if any bit changes or
either size measure fails to shrink. This preserves inference on the specified
domain. It does not preserve gradients, the ability to keep training, or
behavior on other inputs.

## Measurements

We used frozen FP32 weights on one Ryzen 9950X CPU thread with PyTorch
2.16.0+cpu. Each row includes **all** remaining model tensors. File size uses
the same `torch.save` container for both states, including the reduced model's
domain and index metadata. Neither side includes Python code or PyTorch.

| Model and replacement                      |  Cases | State bytes before → after | File bytes before → after | µs per request before → after |
| ------------------------------------------ | -----: | -------------------------: | ------------------------: | ----------------------------: |
| Paired scorer, cached scores               | 9 rows |                 1,348 → 36 |             4,053 → 1,641 |                   13.7 → 17.6 |
| Original Transformer, logit lookup         | 16,384 |            72,708 → 65,536 |           81,618 → 67,241 |                   62.9 → 14.0 |
| Small Transformer, logit lookup            |  4,096 |             68,868 → 9,216 |           77,778 → 10,921 |                   68.9 → 16.6 |
| Small Transformer, first-layer projections |  4,096 |            68,868 → 62,084 |           77,778 → 69,723 |                   64.6 → 74.8 |

Latencies include the compact input checks. We timed the same single request
after ten warm-ups, taking the median of nine runs of 100 calls. Compilation and
exhaustive verification took about 2.5 seconds for the original Transformer and
0.6 seconds for each small Transformer replacement. The projection table saved
space but cost time. The scorer baseline already cached its outputs, making a
comparison against rerunning the network on every request misleading.

## What is guaranteed?

**Paired scorer.** We captured the trained [337-weight MLP](../../neural/) from
seed 0. Its reference inference computes nine scores together for all pairs of
signs in $\{-1,0,1\}^2$. A histogram of intermediary observations multiplies
this score vector. We store the identical nine floats and use the same histogram
and matrix product. This covers arbitrary numbers of intermediaries under the
same pooling computation. All 10,000 additional test logits matched bit for bit.
The compact module takes the original integer `[batch, rows, 2]` observations.
Its 36-byte score vector is exactly what the previous experiment already used at
inference.

**Transformer.** We used the [two-layer comparison model](../../transformer/)
with mixed training and seed 11. Each request is one CPU int64 tensor of shape
`[1, 2*k, 2]`. Each fact lists the winner, then the loser. The first $k$ facts
compare target 0 with an opponent and the next $k$ compare target 1 with an
opponent. Opponent IDs run from 2 through $m+1$. Repeats and inconsistent
sequences are included. There are $(2m)^{2k}$ inputs.

- The original model trained with $m=64,k=8$. Only the short request service
  $m=64,k=1$ compressed by lookup. The full training length alone gives
  $128^{16}$ possible sequences. The first-layer projection table would require
  24,576 floats to replace just 3,232.
- We trained the same architecture with $m=4,k=2$ and compiled that entire
  request domain. Exchanging the first two facts preserved every output bit. The
  compiler kept the 36 unordered possibilities for that pair, including ties,
  and all 64 ordered possibilities for the last two facts, giving 2,304 logits.
  It rejected the second swap after finding differing bits. The
  [indexer](compiler.py) tests disjoint adjacent swaps in each target's group.
  It makes no claim to find all symmetries.
- A separate candidate keeps both attention layers and replaces the initial
  normalization and query, key and value projections with a 16-token table. Each
  entry stores 96 floats including the scaling of the query. This candidate also
  passed exhaustive end-to-end verification. It retains the same restricted
  input contract.

**Floating-point counterexamples.** Separate MLP calls changed 3 of 9 scores.
Combining all original Transformer requests into one batch changed 13,037 of
16,384 logits. Using the small projection table for two-fact requests changed 40
of 64 logits. The largest errors were respectively $2.38\times10^{-7}$,
$5.72\times10^{-6}$ and $1.19\times10^{-6}$. No predicted class changed in these
checks. Class accuracy would have missed every violation.

**Replication.** For seeds 12 through 15 both small Transformer replacements
again preserved all 4,096 logits per seed. The same positional symmetry gave
2,304 table entries each time. The unsupported two-fact control changed 48, 49,
50 and 44 of 64 logits respectively, with no changed decisions.

Each Transformer call must return a CPU float32 tensor of shape `(1,)`. The
compiler checks that contract before copying each score. The guarantee assumes a
deterministic, stateless reference whose answer depends only on the input values
and shape. Models that inspect strides, aliases, storage addresses or other
execution state are outside this contract. Use evaluation and inference mode on
the same CPU backend with the same precision, math settings, thread count and
invocation shapes. Reverify when these change. The default exhaustive budget is
65,536 cases.

## Run from the repository root

```sh
uv run --locked --group inference python -m unittest ai.inference.compression.finite.test_compiler
uv run --locked --group inference python -m ai.inference.compression.finite.benchmark --out tmp/finite-models
```

The optional output directory must be new. The [benchmark](benchmark.py) trains
all three models, serializes and reloads the replacements and reports the
controls. Add `--replicate` to rerun the four extra seeds without saving
additional files. A different backend may reject a projection rewrite.

For a frozen, locally trained `Comparisons` instance named `model`, the
following creates a verified replacement. Use `project=True` in `compile_model`
to try a projection lookup instead. For the paired scorer use
`compile_model(model)` with the paired row network itself.

```python
import torch
from ai.inference.compression.finite.compiler import Domain, compile_model, load, verify

torch.set_num_threads(1)
model.eval()
blob = compile_model(model, Domain(opponents=64, k=1))
compact = load(blob)
verify(model, compact)
with torch.inference_mode():
    logit = compact(torch.tensor([[[0, 7], [7, 1]]]))
```

Use `load(path.read_bytes())` for locally generated artifacts. A logit table
stores outputs of the trained network. No labels from the training set or
external ranking oracle enter the compiler.
