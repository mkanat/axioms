# English inquiry corpus

The [preparer](prepare.py) projects Wikipedia passages and crowdwritten
questions from SQuAD 2.0. It pins the SHA-256 digests of `train-v2.0.json` and
`dev-v2.0.json`. The dataset is distributed under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
[SQuAD 2.0 source and downloads](https://rajpurkar.github.io/SQuAD-explorer/).

The preparer assigns whole articles by a stable digest, keeps the earliest copy
of a duplicate passage after tokenization and folding, and orders questions
independently of their annotations.

- `train` uses the remaining articles from the public training file and exports
  demonstrations with an answer.
- `dev` uses 44 separate articles from that file for internal development.
- `reserve` uses another 44 articles from that file for a later comparison.
- `final` uses the public development file and checks it against the public
  training file for article overlap and duplicate passages.

From the repository root, the entry point is
`python3 -m ai.training.corpus.inquiries.prepare SPLIT`. Evaluation requests
contain the passage and question. The separate `--answers` option exports
reference positions in `gold.jsonl`. Follow the
[release order and scoring protocol](../../inquiries/schema.md) before
generating later projections or opening their references.

Training demonstrations and internal development requests and references have
been prepared under `tmp/symbols/inquiries/`. The reserve and final comparisons
remain pending. [common.sha256](common.sha256) locks the shared implementation
and protocol files. [development.sha256](development.sha256) locks the source
training JSON and the generated training and development projections. See the
[inquiry checkpoint](../../inquiries/CHECKPOINT.md) for the individual studies,
their output locations and where to resume.
