# Can token attention choices be deduced?

In Pythia-70M, one attention head made **1,220** strict token choices that
survived swapping the candidates. **297** of those judgments force all 1,220
under [Inference from Similarity](../../../../inference.md). Other heads gave
contradictions even on choices that survived the swap.

## What is the question?

The Entities are [15 single tokens](../../behavior/failed/judgments/words.py).
For each anchor $A$ and alternatives $B,C$, we feed the model ` B C A` and
` C B A` with a space before each word. We check the token IDs. In each head, we
ask which earlier token has the higher attention score from the final token's
query. For instance, in ` dog human cat` we compare the scores from cat to dog
and from cat to human.

This tests a proposed reading of the head's behavior. Attention can depend on
position and context. Its stronger connection need not mean that the words are
semantically closer. The [script](verify.py) captures the actual scaled, masked
scores entering softmax, checks that normalization reproduces every returned
attention tensor, and compares the scores directly. The anchor's own score stays
in the forward pass.

## Does reversing the alternatives keep the answer?

[Selection](../../../../../space/space_from_reason_alone.md) requires the answer
to depend on which tokens are offered, independently of their order. There are
1,365 questions per head and two displays per question. The
[FP32 results](heads.csv) cover all 48 heads. Layer and head indices start at
zero.

| Across 65,520 head-question pairs                           |  Count |
| ----------------------------------------------------------- | -----: |
| Same token strictly wins both displays, called stable below | 32,388 |
| First position wins both displays                           | 14,562 |
| Second position wins both displays                          | 18,511 |
| Exactly tied scores in at least one display                 |     59 |

Every head violated Selection at least once. Layer 2 head 1 always chose the
second position. In ` dog human cat` it chose human, and in ` human dog cat` it
chose dog. We set aside position changes and numerical ties. A numerical tie
alone supplies no premise about semantic equality.

## What can the stable answers force?

We [withhold each anchor in turn](../../behavior/failed/judgments/analyze.py).
Only the two other anchors' judgments can supply premises. We count a prediction
when those premises permit exactly one answer and the target is stable. There
were **4,498 agreements and 510 contradictions**. Another 1,056 predictions had
no stable target to check. These are conditional checks on a fixed sample.

In layer 0 head 3, dog favors cat over human, and human favors dog over cat. So
$d(\text{cat},\text{dog}) < d(\text{dog},\text{human}) <
d(\text{cat},\text{human})$, where $d$ denotes the proposed common ordering of
pair differences. This forces cat to favor dog. The head does so in both orders.

In layer 0 head 2, dog favors desk over car, and car favors dog over desk. That
would force desk to favor dog. The observed winner at desk is **car** in both
orders. Each of the six displays has a score gap above 1.34. This is one of 170
circular triples among 4,668 complete stable triples. Each such circle produces
three contradictory predictions.

Even individually valid triples can be incompatible. In layer 0 head 0, take
apple ($A$), orange ($O$), desk ($D$) and moon ($M$). All twelve judgments are
stable. Each triangle admits an ordering and each anchor separately ranks the
others consistently. But four of the judgments together require

$$
AM < AO < OD < DM < AM.
$$

Of 3,105 complete four-token cases whose four triangles pass, 55 have no common
ordering. In 53 of those, each anchor alone is consistent. Across all 15 tokens,
32 of 48 heads have no common ordering even after filtering. An FP64 rerun gave
zero score ties, the same counts of 170 circular triples and 55 four-token
contradictions, and 33 inconsistent heads. The pinned model normalizes scores in
FP32 in both runs.

## What could we actually omit?

Layer 0 head 3 admits a shared ordering of its stable judgments. We keep a
[minimum subset of them](../tokens/basis.py) and rebuild the ordering
constraints from those premises alone. We check reachability in both directions
for every question, including the ones set aside.

| Inference allowed                     | Premises | Stable answers deduced | Questions left open |
| ------------------------------------- | -------: | ---------------------: | ------------------: |
| Reason at each anchor independently   |      325 |                    895 |                 145 |
| Share pair differences across anchors |      297 |                    923 |                 145 |

For all 145 open questions the head chose the first position in both displays.
**Choose the first position when unresolved** is an extra observed rule.
Combining it with either set of premises reproduced all 2,730 displayed choices.
For a fixed head, word list and decoder, a 1,365-bit premise mask, one direction
bit per retained premise and one default position bit cost 1,691 bits with
independent anchors or 1,663 with shared differences. The latter saves 28 bits
under this accounting. Storing every strict displayed choice directly would use
2,730 bits.

Only four heads passed this full replay, including the head that always chose
the second position. A consistent subset alone gives no such guarantee. In layer
3 head 7, the premises also forced selections for 313 questions outside the
stable subset. The head chose different tokens across orders on those questions.
The `outside` column records this check.

These are exact results for a finite table of choices. The procedure needs both
orders to find the stable subset. It recovers neither the numerical attention
weights nor the head's output vectors, and gives no guarantee on new tokens or
contexts.

## Reproduce

Set `PYTHIA` to the
[pinned local checkpoint directory](../../behavior/failed/witness/). From the
repository root run

```sh
uv run --locked --group inference --with transformers==4.57.3 \
  --with tokenizers==0.22.2 --with safetensors==0.7.0 \
  python -m ai.inference.experiments.compression.attention.verify "$PYTHIA"
uv run --locked --group inference python -m unittest ai.inference.experiments.compression.attention.test_verify
```

The first command emits per-head CSV on stdout and example scores on stderr.
Each line of scores gives the layer, head, anchor, two candidates, then two
score pairs in display order. Add `--float64` for the precision check. Both runs
use four CPU threads and eager attention.
