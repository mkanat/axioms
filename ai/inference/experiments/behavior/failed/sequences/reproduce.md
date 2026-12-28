# Reproducing the word and phrase experiments

## What is saved here?

[`smol-fox.json`](smol-fox.json) and [`pythia-fox.json`](pythia-fox.json)
contain model log probabilities in nats. Each key after the sentence denotes
**which words we removed**. Read it as a sum of position values $1,2,4,8,16$.
For instance, 0 keeps the entire sentence and 6 removes `quick` and `brown`.
These records come from running the models once per shortened input. They
contain no weights.

[`effects.json`](effects.json) records 31 nonempty subsequences per model state
in the [one-weight experiment](weights.md). The outer keys identify the last
word and the output column zeroed, or the original model. Alongside each score
table we saved the winning token IDs on the longer copy prompt, the logit of the
repeated word minus the highest competing logit, and the probability of the
repeated word.

[`orders.json`](orders.json) belongs to the [ordered gain experiment](gain.md).
Each list gives the cuts in ascending order, grouping ties. No probabilities are
needed to replay those decisions.

From the repository root, use Python 3.12 or later.

```sh
python3 -m ai.inference.experiments.behavior.failed.sequences.endings
python3 -m ai.inference.experiments.behavior.failed.sequences.audit
python3 -m ai.inference.experiments.behavior.failed.sequences.contexts
python3 -m ai.inference.experiments.behavior.failed.sequences.explain "the quick brown fox jumped" brown "the quick" "fox jumped"
python3 -m ai.inference.experiments.behavior.failed.sequences.order smol fox quick
python3 -m unittest ai.inference.experiments.behavior.failed.sequences.test_forcing ai.inference.experiments.behavior.failed.sequences.test_sequence ai.inference.experiments.behavior.failed.sequences.test_contexts
```

`explain` accepts individual words and adjacent pairs. Identify repeated words
by position, starting at zero. For example, `@2` names the third word and `@2+2`
names the pair starting there. A proof line compares differences, so `<` means
the first two occurrences are closer. A repeated line in a sum can be shown with
a multiplier. If the question itself is an individual one, the program withholds
that particular comparison.

## Model setup

