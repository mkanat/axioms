# Writing from a new paragraph

Run these commands at the repository root with Python 3.12 or later and `g++`
with C++20. They need no Python packages beyond the standard library. The first
examples use ten [invented pairs](examples.tsv), compile a small reader in a
temporary directory and need no corpus download.

```sh
python3 -m ai.training.descriptions.write --example --trace \
  'The club visited West Darn during the spring and took a ferry to Isla for the tournament.'
```

The highest-ranked earlier paragraph has `Resto` and `Dalo` in the two relevant
positions. The matched Collection between them is
`during the spring and took a ferry to`. The original short description says
`Resto and Dalo tour`. Two transfers give a different whole.

```text
shared    resto and dalo tour <end>
repeated  west darn and isla tour <end>
```

Supply an opening of the short description with `--prefix`. The words in the
opening stay outside the response. Here one proposed replacement is a two-word
Collection, and the cut is in its middle.

```sh
python3 -m ai.training.descriptions.write --example --trace \
  --prefix 'Village in West' \
  'Turan is a village on the coast of West Isla.'
```

```text
shared    <pass>
repeated  isla <end>
```

`<pass>` means no site supplied a decision. `<end>` means the writer chose to
stop, even when there are zero remaining words. `<limit>` means it stopped at
the cap without finding the boundary. Capitalization is discarded. The writer
preserves the corpus's word and punctuation positions, so spaces appear on both
sides of punctuation in the response. The primary `--trace` option describes the
positions used by `repeated`, counting from zero.

For another set of observations, replace `--example` with
`--training my-pairs.tsv`. Use UTF-8, one nonempty paragraph and one nonempty
short description per line, separated by a single tab, with no header. Leaving
out both options asks the writer to use the
[prepared Wikipedia index](reproduce.md). Use `--pilot` for the small rehearsal
if prepared.

## Which experiment to run

| Option              | Default replies                                          | Supplied opening |
| ------------------- | -------------------------------------------------------- | ---------------- |
| `--study primary`   | `shared` and `repeated`                                  | optional         |
| `--study breadth`   | `selected_raw` and `selected`                            | optional         |
| `--study again`     | `initial`, `repeat`, `helper` and `weak`                 | none             |
| `--study direction` | `whole`, `left`, `right` and `parallel`                  | none             |
| `--study combine`   | `selected`, `repair`, `joined`, `formed` and `exclusive` | none             |

Repeat `--rule` to choose a subset or a different method from the same study.
For example, use `--study breadth --rule linked --rule linked_positions`. The
development results [favored different rules](breadth/choices.tsv) for whole
descriptions and nonempty prefixes. Use an explicit rule to keep the method
fixed at every step.

To see why one shift in a paragraph can permit a second, try the independent
[iterative explanation](again/trace.py) on three strings. It requires no index
or compiler.

```sh
python3 -m ai.training.descriptions.write.again.trace \
  'A bright line ran through East Vale and Isla before noon.' \
  'A bright line ran through Sora and Calet before dawn.' \
  'Calet via Sora'
```

The first exchange, `sora` to `east vale`, displaces `calet` from position 7
to 8. Its left agreement is now nine positions including Start. This admits
`calet` to `isla`, giving `isla via east vale`. Use `--helper` to permit an
intermediate alignment absent from the short description.

To try a [two-source construction](combine/plan.md), use just these two
[earlier pairs](combine/examples.tsv). The incoming place names occur in the
opposite order in the paragraph and the proposed description.

```sh
python3 -m ai.training.descriptions.write --study combine \
  --training ai/training/descriptions/write/combine/examples.tsv \
  --rule exclusive_left --rule exclusive_right --rule exclusive \
  'Sea rewards for West Fell happen again. Moon prizes for East Vale come first.'
```

```text
exclusive_left   east vale near dune <end>
exclusive_right  calet near west fell <end>
exclusive        east vale near west fell <end>
```

The example illustrates placement only. Neither the earlier descriptions nor the
new paragraph establishes that those places are actually close to each other.

## Several prompts from Python

Reuse one reader to avoid opening the index and training vocabulary each time.
This example uses the full prepared data. Pass already tokenized strings to
`ask`. It case-folds them and gives unfamiliar Masses new numbers.

```python
from ai.training.corpus.encyclopedia import tokenize
from ai.training.descriptions.write.breadth.selection import methods
from ai.training.descriptions.write.channel import Reader
from ai.training.descriptions.write.encode import root

with Reader(root(pilot=False), "breadth") as reader:
    p = tokenize("Turan is a village on the coast of West Isla.")
    for opening in ("", "Village", "Village in West"):
        rule = methods("prefix" if opening else "blank")["selected"]
        answer = reader.ask(p, tokenize(opening)).proposals[rule]
        print(opening, answer.words, answer.state)
```

A donor number in a reply is a training page ordinal. For `parallel` a
combination from different pages can have no single donor. For reopening, the
last contributing page may differ from the ones that supplied earlier words. The
[primary interface](run.py) also accepts a batch of tokenized prompts with
`live`. The [follow-up interface](channel.py) sends only one visible pair to its
writer at a time. Keep references for scoring in a separate process.
