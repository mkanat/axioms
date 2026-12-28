# Which of a trained ranker's judgments are forced?

[Inference from Similarity](../../../../../inference.md#the-upper-bound-for-necessary-questions)
uses Transitivity for one fixed anchor. If $AB < AC$ and $AC < AD$, then
$AB < AD$. Here the anchor is one person. The question is which of two sushi
items the network chooses for that person. We test just this ordering rule. We
make no assumption that different people's preferences agree.

For user 0 of the first trained score model, the network chose item 5 over 3 and
3 over 0. Those two answers force 5 over 0. Here are all nine retained judgments
for that user, with each consecutive pair read as one premise.

```text
5 > 3 > 0 > 6 > 8 > 4 > 9 > 1 > 7 > 2
```

[The reduction](catalog.py) takes only the network's winners. It inserts each
item before the first one it beats. Every adjacent pair is therefore an actual
judgment. It checks each longer path against the network, rejecting the whole
model if any conclusion conflicts. For example, the first pair model gave user 4
the cycle $6 > 0 > 1 > 6$. Applying Transitivity to its first two answers would
change its third.

For an accepted model, `proof(chain, left, right)` returns the path from winner
to loser using only retained premises. Each omitted judgment follows by repeated
Transitivity. Each retained judgment is necessary given these questions alone.
Swapping two neighbors changes only their mutual comparison and leaves another
valid order.

## Exhaustive check

We used [Toshihiro Kamishima's SUSHI survey](https://www.kamishima.net/sushi/)
set A (KDD 2003, pp. 583–588), with 5,000 people and ten items. Each model
trained on 36 of the 45 pairs per person. The remaining nine measure agreement
with the survey. The preservation check covers **all 45**, including mistakes.
It compares the endpoints and every step of every proof with the frozen model's
answers, and checks the reverse presentation too. The lower item ID wins a zero
logit.

| Seed | Score model held-out accuracy | Score model users with cycles | Pair model held-out accuracy | Pair model users with cycles |
| ---: | ----------------------------: | ----------------------------: | ---------------------------: | ---------------------------: |
|    0 |                        79.47% |                             0 |                       78.93% |                        1,272 |
|    1 |                        80.99% |                             0 |                       79.79% |                        1,244 |
|    2 |                        79.72% |                             0 |                       79.16% |                        1,114 |

The score model subtracts two learned scalar scores, so we expect an order. The
pair model applies a nonlinear interaction before the output layer. All three
pair models were rejected. Each accepted model kept **45,000 judgments** and
recovered the other **180,000** with zero changed winners.

## What was removed

The original network and all nonconsecutive answers can be discarded for these
fixed winner queries. We queried all 225,000 winners to find and verify the
premises. The reduction replaces the network for this task without identifying
any particular redundant weight. The proof cannot reconstruct the original
weights, logits, confidence, or answers about new people or items.

Identifying the premises costs space. For each user we store the ten item IDs in
order, one byte each. The resulting 50,000 bytes use the user ID as the row
index and assume a known row length. The network had 322,816 bytes of binary32
parameters. A direct table at one bit per winner would use only 28,125 bytes.
These counts exclude code and the shared mapping of IDs. The gain here is a
minimal set of judgments with checkable proofs. Removing 80% of the judgments
did not beat a direct bit table in bytes.

## Reproduce

Use a research copy of the original survey archive. The
[experiment](experiment.py) uses one CPU thread and matches training samples and
initialization within each seed. The [tests](test_catalog.py) check all 1,024
assignments on five items, including direct witnesses for every rejection.

```sh
uv run --locked --group inference python -m ai.inference.experiments.behavior.archive.semantic.experiment --sushi tmp/sushi3-2016.zip
python3 -m unittest ai.inference.experiments.behavior.archive.semantic.test_catalog
```
