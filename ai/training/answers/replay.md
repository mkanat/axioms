# Reproducing the answer experiments

Run from the repository root with Python 3.12 or later. The small tests use only
the standard library and synthetic text. They need no downloads.

```sh
python3 -m unittest ai.training.answers.test_answers ai.training.answers.test_dialogue
```

## Prepare the three training texts

Use the existing [corpus instructions and checksums](../corpus/README.md). Skip
any text and index already prepared. The large position indexes use a C++20
compiler. For the first study the reason questions require only Tatoeba. Add
Structured for the city questions. The natural exchanges use Tatoeba and PG-19.
The [Tatoeba export](../corpus/tatoeba.md) can change. Reproducing these exact
results requires the 26 December 2026 snapshot in its manifest.

```sh
python3 -m ai.training.corpus.tatoeba
python3 - <<'PY'
from ai.training.completion.index import ROOT, build
folder = ROOT / "tatoeba"
build(folder / "train.txt", folder / "index")
PY

uv run --no-project --with duckdb==1.4.4 python -m ai.training.corpus.structured
uv run --no-project --with duckdb==1.4.4 python -m ai.training.corpus.abstracts
python3 -m ai.training.completion.build_large structured

uv run --no-project --with duckdb==1.4.4 python -m ai.training.corpus.pg19
python3 -m ai.training.completion.build_large pg19
```

## Two changing positions

Inspect the learned orders and try a complete question. The questions adapt the
orders of the [credited Tatoeba examples](README.md#discovering-the-order). The
program chooses the position and spelling. We specify which text supplies
contacts between the two changing positions.

```sh
python3 -m ai.training.answers.discover
python3 -m ai.training.answers.run --controls "Why didn't you vote?"
python3 -m ai.training.answers.run --text structured "Where is Ajman?"
```

Record the complete panels, score against independent references, and verify the
previously recorded reader judgments. The last three commands repeat the
exploratory diagnostics on title exclusion and candidate roles.

```sh
python3 -m ai.training.answers.study reasons
python3 -m ai.training.answers.readings report --details
python3 -m ai.training.answers.study places
python3 -m ai.training.answers.study places --small
python3 -m ai.training.answers.study places --wide
python3 -m ai.training.answers.study places --indirect
python3 -m ai.training.answers.report --details
python3 -m ai.training.answers.audit --details
python3 -m ai.training.answers.audit --paths
python3 -m ai.training.answers.exclude
python3 -m ai.training.answers.swap
python3 -m ai.training.answers.swap --wide
```

The [study writer](study.py) consumes questions only. The separate
[scorer](report.py) checks the supplied city references and action constraints.
Rows in the generated JSON Lines files retain the question, the entire echo, the
actual lookup and first output under every rule. For indirect answers, the saved
route counts include the raw second-side votes even for routes discarded by the
three-letter check. The [score calculation](indirect.py) explicitly omits those
routes.

Optional development replays use the earlier capital cities and actions. These
results informed the design.

```sh
python3 -m ai.training.answers.study actions
python3 -m ai.training.answers.study capitals
python3 -m ai.training.answers.study capitals --wide
python3 -m ai.training.answers.study capitals --indirect
python3 -m ai.training.answers.report --development
```

## Complete natural turns

The first command extracts consecutive quoted paragraphs and records their book
IDs and zero-based positions. It uses the
[existing screen](../corpus/overlap.md) on development and test books only. The
individual example uses a question from
[Project Gutenberg 27454](https://www.gutenberg.org/ebooks/27454).

```sh
python3 -m ai.training.answers.conversations dev train test
python3 -m ai.training.answers.dialogue --prompt "Have you suddenly lost your mind?"
python3 -m ai.training.answers.dialogue --split dev
python3 -m ai.training.answers.dialogue_report --development
python3 -m ai.training.answers.dialogue --split test
python3 -m ai.training.answers.dialogue --split test --source tatoeba
python3 -m ai.training.answers.dialogue --split test --source pg19
python3 -m ai.training.answers.dialogue_report --counts
python3 -m ai.training.answers.novelty
python3 -m ai.training.answers.dialogue_report --details
```

In the single-question JSON, `choices.combined` is the proposed reply.
`transfers.trusted` shows which older question interval was replaced, the new
words before and after applying the signed changes, the insertion position and
corroboration. The `authors` entries are zero-based source numbers in
[training order](carry.py), with Tatoeba followed by books when using both.
Inspect the supplying turns for a particular number this way.

```sh
python3 - <<'PY'
from itertools import islice
from ai.training.answers.carry import training
print(next(islice(training("both"), 64793, None)))
PY
```

The report's five numbers per method in a reader panel are counts at or above 0,
1, 2, 3 and 4. The final three are the nested criteria in
[the report](dialogue.md). The details give corpus, source ID, test row,
selected training exchange, whether the question and reply respectively survive
the stricter novelty check, the question, then each rated answer.

As a subsequent check on selection, rebuild the entire set of available orders
after disabling or reversing the signed changes. This checks every distinct
question against the original choices before proceeding. It uses a separate set
of fresh readings of all differing decisions.

```sh
python3 -m ai.training.answers.reselect run
python3 -m ai.training.answers.reselect report
```

## The blind readings and exact replay

The [first](readings.py) and [second](displays.py) evaluations deduplicate
displays and assign two readings per exchange. The following commands
reconstruct the exact anonymous tasks. They do not require repeating the
readings to reproduce the published counts.

```sh
python3 -m ai.training.answers.readings prepare
python3 -m ai.training.answers.displays prepare
python3 -m ai.training.answers.reselect prepare
sha256sum -c ai/training/answers/expected.sha256
```

The generated tasks are in the `read`, `dialogue` and `reselect` subdirectories
of `tmp/symbols/answers`. Each independent agent used only its assigned file and
the [action](rubric.md) or [dialogue](dialogue_rubric.md) rubric. Group A and
group B scores for each display are in [ratings.tsv](ratings.tsv),
[dialogue_scores.tsv](dialogue_scores.tsv) and
[reselect_scores.tsv](reselect_scores.tsv). The key is the first sixteen hex
digits of SHA-256 over the exact question, one newline and the answer, encoded
as UTF-8. The reporting commands check codes, completeness and allowed levels.
The optional `collect` steps require fresh score files named like
`a00-scores.tsv` beside the tasks. They replace the respective saved ratings.

The [manifest](expected.sha256) checks generated data under
`tmp/symbols/answers`, including the diagnostics and the punctuation audit. We
repeated the prediction runs with a different Python hash seed and checked
equality. Scores are saved observations. A new reader can disagree.
