# Can a token have more than one meaning?

In Pythia-70M the token ` orange` has exactly the same 512 numbers on input to
“She peeled a fresh orange” and “She painted the fence bright orange.” Looking
at that row alone cannot tell us which sense the speaker intended. By the last
layer, the two occurrences have different vectors. Which is the Entity for
[Similarity](../../../../../inference.md)?

This choice matters for inference itself. In [a three-Entity test](triple.md),
changing the context from saving money to flowing water changes which of the
other two Entities' answers follows from the paper's rules.

We tried two definitions.

- For a **token type**, all eight uses of ` orange` retrieve the same row. Their
  input distances are all zero. This also explains a limitation of the
  [static token comparisons](../../../compression/tokens/evidence/).
- For a **token occurrence**, we include the preceding text and use the vector
  at that token after the transformer's final normalization. We can ask whether
  one use of ` orange` is closer to another fruit use or to a color use.

## Comparing occurrences

We wrote [four prefixes per sense](contexts.csv) for six ambiguous words. Each
word is a single token with a leading space. We checked that the input vector at
the final position is bit-identical across all eight prefixes for that word. We
then computed squared Euclidean distances between the final vectors, treating
their stored numbers as exact. No text was sampled.

For each of eight anchors we compare each of the other three examples of the
same sense to each of four examples of the other sense. This gives 96 questions
per word. A match means that the same-sense occurrence was closer. The label is
our intended interpretation of the prefix. It never enters the model or the
deduction. The questions overlap and the examples are hand-written.

| Token  | Intended senses              | Matches out of 96 | End with ` word` instead | Zero the whole input row | Zero one weight at a time, minimum to maximum |
| ------ | ---------------------------- | ----------------: | -----------------------: | -----------------------: | --------------------------------------------: |
| train  | railway, practice            |                89 |                       75 |                       72 |                                         88–91 |
| orange | fruit, color                 |                79 |                       57 |                       63 |                                         78–80 |
| star   | astronomical, celebrity      |                71 |                       59 |                       75 |                                         69–76 |
| chair  | furniture, presiding officer |                89 |                       57 |                       85 |                                         86–91 |
| bank   | financial, riverside         |                96 |                       61 |                       91 |                                         96–96 |
| bat    | animal, sports               |                78 |                       58 |                       67 |                                         73–81 |

We ran all 512 individual zeroings per word through the transformer. The
intervention changes only the final input vector. We verify that the token never
occurs earlier in the prefix, so each intervention is equivalent to changing
that one row for this forward pass. The unmodified batched control had to match
all 168 individual geometric answers per word.

The prefixes themselves carry information. Using ` word` instead of the
ambiguous token still gives 367/576 matches, compared to 502/576 with the
intended token. Some replacements are ungrammatical. Topics, syntax and shared
phrases can also bring vectors together. In the star examples the score even
goes up when the entire input row is zeroed.

A weight could contribute to a meaning or a model could encode a distinction in
more than one place. The results give no reason to assign a separate definition
to each scalar in an embedding. In a
[second test of the model's own choices](ablation.md), a particular sense switch
survived every single deletion and disappeared when the whole row was zeroed.

For related evidence, [Ethayarajh's study](https://aclanthology.org/D19-1006/)
measured how representations change with context.
[Anthropic's work on features](https://www.anthropic.com/research/mapping-mind-language-model)
studied patterns spread across neurons. Those are separate experiments on other
models. We did not identify individual semantic features in Pythia.

## What the paper adds

Withhold **every answer at one occurrence**. At each of the other seven
occurrences supply the comparisons of consecutive neighbors. Using the
[common Ordering of differences](../../../../../../space/space_from_reason_alone.md#41-ordering)
we try to deduce the missing answers, without seeing the numerical distances at
inference time. Repeat for each held-out anchor.

| Token  | Forced out of 96 | Of these, same-sense matches |
| ------ | ---------------: | ---------------------------: |
| train  |               67 |                           66 |
| orange |               49 |                           48 |
| star   |               45 |                           40 |
| chair  |               59 |                           59 |
| bank   |               60 |                           60 |
| bat    |               53 |                           47 |
| Total  |              333 |                          320 |

All 333 deductions agreed with the actual geometric comparison, as they must for
this definition. The interesting question concerns our sense labels. They agreed
with 320/333 forced choices and 182/243 open choices. Thus even a perfectly
valid deduction can disagree with the intended meaning. The paper tells us when
the geometric answer follows. It leaves the interpretation of that geometry to
the experiment.

## Can one number distinguish the senses?

A **stored weight** is fixed before the model reads a prefix. A **contextual
coordinate** is a number the network computes from the entire prefix. We tested
how much a single contextual coordinate tells us about these Similarity
questions.

For each word, we tried all 512 coordinates individually on the original 96
comparisons. The best coordinate scored 96/96 for every word. We broke ties by
lowest column index, then tested it on [16 new prefixes per word](held_out.csv).
Each new occurrence compared each of the four original examples of its sense to
each of the four examples of the other sense. This gives 256 judgments per word.
A tie counts as a miss.

| Word   | Selected index | Perfect coordinates on the first examples | Selected alone, new | All 512, new | Other 511, new | Selected with ` word` instead, new |
| ------ | -------------: | ----------------------------------------: | ------------------: | -----------: | -------------: | ---------------------------------: |
| train  |            231 |                                         7 |                 214 |          237 |            237 |                                222 |
| orange |            293 |                                         1 |                 151 |          211 |            210 |                                114 |
| star   |            133 |                                         2 |                 187 |          215 |            215 |                                134 |
| chair  |             20 |                                         8 |                 168 |          246 |            246 |                                136 |
| bank   |              1 |                                         5 |                 225 |          255 |            255 |                                131 |
| bat    |             74 |                                         2 |                 188 |          208 |            208 |                                131 |
| Total  |                |                                        25 |               1,133 |        1,372 |          1,371 |                                868 |

[The test](coordinate.py) drops a coordinate from the distance calculation after
the forward pass. Only one of 1,536 judgments changed. The last column
substitutes ` word` at both the new anchor and the old references, keeping the
same index. Across all 512 coordinates that substitution gave 1,125 matches. In
particular, the selected train coordinate remained informative even after the
token disappeared.

Selecting among 512 coordinates on just eight examples is prone to overfitting.
There are 35 ways to split eight occurrences into two unlabeled groups of four.
For bank, nine different splits could each be perfectly separated by some single
coordinate. Even the five coordinates that perfectly separated the intended
senses ranged from 147 to 225 matches on the new examples. A coordinate can
carry useful information without being necessary or uniquely associated with one
definition.

## Reproduce

Use the same [local Pythia checkpoint](../witness/) and CPU setup as the
reflection experiment. The command runs the original and control conditions.
Omit `--intervene` for the contextual comparisons alone.

```sh
uv run --locked --group inference --with transformers==4.57.3 --with safetensors==0.7.0 python -m ai.inference.experiments.behavior.failed.senses.context "$PYTHIA" --intervene
uv run --locked --group inference --with transformers==4.57.3 --with safetensors==0.7.0 python -m ai.inference.experiments.behavior.failed.senses.coordinate "$PYTHIA"
```
