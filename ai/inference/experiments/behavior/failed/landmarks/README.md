# Is a word in context a Collection?

Can we use
[Inference from Similarity](../../../../../inference.md#discovering-a-particular-answer)
to predict one model choice from three others, without interpreting a single
neural network weight?

Consider four prompts to Pythia-70M of the form “In the context of {cue}, the
word {word} is most similar to”. For each, compare the next-token logits of
` lender` and ` shore`. Neither candidate appears in the prompt. Nothing is
sampled.

| Context           | `bank` | `item` |
| ----------------- | ------ | ------ |
| saving money      | lender | shore  |
| taking out a loan | **?**  | lender |

Suppose each anchor is the Collection of two fixed Entities, the context and the
word. The alternatives stay fixed. **The missing answer has to be lender.** In
the first row, `bank` is farther toward lender than `item` is. Moving both words
to the second context preserves that order. Pythia chose lender in both
[this wording and a second one](../senses/triple.md).

The hypothesis about the anchor is ours. The paper leaves us free to choose the
Entities. If we instead treat every occurrence as a separate Entity, the three
answers above leave the fourth open.

## Why does the fourth answer follow?

In the
[Euclidean representation](../../../../../../space/space_from_reason_alone.md#371-the-euclidean-representation-theorem),
put shore at $-1$ and lender at $+1$ along their line. Let $w(X)$ be the signed
position of $X$ projected onto this line. A mark favors lender exactly when its
position is positive. The mark of a Collection is the midpoint, so

$$
w((C,W)) = \frac{w(C)+w(W)}2.
$$

The question therefore compares the word position $w(W)$ with the context
threshold $-w(C)$. The three answers give the chain

$$
w(\text{bank}) > -w(\text{saving money}) >
w(\text{item}) > -w(\text{taking out a loan}).
$$

This argument works in any number of dimensions. It uses no assumption about how
a transformer computes a logit or about the distances between its hidden states.
It does assume that the same two reference Entities apply throughout a table.

## How can we tell when the interpretation fails?

An exchange of both winners is impossible under this hypothesis. Here are four
actual SmolLM2-135M answers with the same prompt and options. Parentheses give
the lender logit minus the shore logit.

| Context                   | `boat`          | `ship`          |
| ------------------------- | --------------- | --------------- |
| monthly mortgage payments | lender (+0.228) | shore (−0.143)  |
| a credit union            | shore (−0.217)  | lender (+0.365) |

The first row requires $w(\text{boat})>w(\text{ship})$. The second requires the
reverse. These deliberately broad combinations can sound odd. We are checking
the consistency of the choices. The test gives no reason to call either answer a
better continuation.

For a **complete table of strict answers**, this is the only obstruction.
Collect the contexts in which each word favors lender. Two sets that each
contain a context missing from the other give exactly the exchange above.
Otherwise the sets are nested. Order the words by set size. Every context then
has a single cut between the words favoring shore and those favoring lender. Put
its threshold at that cut. This constructs a drawing. Distinct Entities with the
same projected position can have different perpendicular coordinates.

We can now apply the paper's chain test. For a consistent table, order the word
positions and context thresholds by the measured inequalities. Keep the edges
with no alternative path. Each is Necessary within this family of questions.
Removing one leaves its two endpoints unordered, so we could reverse them in a
compatible ordering. The retained edges force all the others together. The
[tests](test_choices.py) check every one of the 512 three-by-three tables
against all orders of six values. Exactly 230 are possible.

## How often does it work?

We used the [ten contexts](../senses/triple.md), 43 single-token anchors and two
wordings, each treated separately. Form 0 ends in “most similar to” and form 1
in “closer in meaning to”. The [saved choices](topics.json) include the prompts,
word order and one letter per comparison. `L` means lender and `S` means shore.
They come from full forward passes through the checkpoints.

**Minimum** counts the premises needed after seeing a consistent table.
**Asked** counts actual forward passes in a separate run. For each new context
the [program](choices.py) groups words by how often they favored lender in
previous rows. A higher count entails a higher position under the hypothesis. It
asks a word in the middle group. If that word favors lender, all higher groups
must too. If it favors shore, all lower groups must too. Words with the same
count still require separate consideration.

| Model                 | Form | Exchanges |      Minimum | Asked of 430 | Inferred | Wrong inferences |
| --------------------- | ---: | --------: | -----------: | -----------: | -------: | ---------------: |
| Pythia-70M            |    0 |         3 | inconsistent |          193 |      237 |                3 |
| Pythia-70M            |    1 |         7 | inconsistent |          204 |      226 |                1 |
| SmolLM2-135M          |    0 |         3 | inconsistent |          180 |      250 |                2 |
| SmolLM2-135M          |    1 |         0 |           90 |          146 |      284 |                0 |
| SmolLM2-360M-Instruct |    0 |         0 |          215 |          381 |       49 |                0 |
| SmolLM2-360M-Instruct |    1 |         0 |           91 |          298 |      132 |                0 |
| GPT-2                 |    0 |         0 |          192 |          246 |      184 |                0 |
| GPT-2                 |    1 |         0 |          157 |          231 |      199 |                0 |

The program asked **1,879 of 3,440** questions. A separate exhaustive run
matched **1,555 of the 1,561** skipped answers. Five misses involved “a credit
union” with `car`, `bear`, `hat`, `bed` or `boat`. The sixth involved “monthly
mortgage payments” with `lake`.

Five tables were consistent and three had exchanges. Discovering an exchange
requires observing choices that the program might skip. Even one wrong inference
rules out a guarantee of exact behavior. These are overlapping comparisons from
an exploratory experiment. We developed the prompts, controls and algorithm on
these data.

On just `bank`, `word` and `item`, both Pythia tables were consistent. For each,
12 answers suffice to describe all 30. Replaying the program on this smaller set
took 21 queries. On the other three models all three words made the same choice
within each context. All 30 answers were Necessary there.

## What if we hide just one answer?

We also tried the three-premise rule on every missing cell separately, supplying
all other answers. We abstained if there was no such chain or if chains
disagreed. Across the eight tables, there were 2,502 predictions, including
2,475 matches. On the same cells, taking the majority of the other words in that
context gave 2,350 matches. Taking the majority of the other contexts for that
word gave 1,102. These counts measure local predictions. The inconsistent tables
admit no single drawing of all the answers.

As a separate check, we used 24 [existing prefixes](../senses/) for each of six
ambiguous words. We put the phrase in quotes, asked about its last word and
repeated with `word` and `item` in that position. Pythia gave exchanges for
`chair` in form 0 and `train` in form 1. Ten of the twelve tables were
consistent. For `bank` it chose shore every time in both forms. Consistency
alone can be uninformative.

## What do the weights mean?

- [Changing coordinates](coordinates.md) changes which weights survive a
  deletion test even when every Similarity answer stays the same. The effect
  already occurs in a five-row table with no transformer.
- [Measuring a named contrast](measurement.md) gives a number with an explicit
  meaning from Collection comparisons alone. In Pythia, replacing `word` with
  `bank` can move an occurrence in either direction along the same contrast.

## Reproduce

From the repository root, replay all eight tables using only the saved
decisions. The columns after `errors` report the separate one-cell test,
including conflicting predictions and the two majority baselines.

```sh
python3 -m ai.inference.experiments.behavior.failed.landmarks.choices --replay
```

For the [checkpoint experiment](probes.py), use the four
[local directories](../../../compression/tokens/#reproduction), including each
model's `config.json`. All models receive the same plain completion prompts.
Each run uses one unpadded input at a time in evaluation mode on four CPU
threads. The adaptive file has `null` for every prompt the network skipped.

```sh
for model in pythia smol instruct gpt2; do
  uv run --locked --group inference --with transformers==4.57.3 --with safetensors==0.7.0 python -m ai.inference.experiments.behavior.failed.landmarks.probes "$model" --survey > "$model-survey.jsonl"
  uv run --locked --group inference --with transformers==4.57.3 --with safetensors==0.7.0 python -m ai.inference.experiments.behavior.failed.landmarks.probes "$model" > "$model-full.jsonl"
  python3 -m ai.inference.experiments.behavior.failed.landmarks.choices --audit "$model-survey.jsonl" < "$model-full.jsonl"
done
```

The audit verifies the query schedule and every measured gap. It prints the
exact prompts for the missed comparisons. Add `--phrases` to both model runs to
include the twelve Pythia phrase tables. Add `--float64` to both to repeat in
higher precision. Only one of the 3,440 topic choices changed between binary32
and binary64. On `coat` with “a credit union”, form 1, Pythia's margin changed
from $+0.00037$ to $-0.00567$. That table then had eight exchanges and still one
wrong inference. No phrase choice changed.
