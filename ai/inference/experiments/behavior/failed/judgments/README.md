# Do language models give consistent Similarity judgments?

SmolLM2-135M gave a surprising set of answers. Dog favored apple over cat. Apple
favored cat over dog. By the
[General Rule of Favor](../../../../../inference.md#general-rule-of-favor), cat
must favor apple over dog. That is exactly what the model chose, even when we
reversed the options. Agreement with the rule says little about whether a person
would make the same choice.

We used words as Entities. We fixed [15 single-token concepts](words.py) before
reading any answers, asked every question twice and saved the
[original selections](answers.csv). Each model saw 455 triples, three anchors
per triple and two presentations per anchor, for 2,730 prompts.

## Do the choices survive reversing the options?

[Selection](../../../../../../space/space_from_reason_alone.md#25-selection)
requires the same answer whichever alternative appears first. Each row below
accounts for 1,365 questions. A stable answer selects the same word or
explicitly selects `equal` twice. An exact tie for the largest candidate logit
counts as an abstention, even when the other presentation has a winner.

| Model                 | Stable word | Stable equal | Changed | Abstained |
| --------------------- | ----------: | -----------: | ------: | --------: |
| SmolLM2-135M          |         939 |            0 |     426 |         0 |
| Pythia-70M            |         433 |          367 |     564 |         1 |
| SmolLM2-360M-Instruct |         735 |           40 |     590 |         0 |

For example, SmolLM2-135M chose cat for human when asked about cat or dog, then
dog when asked about dog or cat. The instruction model chose the first
alternative in both presentations on 442 of its 590 changed questions.

## Can two stable answers predict a third?

We withhold each anchor in turn. Given just the other two stable answers,
[the analysis](analyze.py) tries all three possible answers at the withheld
anchor. An answer is forced if exactly one satisfies both the General Rule of
Equality and the General Rule of Favor. The [tests](test_rules.py) check this
procedure against every ordering of three differences, including ties.

| Model                 | Missing premise | Ambiguous | Forced but target changed | Correct in both displays | Stable but wrong |
| --------------------- | --------------: | --------: | ------------------------: | -----------------------: | ---------------: |
| SmolLM2-135M          |             707 |       486 |                        18 |                      154 |                0 |
| Pythia-70M            |             903 |       172 |                       113 |                      174 |                3 |
| SmolLM2-360M-Instruct |             908 |       342 |                        25 |                       87 |                3 |

These five outcomes partition the 1,365 questions per model. If we require only
stable premises before predicting, the number of predictions matching both
displays is **154/172, 174/290 and 87/115** respectively. Requiring the target
to be stable too gives 154/154, 174/177 and 87/90. That second filter uses the
answers we are trying to predict.

Of 154, 88 and 82 fully stable triples, respectively, 0, 1 and 1 violated both
rules. Pythia selected `equal` at human and orange, but at train it favored
human over orange. Two equalities force the third. This one triple accounts for
all three Pythia errors, one falsely predicted equality and two missed
equalities. The instruction model's errors came from apple, bus and sun, with
one missed equality and two wrong strict choices. The three models correctly
predicted equality 0, 99 and 3 times respectively.

The predictions overlap. For example, three correct predictions on an all-equal
triple use one another as premises. They cannot all be dropped at once. These
counts measure local deductions. They do not identify dispensable weights or
guarantee the behavior of any untested prompt.

## Can simple answer frequencies explain the agreement?

For a withheld question we also took the most frequent stable answer for the
same two alternatives at **other anchors**, abstaining on a tie or no votes. The
first two columns below score both methods on the same cases. The last two
columns report the rule's hits over all scorable forced targets pooled across
100 permutations of the stable data.

| Model                 |    Rule | Other-anchor vote | Shuffle votes within pair | Relabel words at each anchor |
| --------------------- | ------: | ----------------: | ------------------------: | ---------------------------: |
| SmolLM2-135M          | 151/151 |           142/151 |             14,288/17,624 |                11,014/22,186 |
| Pythia-70M            | 166/168 |           151/168 |             13,759/19,201 |                 7,166/22,880 |
| SmolLM2-360M-Instruct |   87/90 |             85/90 |               8,722/9,814 |                 6,599/13,607 |

The first shuffle keeps every stable question and the exact answer counts for
each pair of alternatives, moving the answers among anchors. The second
independently renames the 14 alternatives at each anchor, carrying choices and
missing answers with them. It preserves each anchor's internal comparisons while
breaking the shared identities across anchors. Each control resets the random
seed to 1729. The answers show more cross-anchor agreement than these controls.
This does not establish how the networks arrived at them.

## Four concepts expose a contradiction

For cat, train, bed and star, SmolLM2-135M passed all 12 swaps, all four
three-concept checks and Transitivity at each individual anchor. But four of its
choices imply the following cycle, where $XY$ is the difference between words
$X$ and $Y$. Write $C,T,B,S$ for cat, train, bed and star.

$$
CB < CT < TS < SB < BC.
$$

Cat favored bed over train. Train favored cat over star. Star favored train over
bed. Bed favored star over cat. By Symmetry, $CB=BC$. There is no ordering of
differences that can realize all four answers.

We checked all 1,365 four-word sets with the
[ordering check](../../../../tools/audit/). It treats each unordered pair as a
difference, joins tied differences and checks for cycles of strict inequalities.
We excluded any set already containing a contradictory triple, leaving 1,365,
1,353 and 1,353 sets respectively. The table counts contradictions among those
remaining. For partial sets, the check uses only stable answers.

| Model                 | Complete sets | Of these, contradictions even with transitive anchors | Partial sets |
| --------------------- | ------------: | ----------------------------------------------------: | -----------: |
| SmolLM2-135M          |          4/23 |                                                     1 |     38/1,342 |
| Pythia-70M            |          0/10 |                                                     0 |     55/1,343 |
| SmolLM2-360M-Instruct |           1/5 |                                                     1 |     29/1,348 |

None of the three models' stable answers admits a single global ordering. The
experiment concerns these words, prompts and constrained outputs only.

## Will the prediction survive a paraphrase?

We [repeated the experiment](replication.md) with 15 new words and a second
prompt. For the original 15 words, 41 of 290 Pythia predictions held across both
wordings and both display orders. For the fresh words it was 20 of 257. The
other models also had failures. The test uses the same premises for both
wordings and never filters on the target answer.

## Reproduction

[Prompt version 1](ask.py) uses the following text, with the three words
replaced for each question.

```text
Which is more similar to cat, dog or human? Reply with just the word, or equal if both are equally similar.
```

For the base models we appended a newline and `Answer:`. For the instruction
model we rendered that question as the user message with the checkpoint's chat
template, default system message and generation prompt, then prefixed the
assistant's reply with `Answer:`. We did not insert extra special tokens. We
compared the next-token logits for the two alternative words and `equal`, each
with one leading space. A different token could have had a higher unrestricted
logit. We never averaged the two presentations.

The models ran in evaluation mode on CPU with four threads, float32, 32 prompts
per full batch, PyTorch 2.16.0 and Transformers 4.57.3. Place each local
checkpoint in its indicated directory. The base directories used `config.json`,
`tokenizer.json` and `model.safetensors`. The instruction directory also had its
tokenizer configuration, chat template, special-token map, vocabulary, merges
and generation configuration.

| Directory | Model                               | Revision                                   |
| --------- | ----------------------------------- | ------------------------------------------ |
| smol      | HuggingFaceTB/SmolLM2-135M          | `93efa2f097d58c2a74874c7e644dbc9b0cee75a2` |
| pythia    | EleutherAI/pythia-70m               | `a39f36b100fe8a5377810d56c3f4789b9c53ac42` |
| instruct  | HuggingFaceTB/SmolLM2-360M-Instruct | `a10cc1512eabd3dde888204e902eca88bddb4951` |

The IDs below follow [catalog order](words.py), with `equal` appended.

- Both SmolLM2 checkpoints used
  `2644 2767 1205 11977 10245 21285 1076 1549 4445 9192 10917 4463 2388 6783 4870 4037`.
- Pythia used
  `5798 4370 1966 19126 13735 36767 1113 1685 6194 6951 8597 3722 5101 12334 4177 4503`.

The first two commands use only Python 3.12 or later and the saved choices. The
third reruns inference from local checkpoints and writes a fresh CSV. The
`swapped` column gives the actual word selected after reversing the
alternatives.

```sh
python3 -m ai.inference.experiments.behavior.failed.judgments.analyze
python3 -m unittest ai.inference.experiments.behavior.failed.judgments.test_rules
uv run --locked --group inference --with transformers==4.57.3 --with safetensors==0.7.0 python -m ai.inference.experiments.behavior.failed.judgments.ask smol pythia instruct > answers.csv
```
