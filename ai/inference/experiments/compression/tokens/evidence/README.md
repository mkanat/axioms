# Where these comparisons come from

Each CSV contains the **minimum set of token judgments** for one model's
[15 input embeddings](../../../behavior/failed/judgments/words.py). For example,
the first data line in [pythia.csv](pythia.csv) is

```csv
anchor,left,right,answer
apple,bus,bed,left
```

With a space before each word, let $E_t$ be the input row for token $t$. That
line records $\|E_{\text{apple}}-E_{\text{bus}}\|^2 <
\|E_{\text{apple}}-E_{\text{bed}}\|^2$. It says nothing about which item a
person would choose. It is also a different observation from
[asking Pythia the question in words](../../../behavior/failed/judgments/answers.csv).

[The experiment](../experiment.py) reads the checkpoint, verifies its digest and
checks that each word has one token ID. It compares squared distances in exact
integer units, then removes questions forced by the other answers. The
[CSV writer](../premises.py) sorts the surviving rows alphabetically. A row
contains the three word identities and one answer. There are no coordinates,
distances, scores or model-generated sentences in the files.

| File                         | Input table           | Supplied | Deduced | Total |
| ---------------------------- | --------------------- | -------: | ------: | ----: |
| [pythia.csv](pythia.csv)     | Pythia-70M            |      167 |   1,198 | 1,365 |
| [smol.csv](smol.csv)         | SmolLM2-135M          |      161 |   1,204 | 1,365 |
| [instruct.csv](instruct.csv) | SmolLM2-360M-Instruct |      160 |   1,205 | 1,365 |
| [gpt2.csv](gpt2.csv)         | GPT-2                 |      160 |   1,205 | 1,365 |

From the repository root, this command uses one CSV to show a proof and fit a
new, much smaller embedding. It needs no original checkpoint.

```sh
uv run --locked --group inference python -m ai.inference.experiments.compression.tokens.learn ai/inference/experiments/compression/tokens/evidence/pythia.csv --ask cat dog car
```

These premises determine the **answers** among the 15 words. Recovering the
original numerical rows
[requires additional information](../../failed/recovery/).
