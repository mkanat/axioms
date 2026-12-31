# Reproducing these comparisons

Run at the repository root. Python 3.12 or later uses the standard library for
these commands. The readers compile with C++20 and use the little-endian tables
in [the shared layout](../files.md). All commands can run locally without
looking up any English outside of those files.

For a self-contained example with no downloaded data, run
`python3 -m ai.training.prose.joint.demo`. The [walkthrough](demo.md) explains
its five invented paragraphs and its decisions.

## Inputs

Prepare the [paragraphs](../../corpus/links/README.md),
[training index](../../corpus/links/index/README.md),
[literal controls](../literal/reproduce.md) and [overlap checks](../overlap/)
first. The ordinary training text and its posting list together map roughly 26
GiB. Running several independent full-corpus writers at once can evict one
another's pages. One worker suffices. The table of triples streams the training
text once and retains a separate count table of about 1.2 GB on development. The
[realignment](recur/plan.md) and [repeated origin](repeat/plan.md) also require
the [literal catalog](../literal/live.md). For the
[single-position transfer](exchange/plan.md), prepare the independently chosen
[return replies](../returns/support/plan.md) so that its comparison can be
reproduced.

Use the [pilot](../pilot.py) with its own literal, overlap and catalog files for
a quick rehearsal. In each command using a partition below, use `dev --pilot` in
place of `"$split"`. The pilot retains the published full-sized preferences for
exercising the live reader. The pilot score comparisons have empty overrides for
the selected literal control and the other return writer. Pilot `publish judge`
only writes a rehearsal header under the pilot output directory.

## Position observations

Start with the original independently chosen ballots and keep the same
procedures for both partitions. The first three observations in
[the tied-column study](shapes/plan.md) run on the same fixed sample of whole
articles.

```sh
split=dev
python3 -m ai.training.prose.joint.run write "$split" --threads 2
python3 -m ai.training.prose.joint.run emit "$split"
python3 -m ai.training.prose.joint.gap.run write "$split" --workers 2
python3 -m ai.training.prose.joint.gap.run emit "$split"
python3 -m ai.training.prose.joint.gap.run emit "$split" --whole
python3 -m ai.training.prose.joint.shapes.run select "$split"
python3 -m ai.training.prose.joint.shapes.run observe "$split"
python3 -m ai.training.prose.joint.shapes.run rank "$split"
```

The output root is `tmp/symbols/prose/joint`. The earlier-origin writer stores
the chosen offset and ten alternative decisions per opening in `<split>.rows`.
The original `<split>.primary` contains only changes to the first Mass relative
to One Column. The one-difference writer stores a minimum width for every
opening and five ballots in `gap/<split>/forecasts` wherever it found any
eligible sites. Its `firm.column` and `main.whole` include **all assignments**.
Companion `.changes` files include only changed full replies against the
corresponding One choice. At the first horizon two different full replies can
have the same first Mass.

## Choosing a rule and recording answers

Development is the only choice point. The rank order for ties is specified in
[selection.md](selection.md). Reproducing the choice in a temporary output
directory leaves the code intact.

```sh
python3 -m ai.training.prose.joint.publish judge dev
cmp tmp/symbols/prose/joint/selected.hpp ai/training/prose/joint/selected.hpp
sha256sum -c ai/training/prose/joint/selected.sha256
```

`publish issue` reads the selected constants, training text and saved ballots.
It opens no evaluation text. The six exchange ledgers use the
[seven-integer layout](../files.md). The paired names are `rare_next` and
`rare_six`, `gap_next` and `gap_six`, `next` and `six`. Prefix each with the
partition and a period. An assignment is present even when its words happen to
agree with a literal comparison. The interface for [arbitrary prompts](live.hpp)
returns the **address of the first proposed Mass**, including End. A zero
address means to defer to the caller's literal answer. The native gap ballot
stores the address one earlier.

```sh
python3 -m ai.training.prose.joint.publish issue "$split"
python3 -m ai.training.prose.joint.publish verify "$split"
python3 -m ai.training.prose.joint.review "$split" --verify
python3 -m ai.training.prose.joint.review "$split" --gap --verify
python3 -m ai.training.prose.joint.shapes.run report "$split"
```

