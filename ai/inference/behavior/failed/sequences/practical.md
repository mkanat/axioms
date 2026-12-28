# A practical check before removing an output weight

**Check the next-token decision directly.** A proposed edit can preserve every
word and phrase comparison in a test and still change the model's answer. The
Similarity judgments alone cannot certify that a weight is safe to remove.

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

[Measured cases and the link to inference from Similarity](weights.md) ·
[Reproduction commands](reproduce.md#remove-one-weight) ·
[Archived method for screening a whole output row](../../../compression/archive/output-weight-screen.md)
