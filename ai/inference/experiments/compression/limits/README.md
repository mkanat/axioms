# Does deducing almost every answer imply redundant weights?

**No.** A one-layer network can answer $n$ times as many Similarity questions as
it has binary weights, even when every weight carries independent information.
Here is a family where the fraction of questions needed to recover all answers
is at most $1/n$, yet the worst-case number of bits needed to preserve those
answers is exactly the number of binary weights.

## One question reads one weight

Take $n-1$ ordinary Entities and one reference $R$, for $n \ge 3$. Give each
unordered pair of ordinary Entities an independent weight $w_{ij}\in\{-1,+1\}$.
There are $m=\binom{n-1}{2}$ weights. A linear unit without bias scores a pair
using the one-hot input for its weight. Pairs involving $R$ use the zero vector.
Write $s_{ij}$ for the score. A smaller score means closer, and identical scores
tie.

For each ordinary pair $i<j$, ask whether $i$ is closer to $j$ or to $R$. The
answer reveals $w_{ij}$ since $s_{iR}=0$. Flipping any weight changes its
answer. The $m$ answers recover every score and hence all $n\binom{n-1}{2}=nm$
anchored comparisons.

This decoder knows the three score levels. Under
[the paper's rules](../../../../inference.md) alone, two pairs closer than the
reference could have different lengths. For a certificate using only those
rules, sort the other Entities at each anchor and record the comparisons between
consecutive entries, including ties. Transitivity recovers every comparison at
that anchor. This takes $n(n-2)$ questions overall, a fraction $2/(n-1)$ that
also tends to zero. The certificate specifies the identities of the questions as
well as their answers.

## A lower bound on exact compression

There are $2^m$ distinct answer sets because the reference questions read back
all $m$ signs. Any exact representation must distinguish them, even if we only
preserve the ternary answers. Fix the decoder and $n$, and count all
model-specific bits, including any changes to the decoder, program, index or
metadata. There are only $2^m-1$ binary strings shorter than $m$ bits, even
allowing variable lengths. Some model therefore needs at least $m$ bits. The
packed signs attain this bound.

Individual models can have shorter descriptions. But fewer than a fraction
$2^{-k}$ of the family can have descriptions shorter than $m-k$ bits, for
integer $0\le k\le m$, by the same count.

## Why the scores describe possible distances

Set the squared distances between distinct Entities to $1+s_{ij}/n$. Place $R$
at the origin. Write $W$ for the symmetric matrix of ordinary scores with zero
diagonal and $J$ for the all-ones matrix. The required Gram matrix of the
ordinary points is $G=(I+J-W/n)/2$. Its diagonal is 1 and its off-diagonal
entries give the proposed squared distances. Since $2|x_ix_j|\le x_i^2+x_j^2$,
we have $|x^T W x|\le(n-2)\|x\|^2$. Thus $x^T G x\ge \|x\|^2/n$. Positive
definiteness gives a Euclidean realization in $n-1$ dimensions, as allowed in
the [inference notes](../../../notes/notes.md).

## Exhaustive check

The [PyTorch check](verify.py) evaluates all 32,768 networks at $n=7$. It checks
symmetry and positive definiteness, reconstructs each model ID from its 15
reference answers and verifies both decoders against every one of the 105
questions. Each decoder matched **3,440,640 answers**. The implementation uses
FP32 for convenience, so each row of weights occupies 60 bytes. The independent
information is 15 bits, or two bytes with one padding bit. Packing those signs
removes numerical overhead.

```sh
uv run --locked --group inference python -m ai.inference.experiments.compression.limits.verify
uv run --locked --group inference python -m unittest ai.inference.experiments.compression.limits.test_limits
```