For the unseen partition set `split=test`, repeat the observation and issue
commands, then run `python3 -m ai.training.prose.joint.publish judge test`
before `follow`. Its two choices at each horizon are taken from the earlier
development tables. No test ranking changes the header. The additional check
scores the actual ledgers against the selected literal answers, verifies every
matched paired total and checks a fixed sample of joins.

```sh
python3 -m ai.training.prose.joint.follow "$split"
python3 -m ai.training.prose.joint.alternatives.run "$split"
python3 -m ai.training.prose.joint.books.scores wiki "$split"
```

The final two commands compare [answers in other articles](alternatives/) and
[contributions from different articles](books/). The latter also gives separate
instructions to rebuild observations in books. The rehearsals for the article
weighting use `books.scores pilot dev` in place of `wiki`.

The [comparison allowing an additional word](spacing/) has its own four
commands. Use the same earlier one-difference ballots and published decisions
for that follow-up. It starts with a fixed subset of whole articles.

## Transfer and repeated writing

The following studies use the earlier observations. They never change
`selected.hpp`. First transfer from a differing position to another position.
Next compare copying each reply with re-aligning after each word. Then treat the
linked occurrences of a repeated Mass as a fresh origin. `exchange.run all` runs
four separate programs in order. To pause after filing proposals, use `write`
followed later by `prove`, `report` and `check`.

```sh
python3 -m ai.training.prose.joint.exchange.run all "$split"
python3 -m ai.training.prose.joint.recur.run write "$split"
python3 -m ai.training.prose.joint.recur.run report "$split"
python3 -m ai.training.prose.joint.recur.interval "$split"
python3 -m ai.training.prose.joint.repeat.run write "$split"
python3 -m ai.training.prose.joint.repeat.run report "$split"
python3 -m ai.training.prose.joint.carry.run write "$split"
python3 -m ai.training.prose.joint.carry.run report "$split"
```

The [last comparison](carry/) starts again from every confirmed whole transfer.
The writer saves the observations after the inserted words and all
twelve-position ballots, including an explicit decision to defer for an empty
set of observations. Use the accompanying witness counts to read the records in
sequence in the [published layout](carry/read.hpp).

The [second substitution](slot/plan.md) uses the same one-difference ballot but
an independent measure of the other positions occupied by X and Y. The survey
only counts possible costs. Both decisions use the original donor's tail. The
common scorer checks them with the two corresponding literal fallbacks. In
`slot/<split>/`, `all.tsv` and `pairs.tsv` report both horizons, `pairing.tsv`
reports one. The two `.checked.tsv` files show the shared scorer using the
column fallback.

```sh
python3 -m ai.training.prose.joint.slot.run survey "$split"
python3 -m ai.training.prose.joint.slot.run write "$split"
python3 -m ai.training.prose.joint.slot.pairing write "$split"
python3 -m ai.training.prose.joint.slot.run report "$split"
python3 -m ai.training.prose.joint.slot.run check "$split"
python3 -m ai.training.prose.joint.slot.pairing report "$split"
```

The [interactive comparison](recur/show.py) takes ordinary English. It uses only
the training index, catalog, spelling table and training article boundaries.
Each direct answer is six positions or through End. A separate line appears when
re-aligning after every proposed word changes the result.

```sh
python3 -m ai.training.prose.joint.recur.show --pilot "the city is in"
python3 -m ai.training.prose.joint.recur.show "the capital of the province is"
```

## Independent checks

- [Earlier-origin ballots, omitted positions and cross-page support](check/)
- [Search completeness and one-difference votes](gap/check/)
- [Insertions, deletions and their training witnesses](spacing/check/)
- [Joint-position counts and the spelling alternatives](shapes/check/)
- [Transferring a single position](exchange/check/)
- [Re-aligning after an inferred word](recur/check/)
- [Earlier occurrences of the same changed Mass](repeat/check/)
- [Selected pairs of positions in longer replies](carry/check/)
- [A second substitution in the same opening](slot/check/)
- [Alternative continuations on other articles](alternatives/check/)

The separately written checks include exhaustive small-corpus tests. A full-size
sample cannot rule out errors elsewhere. The common [scorer](../score.cpp)
checks first and six-position totals from the issued files. To run the small
unit checks and verify the preserved versions from the different stages, use the
following commands.

```sh
python3 -m unittest $(find ai/training/prose/joint -name 'test*.py' | sort)
find ai/training/prose/joint -name '*.sha256' -exec sha256sum -c {} +
```
