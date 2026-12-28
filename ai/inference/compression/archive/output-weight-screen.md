# How to screen a whole output row with one forward pass per prompt

To test removing one weight at a time, check whether the highest-scoring token
changes on a fixed prompt. The calculation uses the final linear layer. It
requires no comparisons of word or phrase Similarity.

This works when the output matrix is a separate linear layer. Save its input
vector $h$ and its output logits $z$. For token $t$, find the highest competing
logit $m=\max_{u\ne t}z_u$. For each candidate column $j$, compute

$$
g_j=z_t-m-W_{tj}h_j.
$$

Zeroing that one entry changes only the logit for $t$. A positive $g_j$ makes
$t$ the winner, a negative value leaves the best competitor ahead, and zero
gives a tie. Compare with the original margin $z_t-m$. In the
[Pythia repetition example](../../behavior/failed/sequences/practical.md#a-removal-that-looked-safe)
it went from $+0.4485$ to $-2.8079$.

This screens all 512 candidates from the same saved values. We checked the
shortcut against separate full-model runs. Both methods counted 479 winner
changes on `the quick brown fox gentleman, the quick brown fox` and 443 on
`the quick brown fox tells, the quick brown fox` in 64-bit arithmetic.

Use this to **reject** a proposed removal when a required answer changes. Verify
close calls in the deployment precision. Evaluate combined edits together. The
formula assumes the edit leaves $h$ unchanged, which can fail for tied input and
output weights or earlier layers. Even an unchanged winner can hide a changed
probability distribution.

[Reproduce the full-model checks](../../behavior/failed/sequences/reproduce.md#remove-one-weight)
