# Reproducing the expansion study

Start at the repository root with Python 3.12 or later and a C++20 compiler
called `g++`. The recorded results use Python 3.14.11 on Linux. Changes in
Unicode tables can affect letters and case folding. This study uses the standard
library and reads the [full articles](../../corpus/articles/README.md). First
follow that page through the lookup step. For the independent overlap check also
prepare its four position indices.

All generated observations, passages, answers and reader packets go under
`tmp/symbols/initials/expand/`. Allow roughly 3 GiB extra space and half an hour
for a serial replay on this machine after corpus preparation. The writer itself
needs about 1 GiB. The overlap check touches large memory-mapped files.

## Preparation

The [design](plan.md) and analysis sources in [before.sha256](before.sha256)
were hashed together before extracting the test cases for this task. The
interactive front end and reports were added later.

```sh
sha256sum -c ai/training/initials/expand/before.sha256
python3 -m unittest ai/training/initials/expand/test*.py

base=ai.training.initials.expand
data=tmp/symbols/initials/expand
python3 -m "$base.observe" train
python3 -m "$base.context" train
python3 -m "$base.context" train --raw
python3 -m "$base.catalog"
```

- [Observe](observe.py) retains every matching pair of adjacent spans in either
  orientation, including overlapping readings. [Context](context.py) then
  applies the page-level and first-use rules and writes a separate partition per
  initial letter. It retains one additional occurrence after an explicit pairing
  for studying the movement of a reading.
- The raw pass uses [first.cpp](first.cpp) to scan every paragraph without
  consulting the pairing rules. It keeps the exact first occurrence of every
  two- to six-letter uppercase spelling per article.
- [Catalog](catalog.py) uses the training pairings to list distinct names and
  their original case variants. [Long.cpp](long.cpp) searches the whole training
  text for these names. Hits are buffered per page until it can check that the
  page never uses the matching uppercase spelling.

## Write, then score

Continue in the same shell. The two splits can be run separately. The additional
raw scans of development and test support cross-checks only.

```sh
for split in dev test
do
  python3 -m "$base.observe" "$split"
  python3 -m "$base.context" "$split"
  python3 -m "$base.context" "$split" --raw
  python3 -m "$base.write" "$split"
  sha256sum "$data/$split.answers/"*.jsonl > "$data/$split.answers.sha256"
  python3 -m "$base.score" "$split" > "$data/$split.scores"
  python3 -m "$base.pairing" "$split" > "$data/$split.pairs"
  python3 -m "$base.overlap" "$split" > "$data/$split.overlap"
done
python3 -m "$base.review" test packets
python3 -m "$base.review" test report > "$data/test.review"
for stage in train.context train.first expanded dev.context dev.first test.context test.first test.readers
do
  sha256sum "$data/$stage/"*.tsv > "$data/$stage.sha256"
done
sha256sum -c ai/training/initials/expand/checks.sha256
```

[Write](write.py) accepts the observable prompt from each case, retaining a
digest of it, every proposed name, the proposed next positions and a
representative training witness. The [alignment](align.py) counts supporting
positions with page sets stored as integers. [Continuation](continuation.py) and
[longer](longer.py) implement the two changes of origin.

[Score](score.py) verifies the prompt digests and joins the saved guesses to the
held-out answers. The `expand` lines count exact names, the `next` lines count
exact next tokens or End. The header gives the column order. On a `changes`
line, `A/B` compares A against B on identical queries. A gain is a correction of
B, a loss the reverse. The `equal` column is the mean difference in accuracy
across distinct short spellings. The `min` and `max` columns are the smallest
and largest net gain in counts after removing one such spelling. A `both` entry
is the number of pairs with both names recovered followed by the number with the
two names exactly exchanged.

[Pairing](pairing.py) makes a separate, closed comparison of two given next
tokens. [Overlap](overlap.py) checks for training text reuse across the whole
snapshot. The isolated panels in these reports are defined in the
[plan](plan.md). Counts in overlapping panels should never be added.

## Reader check

[Review](review.py) rebuilds the packets from the saved guesses. The method and
reference identities remain outside the packets. Each line gives an opaque code,
a proposed name in lowercase and the local passage with the target in square
brackets. Sessions are numbered 0 through 11. Each code occurs in two sessions,
separated by six. No session receives two proposals for the same passage.

The [archived ratings](ratings.tsv) contain each code and two letters in
reader-number order. The report replays those judgments. A fresh group of
readers could give different answers. The original instructions asked for Y when
the bracketed spelling likely meant the proposed name, N when the reading was
incompatible, U when evidence was insufficient and X for an unreadable fragment.
Retain uncertain cases. The label, alternative, chosen and common roles can
share the same two judgments if they give the same answer for an item.

## Try a completion

After training preparation alone, a line ending in an opening parenthesis
requests the name and closing mark. The mark affects only the display. The
writer sees the same preceding positions in both modes.

```sh
python3 -m ai.training.initials.expand.ask --trace 'After two seasons of Australian rules football he was drafted into the AFL ('
python3 -m ai.training.initials.expand.ask --trace 'The union joined other unions affiliated with the AFL ('
python3 -m ai.training.initials.expand.ask --trace 'When the two professional leagues merged with the NFL he had played in the AFL ('
python3 -m ai.training.initials.expand.ask --trace 'The union joined other unions affiliated with the AFL'
```

The last command prints the ordinary next token, the reading and the two
transfer proposals. A trace gives the training page ID, zero-based paragraph in
the entire training split and the positions it has in common with the prompt.
The reader assumes a first use and requires a training spelling with at least
two supported meanings according to the study rule.
