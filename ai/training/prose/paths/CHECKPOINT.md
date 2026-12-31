# Checkpoint

Prose test remains closed. All methods are frozen in `before.sha256`.
`matrix/worlds.sha256` covers a separate, verified finite supplement. All ten
unit tests and lint checks passed. The integrated pilot with `--chains`
reproduced every table and binary byte for byte.

[Development](development.md) covers the first four stages. One could supply
2,602,625 of 31,573,483 real sixes, rising to 26,894,585 with perfect choices
and free changes. The joint three-article writer improved next decisions and
lost on whole sixes. Temporary outputs are intact.

Use one core sequentially. Wait until 16:20 UTC and low pressure for dev. Nested
and matrix read shared training data. For test wait for explicit release,
prepared prose text, training index and literal catalog, final literal One and
Three, overlap rows and six, combined prior, six and next, and combined chains
runs.tsv. Chains are needed only at `check`.

From the repository root run the first group for dev, then the second after
release.

```sh
d=ai/training/prose/paths
b=tmp/symbols/prose/paths
sha256sum -c "$d"/before.sha256
python3 -m ai.training.prose.paths.run dev --part nested
python3 -m ai.training.prose.paths.run dev --part matrix
python3 -m ai.training.prose.paths.run dev --part check --chains
cp "$b"/dev/*.tsv "$d"/results/dev/
```

```sh
python3 -m ai.training.prose.paths.run test --chains
mkdir -p "$d"/results/test
cp "$b"/test/*.tsv "$d"/results/test/
```

[Staging and schemas](reproduce.md) cover individual runs. Add the remaining
observations to development and a held-out summary linked from README.