Use the [four local checkpoints](../../../compression/tokens/#reproduction) in
directories named `pythia`, `smol`, `instruct` and `gpt2`. Include `config.json`
with the weights and tokenizer from the same revision. The [reader](model.py)
checks the pinned weight files. It runs plain text in evaluation mode on four
CPU threads, using unpadded sequences. The instruction model also gets plain
text. We never sample.

We use a single fixed starting token from each model configuration. Its ID is 0
for Pythia and SmolLM2-135M, 1 for SmolLM2-360M-Instruct and 50256 for GPT-2.
There is no added end token. Each word after the first includes the space
preceding it. The reader verifies that the pieces concatenate to the original
token sequence. Even when a word moves to the front after deletion it retains
its original tokens.

Take the log softmax in binary64, adding the log probabilities of the actual
next tokens. Subsequent arithmetic on the recorded probabilities uses exact
integer ratios. This avoids new rounding in comparisons. It cannot undo rounding
in a forward pass or the log probabilities.

Here is a Bash function for the model runs. The directory arguments can be paths
ending in the four names above.

```sh
run_sequence_model() {
  uv run --locked --group inference --with transformers==4.57.3 --with safetensors==0.7.0 python -m "ai.inference.experiments.behavior.failed.sequences.$1" "${@:2}"
}
```

## Remove one weight

[`edit.py`](edit.py) uses Pythia-70M's separate output matrix. All changes are
in memory and are undone after each measurement. The default run checks the
three reported edits, one subsequence per forward pass. It also checks the 26
direct choices in fresh forward passes that end just before the next token.
[`audit.py`](audit.py) replays the results without the checkpoint.

```sh
mkdir -p tmp
run_sequence_model edit pythia --output tmp/effects.json
run_sequence_model edit pythia --precision 32
run_sequence_model edit pythia --precision 16
run_sequence_model edit pythia --sweep
run_sequence_model edit pythia --sweep --precision 32
```

The sweep reruns the model on every edit, batching subsequences of the same
length. It tests all 512 columns of each selected row separately. For each set
of preserved answers it counts how often the direct choice after `the` changed,
how often the highest-scoring set of tokens on the copy prompt changed and how
often both changed. The selected edits reproduced in binary32 and binary64. The
total number of changes to the phrase choice for `tells` was 126 and 127
respectively. The counts in the table of preserved answers were the same.

Running the model itself in binary16 changes the result. In the order of the
[three examples](weights.md#what-did-we-change), 19, 24 and 17 group answers
changed. The same phrase reversals did not reproduce. The copy prompt also has
ties at the top after these edits. We keep ties as distinct answers.

## Search the endings

```sh
run_sequence_model vocabulary pythia smol instruct gpt2 --scan --control --output tmp/endings
python3 -m ai.inference.experiments.behavior.failed.sequences.endings --directory tmp/endings
run_sequence_model vocabulary pythia smol instruct gpt2 --float32 --scan --output tmp/endings32
```

The [search](vocabulary.py) varies the fifth token after `the quick brown fox`.
Test each token that decodes to one space and one or more lowercase ASCII
letters and encodes back to itself. This includes fragments. For each retained
prefix we can score every such ending from the same next-token distribution. The
selected examples are then checked on separate complete inputs, one at a time,
at both precisions.

Group endings by the information available to a predictor. Never supply the
fifth token's identity or the answer about `quick brown` choosing between `the`
and `fox`. In each group, even choosing the most frequent answer must miss all
the others. Sum those unavoidable mistakes.

| Model                 | Endings | 30 individual answers given | Full Ordering given | Ordering and 44 other answers | Ordering and 74 other answers |
| --------------------- | ------: | --------------------------: | ------------------: | ----------------------------: | ----------------------------: |
| Pythia-70M            |  18,740 |                       2,584 |               2,160 |                         1,499 |                           736 |
| SmolLM2-135M          |  21,530 |                         108 |                 103 |                            66 |                            17 |
| SmolLM2-360M-Instruct |  21,530 |                         490 |                 477 |                           265 |                            18 |
| GPT-2                 |  19,681 |                           3 |                   2 |                             1 |                             0 |

Each ending counts once, regardless of its probability. These are minimum errors
for a lookup table restricted to the given evidence on this finite test. The
counts include measurements that violate Collection axioms. The two
[exact drawings](README.md#an-exact-proof) establish the stronger claim of
logical independence for particular consistent examples. Binary32 changes some
counts. For instance the last column for Pythia becomes 735. All the selected
examples pass at both precisions.

The `--control` run rejoins the surviving words with single spaces and tokenizes
again. In particular the new first word loses its leading space. The `squirrel`
and `obscured` phrase answers still differ, but 4 and 5 of their respective 45
answers change. With `lady` and `gentleman` the two phrase answers now both
favor `fox`. The drawings apply to the specified fixed-token measurements.

## Predict from individual interactions

[`interactions.py`](interactions.py) measures log probabilities.
[`trial.py`](trial.py) separates predictions from observations.
[`estimate.py`](estimate.py) checks the numerical versions of the rule. The
extra files below are scratch measurements.

```sh
run_sequence_model interactions pythia smol instruct gpt2 --output tmp/individual-test
python3 -m ai.inference.experiments.behavior.failed.sequences.trial tmp/individual-test/*.json
python3 -m ai.inference.experiments.behavior.failed.sequences.estimate tmp/individual-test/*.json --grid
python3 -m ai.inference.experiments.behavior.failed.sequences.explain "The math here is actually quite simple." "quite simple." is actually --data tmp/individual-test/pythia.json
python3 -m ai.inference.experiments.behavior.failed.sequences.explain "These numbers keep getting smaller and smaller." "These numbers" keep smaller --data tmp/individual-test/smol.json
```

The first 27 sentences are listed in [texts.py](texts.py). For a supplied
Markdown paper, the same file selects unique short prose sentences of 6 to 12
words from paragraphs beginning with an uppercase letter. The exact filters
exclude equations, most markup and single uppercase letter names. The two
subsequent sets use
[this revision](https://github.com/mkanat/axioms/tree/d37bdb6ba8c812a67e3118b4711a6f30ce45c5b4/space)
of the space paper and the formalization.

```sh
run_sequence_model interactions pythia smol instruct gpt2 --paper space/space_from_reason_alone.md --batch 16 --output tmp/space-test
python3 -m ai.inference.experiments.behavior.failed.sequences.trial tmp/space-test/*.json --paper space/space_from_reason_alone.md
python3 -m ai.inference.experiments.behavior.failed.sequences.estimate tmp/space-test/*.json
run_sequence_model interactions pythia smol instruct gpt2 --paper space/formalized.md --batch 32 --output tmp/formal-test
python3 -m ai.inference.experiments.behavior.failed.sequences.estimate tmp/formal-test/*.json
run_sequence_model interactions pythia smol instruct gpt2 --all-pairs --batch 32 --output tmp/all-pairs
run_sequence_model interactions pythia smol instruct gpt2 --individual --batch 32 --output tmp/only
python3 -m ai.inference.experiments.behavior.failed.sequences.estimate tmp/all-pairs/*.json --source tmp/only
python3 -m ai.inference.experiments.behavior.failed.sequences.estimate tmp/all-pairs/*.json --source tmp/only --nonadjacent
```

The estimate report uses key `-1` for the number tested. Other keys give correct
decisions by coefficient in tenths. Key `0` adds individual scores and `10` uses
the full midpoint adjustment. The final two commands separately count triples
made of adjacent pairs and triples having at least one nonadjacent pair. Both
read predictors from the independent run in `tmp/only`.

To work on a new short sentence, use `--text`. With `--individual` the model
never sees a three- or four-word deletion. Omit that flag to also measure the
answers.

```sh
run_sequence_model interactions smol --text "One of the most interesting things" --individual --output tmp/new
python3 -m ai.inference.experiments.behavior.failed.sequences.explain "One of the most interesting things" "the most" "One of" "interesting things" --data tmp/new/smol.json
```

### Precision and batching

```sh
run_sequence_model interactions pythia smol instruct gpt2 --batch 1 --output tmp/one
run_sequence_model interactions pythia smol instruct gpt2 --float32 --output tmp/lower
python3 -m ai.inference.experiments.behavior.failed.sequences.trial tmp/individual-test/*.json --against tmp/one
python3 -m ai.inference.experiments.behavior.failed.sequences.trial tmp/individual-test/*.json --against tmp/lower
```

For the first 27 sentences all 28,116 actual choices and all decisions to
predict or abstain matched between one input at a time and batches of up to
eight in binary64. In binary32 all actual choices still matched but five of the
predictions or abstentions changed.

## Compare shorter contexts

[`contexts.py`](contexts.py) takes the signs of individual comparisons from
several shortened texts and checks each deduction against the measured phrase
answer. The three-pair case uses additional deletions that can include separated
words from three groups.

```sh
python3 -m ai.inference.experiments.behavior.failed.sequences.contexts tmp/individual-test/*.json
python3 -m ai.inference.experiments.behavior.failed.sequences.contexts tmp/space-test/*.json
run_sequence_model interactions pythia smol instruct gpt2 --contexts --batch 32 --output tmp/contexts
python3 -m ai.inference.experiments.behavior.failed.sequences.contexts tmp/contexts/*.json --pairs
```

## Ordered prediction

```sh
run_sequence_model experiment pythia smol instruct gpt2 --float64 --output tmp/orders.json
python3 -m ai.inference.experiments.behavior.failed.sequences.order smol fox quick --file tmp/orders.json
run_sequence_model controls pythia smol instruct gpt2 --float64
run_sequence_model pairs pythia smol instruct gpt2 --float64 --check-prefixes
```

The [experiment](experiment.py) records only the orders and checks all inferred
answers against the [gain formula](gain.py). The [controls](controls.py) vary
word order, starting context and the meaning of the question. The
[pair test](pairs.py) checks logical consequences including the six-word
example. Its `--check-prefixes` option measures every next token again in a
separate forward pass ending immediately before that token. No raw phrase choice
or reported count changed on the 30-word sentence in binary64. In binary32 six
raw choices differed between the two procedures. All the saved cut orders agreed
across precisions.
