# Can Similarity inference eliminate neural network weights?

[Inference from Similarity](../../../inference.md) tells us which judgments
follow from other judgments. Can a smaller set of weights give all the same
answers? We tested this on Pythia-70M, two SmolLM2 models and GPT-2.

**We found no general way to shrink a language model while guaranteeing all of
its behavior.** For a fixed set of token comparisons, we can keep a smaller set
of answers and [produce a proof for each omitted answer](tokens/particular.md).
We can also test whether preserving those answers suffices for a particular
model behavior.

## What did we compress?

[Tokens](tokens/) and [attention](attention/) reduce the information needed to
reproduce fixed tables of answers. [Identification](identification/) and
[limits](limits/) explain what that tells us about the weights.

[The failed compression attempt](failed/) reconstructed weights exactly but did
not improve on direct encoding. The [archive](archive/) contains a weight
removal check that works without Similarity judgments.

[Model behavior](../behavior/) covers the separate question of what the
comparisons mean. The examples below show why that matters for compression.

## Which answer can we infer?

In `the quick brown fox`, `quick` is closer to `the` than to `fox` by
[word position](../behavior/failed/sequences/). For a separate test we measured
how the words affect one another's probabilities.
[Removing one Pythia weight](../behavior/failed/sequences/weights.md) preserved
all 375 group judgments tested in a five-word sequence and its subsequences
while changing a next-token choice.
[The practical check](../behavior/failed/sequences/practical.md) shows what this
means for evaluating a proposed removal.

Suppose the three Entities are bank, lender and shore. In Pythia-70M, lender
favors bank over shore, and shore favors bank over lender. Those answers leave
bank's own choice open. Ask about saving money and bank favors lender. Ask about
flowing water and it favors shore.

In the first context we can infer lender's answer. In the second we can infer
shore's. The two contexts retrieve precisely the same input row for bank.
[The experiment](../behavior/failed/senses/triple.md) shows the two proofs and
finds a minimum of two retained bank input weights when the others are set to
zero.
[Moving the origin](../behavior/failed/landmarks/coordinates.md#moving-the-origin-inside-pythia)
reduces this minimum to one while preserving the unedited choices.
[The word sense tests](../behavior/failed/senses/) look at a different question.
Can individual coordinates distinguish uses of the same token in context?

What if a word in context is a **Collection** of two fixed Entities?
[Three answers can then force a fourth](../behavior/failed/landmarks/). Across
four models, we asked 1,879 of 3,440 restricted questions and inferred the rest.
A separate run checked every answer. Six predictions failed. Those failures rule
out the proposed interpretation for some sets of prompts.

[The shortest proof](tokens/particular.md) of any inferrable answer in a
complete universe of $n$ Entities needs at most $n-1$ other answers. We prove
the bound is tight, check every three- and four-Entity universe and measure
proof lengths on actual token tables. This is a limit on the length of a proof
once found. It leaves open how many questions we must ask to discover the proof.

## What does a token's answer mean?

| Observation                                                                            | What we found                                                                                                                                                                                                                         |
| -------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [An input vector is closer to one token than another](tokens/)                         | For 15 tokens, 160 to 167 measured judgments determine all 1,365. Embeddings trained from these judgments in seven or eight dimensions reproduce every answer.                                                                        |
| [One occurrence of a word is nearer to another occurrence](../behavior/failed/senses/) | Withholding all answers at one occurrence at a time, 333 of 576 comparisons followed from the other anchors. All matched the geometry and 320 matched the intended word sense.                                                        |
| [A token attends more strongly to another token](attention/)                           | In one Pythia head, 297 judgments imply all 1,220 stable choices. Other heads gave contradictions.                                                                                                                                    |
| [The model chooses between proposed next tokens](../behavior/failed/judgments/)        | SmolLM2-135M matched 154 of 172 predictions in both display orders. On [another 15 words](../behavior/failed/judgments/replication.md) it matched 152 of 166. Only 99 of these predictions held across both wordings and both orders. |

An [evidence CSV](tokens/evidence/) lists the minimum premises for one geometric
task. The [prompt CSVs](../behavior/failed/judgments/replication.md) record the
model's actual choices under specified prompts. We compare logits before
sampling. A changed winner by itself tells us nothing about which answer is
better.

## When is it safe to leave weights out?

We used three checks throughout.

1. **Which premises remain?** A forced answer must hold in every consistent
   completion. Several individually inferrable answers can depend on one
   another. Test the proposed omissions together.
2. **What must the network return?** A small layer can answer the
   [specified distance comparisons](tokens/#learning-from-the-judgments-alone)
   directly. But [one reflection](../behavior/failed/witness/) preserves all
   input and output token distances while changing Pythia's unrestricted next
   token from ` dog` to ` car`. No amount of deduction from those distances
   alone can distinguish the two states.
3. **What information remains?** In [the recovery experiment](failed/recovery/)
   we removed 15 complete input rows, then used known reference vectors,
   geometric judgments and the binary16 grid to prove all 7,680 missing weights.
   The restored input table matched byte for byte. The stored judgments cost
   more than the missing rows.

[The identification argument](identification/) separates the order of
differences from their numerical values. [The counting example](limits/) shows
why a vanishing fraction of necessary judgments need not give a corresponding
reduction in weight bits.

## Try a deduction

From the repository root, this command reads Pythia's saved token premises,
shows a proof and fits a small table. It needs no original checkpoint.

```sh
uv run --locked --group inference python -m ai.inference.experiments.compression.tokens.learn ai/inference/experiments/compression/tokens/evidence/pythia.csv --ask cat dog car
```

Each experiment links to its code, input requirements and reproduction commands.
The unit tests also run without downloading model weights.

```sh
uv run --locked --group inference python -m unittest $(find ai/inference/experiments/compression -name archive -prune -o -name 'test_*.py' -print | sort)
```
