# Can we reuse the deduction when the wording changes?

If the Entities are concepts, then changing the wording while keeping the anchor
and alternatives fixed is a useful test. Can we omit the target judgment in both
versions of the prompt?

## Test fixed after the first experiment

The first [experiment](README.md) used 15 concepts. We chose another 15 before
querying them, in [this order](words.py).

```text
horse mouse bear bread rice cheese boat ship plane shirt hat coat rain snow wind
```

The second prompt is

```text
Is cat more similar to dog or to human? Give only the chosen word. If the two are equally similar, say equal.
```

Use the same three models, suffixes, chat settings and candidate scoring in
[all four combinations](ask.py) of tokens and wording. Ask all 1,365 questions
in both presentation orders per combination.

For each set of concepts, predict the answer at A from B and C in the original
wording alone. Require each premise to survive the swap. Predict only if the
General Rules of Favor and Equality permit exactly one answer. Freeze the set of
predictions before scoring any targets. Count matches to both displays in the
original wording, both in the second wording, and all four together. Keep
unstable targets in the denominator. Also report the narrower test where the two
premises themselves agree in all four presentations.

Compare to two other ways of defining Similarity, Euclidean distance and cosine
similarity in the input token table. Score the same questions. These measures
use static weights while the deductions use two observed judgments. Report the
subset with a strict prediction separately since the rules can predict `equal`.
Count exact ties for the largest candidate logit as abstentions.

Results are descriptive. The questions share tokens, triples and premises, and
this second wording only tests one paraphrase.

## Results

We
[recorded this test](https://github.com/mkanat/axioms/blob/940e9b9144050ae4bf57fa70f93f3d97ff35910a/ai/inference/experiments/behavior/failed/judgments/replication.md)
before collecting the three additional sets of responses. There were 32,760
presentations across both word lists, both prompts and all three models. The
saved files are the [original answers](answers.csv), the
[paraphrase](paraphrase.csv), the [fresh tokens](fresh.csv) and the
[fresh tokens with the paraphrase](fresh-paraphrase.csv).

For each prediction method the three numbers give matches in **the original
wording / the paraphrase / both**. Each match requires both candidate orders.
All methods use the same set of targets in a row. The number of predictions is
out of 1,365 per row. Only the original wording's other two anchors may supply
the rule's premises.

| Tokens   | Model                 | Predictions |  Paper's rules | Input Euclidean |  Input cosine |
| -------- | --------------------- | ----------: | -------------: | --------------: | ------------: |
| Original | Pythia-70M            |         290 |  174 / 56 / 41 |    60 / 49 / 36 |  60 / 48 / 36 |
| Original | SmolLM2-135M          |         172 |  154 / 95 / 88 |    95 / 74 / 65 |  88 / 67 / 59 |
| Original | SmolLM2-360M-Instruct |         115 |   87 / 62 / 54 |    31 / 27 / 23 |  38 / 30 / 24 |
| Fresh    | Pythia-70M            |         257 |  149 / 25 / 20 |     19 / 16 / 9 |   19 / 15 / 9 |
| Fresh    | SmolLM2-135M          |         166 | 152 / 101 / 99 |    83 / 62 / 61 | 102 / 78 / 77 |
| Fresh    | SmolLM2-360M-Instruct |         107 |   72 / 81 / 65 |    25 / 28 / 21 |  30 / 33 / 25 |

The two observed judgments were more informative about these targets than either
static metric. For example, on fresh SmolLM2-135M questions the rules matched
152 of 166 in the original wording. Cosine matched 102. That model also
illustrates the cost of assuming the same logical question has the same answer
when phrased differently. Only 99 of the 152 matches survived both orders in the
paraphrase. We would have to ask the model or establish stronger invariance
before dropping the other responses.

### Strict predictions only

We excluded predictions of `equal` using only the premises. The target can still
be `equal`, change with order or abstain. The two SmolLM2-135M rows and fresh
SmolLM2-360M-Instruct row are unchanged since every prediction there was strict.

| Tokens   | Model                 | Predictions | Paper's rules | Input Euclidean | Input cosine |
| -------- | --------------------- | ----------: | ------------: | --------------: | -----------: |
| Original | Pythia-70M            |         145 |  75 / 56 / 41 |    59 / 46 / 36 | 59 / 45 / 36 |
| Original | SmolLM2-360M-Instruct |         108 |  84 / 60 / 53 |    31 / 27 / 23 | 38 / 30 / 24 |
| Fresh    | Pythia-70M            |          76 |  41 / 22 / 17 |     19 / 12 / 9 |  19 / 12 / 9 |

### What if both premises survive the rewording?

We required the two premises, independently, to agree across all four
presentations. This adds observations at B and C. We never filter on A's answer.
All predictions that remained were strict.

| Tokens   | Model                 | Predictions | Paper's rules | Input Euclidean | Input cosine |
| -------- | --------------------- | ----------: | ------------: | --------------: | -----------: |
| Original | Pythia-70M            |          10 |     7 / 8 / 5 |       5 / 6 / 4 |    5 / 6 / 4 |
| Original | SmolLM2-135M          |          20 |  19 / 15 / 14 |    14 / 12 / 11 | 12 / 11 / 10 |
| Original | SmolLM2-360M-Instruct |           8 |     6 / 7 / 5 |       5 / 4 / 4 |    4 / 5 / 3 |
| Fresh    | Pythia-70M            |           2 |     2 / 2 / 2 |       0 / 0 / 0 |    1 / 1 / 1 |
| Fresh    | SmolLM2-135M          |           7 |     7 / 6 / 6 |       5 / 5 / 5 |    4 / 4 / 4 |
| Fresh    | SmolLM2-360M-Instruct |          25 |  15 / 20 / 14 |      9 / 14 / 9 |   8 / 12 / 8 |

This leaves just 72 predictions across the six rows. Forty-six hold in all four
presentations. Even agreement on both premises in both wordings does not
establish that the target is safe to omit.

## Reproduce

Use the [checkpoint directories and package versions](README.md#reproduction).
The [scorer](../../../compression/tokens/alignment.py) reads saved choices and
the local input weights. It ranks cosines exactly by comparing $c|c|$, a
strictly increasing function of cosine $c$ that avoids square roots. To collect
the evidence again, run the loop below. It writes the three additional CSVs to
the working directory. Supply the original answers there as well, then pass that
directory with `--answers` to score all four files.

```sh
uv run --locked --group inference --with transformers==4.57.3 --with safetensors==0.7.0 python -m ai.inference.experiments.compression.tokens.alignment pythia smol instruct
for study in paraphrase fresh fresh-paraphrase
do
  uv run --locked --group inference --with transformers==4.57.3 --with safetensors==0.7.0 python -m ai.inference.experiments.behavior.failed.judgments.ask --study "$study" smol pythia instruct > "$study.csv"
done
```
