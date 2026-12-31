# Completing prose one book at a time

The [plan](plan.md) applies the decisions in the Wikipedia writing experiments
to [PG-19](../../corpus/README.md). The votes come from 2,379,580,332 training
positions in 28,600 books and, where specified, the supplied prose of the same
held-out book. Use all retained paragraphs after the
[overlap screen](../../corpus/overlap.md).

| Split       | Books | Paragraphs |  Openings |
| ----------- | ----: | ---------: | --------: |
| Development |    32 |     27,742 | 1,711,717 |
| Test        |    59 |     82,955 | 4,330,861 |

## Decisions carried over from Wikipedia

The [book protocol and source checksums](before.sha256) precede the full book
runs. After the [Wikipedia development selection](../history/README.md), the
[shared source checksums](shared.sha256) fix the actual decision rules for both
book partitions. Each uses One as its training fallback. The column vote uses
the local answer whenever its positive alignment width equals or exceeds the
training width. The whole vote accepts a longer local alignment. It also accepts
an alignment of at least two positions when it equals or trails the training
width by at most one. The amount of local evidence changes across comparisons.
These rules stay fixed.

## Reproduce

From the repository root, prepare the [PG-19 rows](../../corpus/README.md) and
[training index](../../completion/README.md) once. Skip the index build when it
already exists. The book experiment shares those immutable positions through a
symbolic link. Its own ledgers live under `tmp/symbols/prose/books/prose/`. Use
little-endian Linux with Python 3.12+ and a C++20 compiler. The unit tests build
a tiny corpus independently.

```sh
sha256sum --check ai/training/prose/books/before.sha256
sha256sum --check ai/training/prose/books/shared.sha256
python3 -m ai.training.completion.build_large pg19
python3 -m unittest ai.training.prose.books.test_books
python3 -m ai.training.prose.books.run train prepare
python3 -m ai.training.prose.books.run train index
for split in dev test
do
    for step in prepare memory literal return issue screen judge
    do
        python3 -m ai.training.prose.books.run "$split" "$step" || exit 1
    done
    python3 -m ai.training.prose.books.report "$split" || exit 1
done
```

[Preparation](prepare.py) maps paragraphs to dense book ordinals and checks the
source IDs, per-book counts and held-out digests. It keeps punctuation,
case-folds and assigns each unknown Mass a separate ID. The common
[training vote](../literal/plan.md) and [return](../returns/plan.md) run
unchanged, with a book playing the role of an article.

The [book history](memory.cpp) stores all eligible positions by final Mass. A
large group can be split by the preceding Mass on demand. Each additional level
extends the exact Collection one position toward Start. This is an index only.
Within smaller groups the writer still checks every earlier position until a
mismatch or the start of the paragraph. A broad vote updates its counts as
additional observations arrive. A shortened history retains only sites in the
permitted interval before voting. The tests compare all eight fields with
[the article writer](../history/origins.hpp), including tie flags and both final
origins.

The [decision pass](issue.cpp) records the complete proposals before the
[exposure scan](../overlap/plan.md), [scoring](judge.cpp) and
[origin counts](origin.cpp). The [replay](audit.py) checks selected openings
directly. The [report](report.py) cross-checks the paired counts with the
[shared scorer](../score.cpp). Nothing in the last three stages supplies a
writing decision.

## Read the tables

The main tables use one row per group, endpoint, baseline and alternative.
`before` and `after` are hits out of the same `n` opportunities. `changed`
requires a disagreement within the positions scored. `win` and `loss` count
openings where just one writer matched. Their difference is `net`. A positive
`pp` is a gain for the alternative in pooled percentage points. `up` and `down`
count represented books with net gains and losses. `mean_pp` weights each
represented book equally. `se_pp` is the sample standard deviation of
within-book changes divided by the square root of that book count. The two `loo`
columns give the extreme pooled changes on dropping a single book. Additional
columns omit the longest book or up to three books with the largest positive net
gains. These omissions are separate sensitivity checks.

- A `_col` ending means the ballot elects the next Mass, then retains the
  occurrences that agreed and repeats. Other methods elect the entire reply.
  `one` and `three` require one training occurrence and three distinct training
  books respectively. `return` votes for putting an earlier Collection into a
  later aligned position, keeping One as the fallback.
- `earlier`, `prefix` and `joint` use E, P and J from the
  [history study](../history/plan.md) wherever the corresponding gate allows.
  `shuffle` uses E with alphabetic Masses permuted inside each earlier
  paragraph. `last1`, `last10` and `last100` use J with limited earlier prose.
  `return_first` and `joint_first` give the indicated source precedence when
  both change One. Differences between these last two arise only on conflicting
  proposals.
- `first` includes the position before End. `end` isolates that last turn in
  every paragraph. `real`, `two`, `three` and `six` require that many remaining
  positions. `full` includes replies ending early and requires getting the stop
  right. `short` isolates one to five real positions followed by End.
- `clear` excludes complete paragraph matches or shared 32-position runs.
  `middle` also trims 5% at each book edge. `letters` requires alphabetic
  targets throughout. `interior` applies the stricter centered test in the plan.
  `no_letters` and `four_letters` count sixes with zero or at least four
  alphabetic positions. `clear_four` requires the latter in a clear paragraph.
  `unknown_last` requires a last visible Mass absent from training.
- A `new` six is absent from training. Of these, `book_only` is already present
  in the supplied book and `unseen` is absent there too. Prefixing a group with
  `clear_` also applies the paragraph screen.

The book tables give principal +1 and six comparisons by Gutenberg ID. The
proposal tables count abstentions, immediate stops and six real positions
written, even when the author stopped earlier. For return and J, `changed`
counts differences from their literal fallback. `changed_six` counts changed
proposals with six real positions. Novelty and its hits among these proposals
are measured independently from novelty of the author's answer.

In the origin tables, `support` covers every J column ballot passing its gate.
`word_support` requires an alphabetic next Mass in the reference. Source means
the observed location of support for the winning first Mass. Evidence compares
local width with training width. For the `target` and `offer` rows the
alphabetic Mass is absent from training. Source then means where this spelling
has previously occurred in the book. Evidence gives the number of such
occurrences. J width zero means its gate did not apply. Return width is the One
width. All widths of six or more share a row. Examples use zero-based book
paragraph and split request numbers. The cut counts the visible positions in the
paragraph. Only the last twelve are displayed.
