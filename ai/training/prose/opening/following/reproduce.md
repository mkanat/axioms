# Continuing from the writer's own prefix

Start with the [main opening transfer](../reproduce.md) at the original
threshold and the [literal](../../literal/) and [exposure](../../overlap/)
ledgers. The [training position index](../../files.md) is required by the fresh
literal lookups. The programs use Python 3.14, the standard library and GNU
C++20 on a little-endian machine. Run the following from the repository root.

```sh
python3 -m unittest ai.training.prose.opening.following.test_following
sha256sum -c ai/training/prose/opening/following/design.sha256
for s in dev test
do
    python3 -m ai.training.prose.opening.following.run "$s"
    python3 -m ai.training.prose.opening.following.score "$s"
done
```

For a small dry run, add `--pilot` to each of the last two commands on `dev`,
after the earlier pilot stages have been run.
[The independent fixtures](test_following.py) force length changes, an earlier
End, different second votes, changes of the hidden reference, a restarted
decision and errors in the generated prefix.

## What is available when writing

The [first pass](replies.cpp) reads the original six-position winning vote and
its earliest supporter, checks that this vote really supplied the opening
positions, and enumerates other training sites with the same winning vote.
Support requires agreement **before** substituting the Masses of X. Each site
has its own Y and return offset. Sites can have different widths of Y. At each
event the program checks the count, tie order, complete block and following
words against the original votes and decisions. The initial prefix is taken only
up to the cut in the current paragraph.

The [new literal vote](../../literal/votes.hpp) reads all training positions
matching the longest suffix of a **generated** prefix. It may reuse an already
counted vote for the exact same longest suffix. It cannot look up the decision
of the same numbered request in a withheld paragraph. The
[original live writer](../live.cpp) receives the generated prefix and this new
width W. No author-supplied Mass after the cut is sent to either restarted
writer.

[The launcher](run.py) builds temporary programs and decision files. It finishes
both views before publishing them to
`tmp/symbols/prose/opening/following/<split>/`. A fresh scoring pass can then
read the author-supplied text. Each numbered cut is independent. The program
carries the whole proposed block forward and never replaces a generated token
with an author's token to correct an error.

## Files

- `generation` gives the number of first proposals per target position and width
  and the number already containing End in the primary view.
- `beyond.records` and `edge.records` are [records](records.py) of 70
  little-endian 32-bit unsigned integers. The first 18 have the field names in
  `Start`. They record the original request, chosen supporter, widths and vote
  counts, then the three freshly matched literal widths, two new vote totals and
  whether both continuations from the first supporter have six ordinary
  positions. Ten positions follow for the generated block, padded with zeros.
  Seven replies of six positions each follow in `BASE` order.
- `.requests` and `.live` contain the exact
  [live calls](../reproduce.md#calling-a-rule-on-other-prompts) and outputs on
  nonterminal generated blocks. `again` uses the fresh live decision if it
  switches, otherwise the fresh literal vote. A missing reply is an abstention.
  An explicit End uses zero.
- In `.scores` every rule has the same denominator within a panel. `n` counts
  nonterminal blocks, `n6` the subset with six real positions left after the
  proposed length g. `placed` checks X at the intended position. `head` and
  `head6` count correct first blocks in `n` and `n6`. `given` counts
  nonabstentions. `first`, `six` and `through` require the correct block and
  then the next position, next six real positions or agreement through an
  earlier End or six. `suffix6` ignores all errors in the block and checks just
  the six following positions on `n6`.
- In `.pairs` each comparison counts different continuations, paired gains and
  losses of **exact chains**, and articles with positive and negative net
  changes. All are on `n6`. `.check` gives first proposals, distinct articles,
  earlier terminals, restarts and verified restarts. Some counts are absent if
  there are none.
- In either view `overlap` refers to events where the original six-position vote
  agreed on at least one position after X. The primary view still starts the new
  continuation **after all six**. `no_overlap` starts after an X that reached at
  least position six. `partial` requires more than six to finish X.
  `changed_width_full` requires six ordinary proposals from both the fixed and
  moving single supporter. `new_spelling_same_width` means X differs from Y at
  equal width. `unknown` requires some individual Mass of X absent in training.

[Scoring](score.py) checks that the two views agree on their common prefix and
that they coincide wherever both take the same g. On every correct nonterminal
generated block both fresh forecasts, including the literal width and opening
switch, must agree with the independent all-prefix decisions for the original
paragraph at that point. `unseen` uses the literal width at the last position of
the author's entire answer to detect absence of that sequence anywhere in
training. Only this scoring pass reads those original future decisions.

## Second votes and examples

The [additional audit](again.md) reads the second votes after scoring. It uses
the width and offset of each winning proposal only where the live writer
actually switched. The full counts must reproduce the original restart and
supporter totals. The [viewer](show.py) prints particular development cases with
their training sources and the two generated blocks.

```sh
p=ai/training/prose/opening/following
sha256sum -c "$p/freeze.sha256"
sha256sum -c "$p/again.sha256"
sha256sum -c "$p/again_dev.sha256"
python3 -m unittest ai.training.prose.opening.following.test_again
python3 -m ai.training.prose.opening.following.again dev
python3 -m ai.training.prose.opening.following.again test
python3 -m ai.training.prose.opening.following.show dev 1192440
```

In `again.chains`, `same` allows the second return to be partial, `complete`
requires it to fit, and `twice` additionally requires exactly two occurrences in
the prefix presented on restart. The counts of `wins`, `losses`, `up` and `down`
compare the restarted opening and restarted One. In `again.positions`, `placed`
counts the predicted placement independent of errors in the first block. `both`
and the controls require that block to be right. The last three columns count
only cases where the first offset remains a possible start, and compare using
the second proposal with using that first offset again.
