# A practical check before removing an output weight

**Check the next-token decision directly.** A proposed edit can preserve every
word and phrase comparison in a test and still change the model's answer. We
found a cheap way to screen a whole output row for this failure on fixed
prompts. We found no way to guarantee unchanged capability on arbitrary inputs.

## A removal that looked safe

In Pythia-70M we set `embed_out.weight[21205, 173]` to zero. This is one number
in the output row for the token ` gentleman`. On `the quick brown fox gentleman`
the edit preserved all 375 comparisons we tested between groups of words across
every subsequence. Those comparisons measure how removing one group affects
another's log probability. Simple distances in word order would stay fixed under
any weight edit.

The edit still changed two decisions.

| Input                                                | Question                                      | Original  | Edited |
| ---------------------------------------------------- | --------------------------------------------- | --------- | ------ |
| `the`                                                | Which scores higher, ` gentleman` or ` fox`?  | gentleman | fox    |
| `the quick brown fox gentleman, the quick brown fox` | Which token scores highest in the vocabulary? | gentleman | comma  |

On the second input the probability of ` gentleman` fell from **21.60% to
1.05%**. We compared logits before sampling. Restoring the weight restored the
measurements. In a sweep of the row, 21 of 512 individual removals preserved all
375 comparisons. Ten of those 21 changed the second answer.

We selected this example to expose a failure. These counts describe one row and
one repetition prompt. They give no general failure rate or assessment of which
continuation is better.

## How to screen a whole row with one forward pass per prompt

This works when the output matrix is a separate linear layer. Save its input
vector $h$ and its output logits $z$. For token $t$, find the highest competing
logit $m=\max_{u\ne t}z_u$. For each candidate column $j$, compute

$$
g_j=z_t-m-W_{tj}h_j.
$$

Zeroing that one entry changes only the logit for $t$. A positive $g_j$ makes
$t$ the winner, a negative value leaves the best competitor ahead, and zero
gives a tie. Compare with the original margin $z_t-m$. In the repetition example
it went from $+0.4485$ to $-2.8079$.

This screens all 512 candidates from the same saved values. We checked the
shortcut against separate full-model runs. Both methods counted 479 winner
changes on the ` gentleman` prompt and 443 on the corresponding ` tells` prompt
in 64-bit arithmetic.

Use this to **reject** a proposed removal when a required answer changes. Verify
close calls in the deployment precision. Evaluate combined edits together. The
formula assumes the edit leaves $h$ unchanged, which can fail for tied input and
output weights or earlier layers. Even an unchanged winner can hide a changed
probability distribution.

[Measured cases and the link to inference from Similarity](weights.md) ·
[Reproduction commands](reproduce.md#remove-one-weight)
