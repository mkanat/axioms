# From repeated frames to an ending

[Similarity from Symbols](../../../symbols.md) supplies alignment by Mass,
treating a Collection as a unit, recording positions relative to multiple
origins, and using similar Mobility to align again. The combined evidence,
priorities and cutoffs here are tests of those ideas. The
[development record](design.md) was fixed before the new test.

## What was counted

Use the same 1,635,630 unlinked English training texts as the earlier
[completion study](../continuation/README.md). Keep punctuation and boundaries
and fold case. Align rows of the form `L X R` and `L Y R`, with whole ordered
left and right parts unchanged. This time allow the changed part to be one to
**eight** tokens starting with letters, retaining at least two such tokens
outside it. Discard any frame that admits more than eight distinct occupants.
Require both first and last Masses of the two forms to differ. This eliminates
padding by words shared at the edges of the exchange.

An observation is one shared frame, even if a row was repeated. For memory,
[group by](collect.py) the total length left over and by the position of the
cut, so that each `L,R` is visited once. [Merge the tables](index.py) for
4,226,294 observations of **3,049,659 distinct exchanges** among **1,514,819
forms**. Of those exchanges 2,799,364 had one observation, 149,956 had two,
37,930 had three and 62,409 had more.

With $c$ distinct shared frames and $a,b$ occurrences of the two forms, coverage
is $c/(a+b-c)$. Occurrences include repeated rows, short texts and crowded
positions. Thus one shared frame may be a large fraction of the available
evidence. The main comparison prefers the greatest shared count, breaking ties
by coverage. Remaining ties take the first offer, scanning shorter source spans
first and then target spellings in order.

## What could be written

Give the complete first utterance and stop the second just after the first
difference. Start the replacement at that difference in both versions. Try every
exchange above satisfying the visible beginning. Finish the replacement and
append the rest of the source after the interval it consumed. Require at least
one lexical token remaining. Up to **seven hidden positions** may be filled from
the new Collection. The long rule itself changes only one interval.
[The earlier system](../continuation/README.md) can also insert, delete and move
Collections. Preserve its selected answer when it used a movement at Start or an
empty interval, or if no exchange fits here. Otherwise the proposed exchange
must exceed the earlier change's coverage or zero if the earlier rule simply
copied after realignment.

[The comparisons](study.py) keep that last check except where indicated.

| Rule         | Change to the comparison                                                                                                                                                    |
| ------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `base`       | Use only the complete earlier procedure.                                                                                                                                    |
| `short`      | Use the wider table but allow at most three tokens in either member.                                                                                                        |
| `wide`       | Use the whole wider table, preferring shared count.                                                                                                                         |
| `unguarded`  | Let the best wide offer override every earlier answer when available.                                                                                                       |
| `repeat`     | Require at least two shared frames.                                                                                                                                         |
| `narrow`     | Require three frames with three other words and at most four alternatives, still preferring the total shared count.                                                         |
| `reciprocal` | Require a unique reverse winner given the entire proposed Collection and the first Mass of the original. Compare all partners with that first word by count, then coverage. |
| `coverage`   | Prefer coverage, then shared count.                                                                                                                                         |
| `spelling`   | First prefer the fraction of characters aligned in order, ignoring spaces, then count, then coverage.                                                                       |

## Can a third form connect two others?

For an apparent exchange from `X` to `Y` look for a third form `Z` such that
`X,Z` have shared at least two frames and `Z,Y` have independently shared at
least two. Try using `Z` as the common origin. The two sets of frames can
overlap. To pick one proposed change maximize the lesser coverage on its two
steps and then the lesser count. Require the same distinct first and last Masses
on the outside forms. Also check only offers for which **no direct exchange**
between the outside forms was in the new table. That absence applies to this
table's limits, including its exclusion of crowded frames.

Compare against replacing the second `Z` with another Collection. Bin by number
of words, number of uses and number of partners with at least two shared frames.
The first count is exact. For the other two, use ranges between successive
powers of two. Within each bin order the forms by a fixed digest and give each
the next origin cyclically. Of 116,502 origins, 56 are alone in their bins.
Repeat with [four further shuffles](permuted.py). Count bare proposals with
abstentions as misses. Compare outcomes on the same prompts with proposals from
both sides. We also try writing the proposed words only when the earlier system
had fallen back on copying.

[Lookup](book.py) keeps all repeated exchanges. It prunes single observations
that cannot match a visible source interval and first changed word. Reverse
comparisons read all partners. No references, translation links, owner fields or
IDs enter the selection.

## Reproduce

Use Python 3.12 or newer at the repository root. Start from
[the fixed Tatoeba export](../../corpus/tatoeba.md) and
[the earlier training tables](../continuation/comparisons.md#reproduce). Keep
`REPHRASE_TRAIN` unset. The earlier panel command must have run for all three
widths to mark which components to exclude. To reproduce development as well,
prepare the earlier development exclusions and panels first.

```sh
python3 -m ai.training.linked.questions dev
python3 -m ai.training.linked.continuation.panel dev
python3 -m ai.training.linked.longer.collect
python3 -m ai.training.linked.longer.index
sha256sum -c ai/training/linked/longer/training.sha256
sha256sum -c ai/training/linked/longer/freeze.sha256
python3 -m unittest ai.training.linked.longer.test_run ai.training.linked.longer.test_trace
python3 -m ai.training.linked.longer.panel test
python3 -m ai.training.linked.longer.study test
python3 -m ai.training.linked.longer.permuted test
sha256sum -c ai/training/linked/longer/predictions.sha256
sha256sum -c ai/training/linked/longer/permutations.sha256
python3 -m ai.training.linked.longer.evaluate test
python3 -m ai.training.linked.longer.permuted test --score
python3 -m ai.training.linked.longer.audit test
python3 -m ai.training.linked.longer.review
python3 -m ai.training.linked.longer.review --score
python3 -m ai.training.linked.longer.absence test
python3 -m ai.training.linked.longer.recoveries
python3 -m ai.training.linked.longer.recoveries --score
```

Scratch files stay in `tmp/symbols/linked/longer/`. The training table of pairs
is binary, four little-endian unsigned 32-bit integers per entry. These are
zero-based line numbers of the forms in `forms.tsv`, shared frames and narrow
shared frames. Each `.jsonl` prediction retains both words and form numbers. The
`.results` file contains counts by reference and subset. The two review commands
reconstruct the displays and count the [saved judgments](judgments.tsv). The
final three commands add exploratory checks of unrestricted direct evidence and
[blind readings of rare recoveries](recoveries.tsv). These checks followed the
test. None of these commands invokes an external model.
