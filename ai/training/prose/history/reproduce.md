# Reproducing the article histories

Use Python 3.12 or later, a C++20 compiler named `g++`, and a little-endian
machine with the [shared prose inputs](../files.md). Only the standard libraries
are needed. The full data stay in `tmp/symbols`. This experiment uses its own
subdirectory `tmp/symbols/prose/history`, with a separate `pilot` subdirectory
for the small check. Allow about 12 GiB of additional storage per full split,
plus working space when repeating a stage. Each stage uses one process and reads
the shared training text and other large inputs through read-only file mappings
or sequential reads. A mapped working set may include most of the 13.8 GB
training text.

## Checks on short inputs

Run these commands from the repository root. The unit checks construct private
integer tables from invented paragraphs. They cover article resets, unseen
spellings, ties, short histories, End, changes to a hidden suffix, one change of
origin in each direction, changing a single proposed position and choosing
between equally supported training replies.

```sh
python3 -m unittest ai.training.prose.history.test_history
```

With the [English paragraphs](../../corpus/links/README.md) available, use the
first 6,000 training and 500 development articles for the pipeline check. Skip
the first three commands if the shared pilot files already exist.

```sh
python3 -m ai.training.prose.pilot
python3 -m ai.training.prose.literal.write dev --pilot
python3 -m ai.training.prose.overlap.run dev --pilot
python3 -m ai.training.prose.history.run all dev --pilot
python3 -m ai.training.prose.history.audit dev --pilot
python3 -m ai.training.prose.history.publish dev --independent --pilot
python3 -m ai.training.prose.history.publish dev --pilot
```

The [independent Python audit](audit.py) checks **every** pilot opening. It
scans each physically visible history, checks the supplied control length and
permutation inventory, reconstructs all five direct ballots and the two partial
+1 votes, and verifies six-position exposure by searching the original visible
positions. It checks all eight second-pass choices, all proposed replacements
including both one-sided controls, all restricted training ballots, 39 variants
for tied columns, 13 rules for marking positions and the paired later clues. It
compares the Python writers with all exchange ledgers. The pilot and full sample
use the training ballot files as given. Independent checks of that component
belong to the [literal study](../literal/). The pilot has 75,452 requests in
1,654 paragraphs. On our run the full pilot audit took a few minutes. We
repeated all pilot stages using `-O1` in place of `-O3` and adding
`-D_GLIBCXX_ASSERTIONS`, `-fsanitize=undefined` and `-fno-sanitize-recover`. The
47 output digests agreed.

## Larger study

Prepare the shared training index, both literal ballots with their compact
witnesses, and the overlap tables. Running `all` uses the settings recorded
after development. Every writer runs before any study score is produced. The
stage names also work singly in place of `all`. During development we ran
`local` and `score` first to compare the prespecified alternatives. After that
comparison the choice command reproduces the selection in [the plan](plan.md).

```sh
python3 -m ai.training.prose.history.run all dev
python3 -m ai.training.prose.history.publish dev --choose
python3 -m ai.training.prose.history.audit dev
python3 -m ai.training.prose.history.publish dev --independent
python3 -m ai.training.prose.history.publish dev
```

For test, use the same commands with `test` and omit `--choose`. The choice
command accepts only development. The full audit checks each shuffled paragraph
and every 4,093rd opening starting at zero, including missing proposals. Set
`--stride 1` to rescan every cut. This can be slow.

The [freeze record](frozen.sha256) covers the plans, code and development
reports. The two primary test outcomes are the next position using the selected
column writer and six real positions using the selected whole writer. Follow-ups
are replications of exploratory comparisons on development. The many related
comparisons and overlapping requests make the reported standard errors
descriptive. Verify the versions used before running test.

```sh
(cd ai/training/prose/history && sha256sum --check frozen.sha256)
```

`publish` checks paired arithmetic, the full partition of real sixes by
exposure, identical counts for the published decisions and their original rules,
agreement between independently scored combinations, and the impossibility of a
literal six absent from all of its sources. It writes a compact selection of
comparisons, the six small complete tables and SHA-256 digests of the full
ledgers to `report/<split>` under the work directory. Compare these with the
archived version.

```sh
here=$PWD/ai/training/prose/history
work=$PWD/tmp/symbols/prose/history
for split in dev test
do
    diff -r "$here/results/$split" "$work/report/$split"
    (cd "$work" && sha256sum --check "$here/results/$split/outputs.sha256")
done
```

## What the files record

Each filename starts with the split name and a dot. Binary integers use the
shared little-endian four-byte format unless specified. An **origin** always
identifies the last aligned Mass. A **donor** in the replacement study
identifies the alternative Mass itself.

| Stage                    | Outputs                                                                                    | Meaning                                                                                                                                                                                                                                                 |
| ------------------------ | ------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [local](local.cpp)       | `local`, `sources`, `permuted`                                                             | Every request has five eight-integer ballots E, P, J, S and U, then +1 width and origin for P and J. Separate files give each U source's first training row and visible length, and the shuffled text.                                                  |
| [write](write.cpp)       | `change`, `sixchange`                                                                      | Seven integers for each changed request, with column and whole literal fallbacks respectively. Omission preserves that fallback.                                                                                                                        |
| [revisit](revisit.cpp)   | `pivots`                                                                                   | [Eight fields](pivots.hpp) for each eligible change of origin, keeping the best width and latest offset even if the emitted text stays the same.                                                                                                        |
| [slots](slots.cpp)       | `slots`                                                                                    | [Eleven fields](slot.hpp) per eligible alternative, including the zero-based position inside the reply and both one-sided witnesses.                                                                                                                    |
| [restrict](restrict.cpp) | `filters`, `mobility`                                                                      | [Sixteen bytes](restrict.hpp) per narrowing of the training ballot. The two support counts are two bytes each and the final four indicators use one byte each. The separate four-byte mask per request records the training variations described below. |
| [extract](extract.cpp)   | `J-rest`, `E-rest`, `E-rare`, `E-top`, `J-phrase`                                          | Five sparse exchanges of the [development interventions](follow.md), seven integers each.                                                                                                                                                               |
| [tie](tie.cpp)           | `ties`                                                                                     | Sixteen bytes per changed training witness. Request and training origin take four bytes each. A 64-bit mask identifies [the associated rules](tie.hpp), least significant bit first.                                                                    |
| [elect](elect.cpp)       | `J-vote`, `J-frame`, `J-count`, `J-both`, `T-any`, `J-all`, `J-global`, `J-full`           | Seven integers per changed tied-column reply. The [live equivalents](columns.py) use the same mask order.                                                                                                                                               |
| [roles](roles.cpp)       | `roles`, `J-elected`                                                                       | Seven integers per [accepted placement](roles.hpp). The separate sparse exchange `J-elected` records the seven-integer changes **relative to J-full**.                                                                                                  |
| [clues](clues.cpp)       | `clues`                                                                                    | Twenty bytes per [matched pair](clues.hpp). Three 32-bit integers give the request and two training origins. Three 16-bit masks indicate membership in E, P and U. The last bytes give the zero-based position and comparison flags.                    |
| [score](score.cpp)       | `direct.tsv`                                                                               | Fixed rules, availability, matched controls and reference exposure.                                                                                                                                                                                     |
| [focus](focus.cpp)       | `focus.tsv`, `sixfocus.tsv`, `returns.tsv`, `events.tsv`                                   | Validate both exchange files, separate controls and locations, and count copies of generated sixes.                                                                                                                                                     |
| [replay](replay.cpp)     | `revisit.tsv`, `slots.tsv`, `filters.tsv`, `mass.tsv`, `examples.tsv`, `slot-examples.tsv` | Compare second passes with original proposals, count the selected word alone, and record the first qualifying six-position change per article, method and effect in doubly screened rows.                                                               |
| [probe](probe.cpp)       | `probe.tsv`, `probe-examples.tsv`                                                          | Check the five extracted interventions against alternative choices at the same cut.                                                                                                                                                                     |
| [repeat](repeat.cpp)     | `period.tsv`, `progress.tsv`, `stops.tsv`                                                  | Count immediate repetitions and End conflicts.                                                                                                                                                                                                          |
| [ballots](ballots.cpp)   | `ballots.tsv`, `disputes.tsv`                                                              | Measure the effect of choosing among tied training rows, then restoring the agreed rows.                                                                                                                                                                |
| [placed](placed.cpp)     | `placed.tsv`                                                                               | Compare placement rules and the effect of changes earlier in a proposal.                                                                                                                                                                                |
| [layers](layers.cpp)     | `layers.tsv`                                                                               | Measure what earlier paragraphs add when the fallback ballot already considers Mass frequency in training.                                                                                                                                              |
| [signals](signals.cpp)   | `signals.tsv`                                                                              | Compare possible next words using a later word in the same training proposal.                                                                                                                                                                           |

The direct ballots follow [the shared schema](../files.md). Within an article
the distinct-source count is the number of paragraphs. The two partial fields
record the winning +1 Mass by a witness. If only earlier paragraphs vote in J,
its complete ballot's final survivor supplies this same first Mass. End and
silent abstention are distinct throughout.

Each seven-integer exchange gives a request number and six reply positions.
Every `extract` and `elect` exchange is relative to the One column training
reply. Omission means use the corresponding fallback. The `roles` records use a
different format. Read request, rule, zero-based reply position, absolute donor
position, left and right widths and finally a flag for whether rotating the
strict marks changes them. The sparse `J-elected` replies and all other answers
in a given exchange file have increasing request numbers.

## Reading the comparisons

`scores.tsv` keeps selected rows of the full score tables. The first column
identifies the full file. `cuts` counts the common denominator. `base` and
`hits` are exact correct answers before and after the change. `gains` and
`losses` count the two directions of a switch in correctness. `changes` counts
different replies at the requested width, including changes between two
incorrect answers. `written` counts all nonempty answers, including End.

`active` counts applications of a gated intervention, including those that
reproduce the original output. In an unconditional comparison of two standalone
ballots every included request is active. Read availability from the individual
writer's row. `pages`, `up` and `down` count represented articles, positive and
negative net changes. `mean_pp` and `se_pp` give the equally weighted article
mean and its descriptive standard error in percentage points. With one article
the standard error is undefined. `top10` sums the ten largest positive net
article changes in hit counts. See [the counters](metrics.hpp).

- `next` includes End. `ending` only asks for immediate End. `real`, `two`,
  `three`, `six` require that many real positions to remain. `words` requires
  six alphabetic Masses. `untrained` excludes sixes present in training.
  `unseen` also excludes those visible anywhere in E or P. `short` requires the
  entire remaining text with End when fewer than six real tokens remain.
  `through` pools those requests with the real sixes. An earlier wrong position
  invalidates the whole reply.
- In `direct`, `one.whole`, `three` and `three.whole` share the one-occurrence
  column ballot as baseline. The suffixes `match`, `longer`, `pair`, `near`,
  `multiple` and `strong` are the exact [replacement rules](choices.hpp). A
  matched comparison such as `other-earlier.w2.single` puts U first and E
  second. Both have width two and one supporting position. `equal` means the
  same number of supporting positions, `w5` includes larger equal widths.
  `observed.TEP` means the true six occurs in all three sources. A dash in place
  of a letter means absence. These rows compare the one-occurrence column ballot
  with J alone.
- In `focus` and `sixfocus` the plain rows compare the selected literal ballot
  with J under its selected rule. `over-P` replaces the baseline with P under
  the same rule. `clear` excludes a whole-paragraph or 32-token training match.
  `separate` applies that same screen against earlier paragraphs too. `interior`
  follows the [location check](plan.md). `unknown.earlier` requires that the
  next spelling is absent from training and last occurred in E. `unknown.within`
  requires its most recent visible occurrence in P. `short-P` and `short-J`
  compare the full with the partial +1 ballot under the fixed pair rule.
  `article.first` keeps the first activated request with six real positions in
  each represented article. `origin.E` and `origin.P` identify the final
  surviving witness. Both sources could have contributed to its vote.
- In `revisit` the first letter supplies the proposal, the second the new
  origin. Ordinary rows compare to the first proposal. `shifted` uses the
  training ballot one position earlier as a displaced control, which may take in
  context before the proposed opening. `survived` uses the answer to isolate
  where the first j Masses were correct. It is a diagnostic. In a joint
  comparison such as `J.pair.both` the direct gate takes J or T first, then
  considers the opposite source, counting only active pivots.
- In `slots`, `two-sided` requires two matches on each side. `broad` requires
  four in total. `repeated` counts two occurrences of the selected spelling
  anywhere in that source and `confirmed` requires two votes at the selected
  alignment. `internal` means the left match did not reach into the supplied
  opening. `mass.tsv` counts the chosen position alone. `neither` counts correct
  two-sided choices missed by both one-sided votes. The `panel` subset has 2–256
  training alternatives at width at least three. At zero-based position k in
  0–4, bits k, k+5 and k+10 indicate a different alphabetic spelling at that
  position with no further constraint (`varies`), both neighbors fixed
  (`neighbors`) or all other positions fixed (`rest`). The latter condition with
  a repeated article spelling is `rest-repeated`. Bit k+15 records a second
  witness to the original alphabetic proposal there. `one-vote` keeps panel
  cases without this additional support.
- In `filters`, `eligible` covers every opening with 2–256 training witnesses at
  width at least three. `active` requires the chosen criterion to reduce the
  ballot. `equal` and `fewer` compare the chosen first Mass's original vote
  count with the maximum. `kept` and `removed` track the originally chosen
  witness. `known` and `absent` require a different real first Mass present or
  absent in E. `indirect` requires a changed alphabetic first Mass absent from E
  and P. In a comparison between filters this refers to the first-named
  intervention. The final byte of each `filters` record uses bit zero for
  presence in E and bit one for P. `tie` and `unique` refer to the prior first
  vote on changed first positions. `matched` requires both filters to reduce the
  ballot, retain the same number of rows and select Masses with equal original
  +1 support.

### Follow-up comparisons

- In `probe`, each exchange is compared with One on all requests. Its `.active`
  row restricts this to changed replies. For a replacement, `.top` means +1
  retains maximum training support. `.known-position` and `.known-answer`
  require the chosen Mass at that position or the complete answer anywhere in
  the training panel respectively. `.over-left` and `.over-right` keep the same
  slot. In `E-rare`, `.over-*` requires at least one qualifying competitor.
  `.over-U` and `.over-P` may use a clue at +1 and may elect the same winner as
  E. `.over-new-first` excludes the E winner's first Mass but permits an E clue
  later. Only `.over-position` and `.over-band` require a different alphabetic
  first Mass absent from J, an uncommon word in the same later position and no
  uncommon E clue anywhere in the competing proposal. See the
  [follow-up](follow.md) for the frequency comparison.
- In `period`, `P.edge` identifies a final P donor at distance six, `P.close`
  the other distances d ≤ w + 6 and `P.far` longer distances. Among those giving
  d ≤ w + 1 (`P.step`), `P.existing` already has two adjacent copies before
  writing and `P.first-step` completes them with +1. Suffixes `.w4` and `.n4`
  include larger widths and site counts. `restart.once` means no other E or
  non-overlapping P occurrence of the preceding six. A and X mark alphabetic and
  other edge positions, including numbers and punctuation. `guard.edge`,
  `guard.within-six` and `guard.within-one` switch to the E policy at these
  distances. `guard.literal` changes an active J restart back to T, which can
  still repeat. Other guards defer to T in the indicated immediate End disputes.
  Groups outside `guard` compare J with T.
- In `ballots`, use the [tied-column rules](ballots.md). A plain row compares to
  One. `.over.` compares only where **both** tied procedures changed the
  original reply. `.minus.` uses the full denominator. `history-plus-*` compares
  with direct J under the selected width rule, applying the indicated tied vote
  only where that rule declined J. This excludes active direct ballots that
  reproduce T. The `history-plus-full.minus.T.any` comparison keeps those direct
  replies on both sides. `.k1` through `.k6` indicate the first disagreement
  with One. `J.left` here requires a Collection in the proposal ending at the
  disputed Mass.
- In `placed`, `J.mark` compares strict marking before looking for an article
  donor to using One. `J.left` here favors the left width before the right.
  `J.elected` performs strict marking on the `J.full` proposal and compares to
  that proposal. `.changed` requires both a changed proposal and an active
  placement. `J.combined` compares the entire resulting writer with One.
  `.over-mark` compares both complete procedures only where either placement was
  active. `.displaced` uses the union of ordinary and rotated placements where
  the marks differ. `.over.` takes the intersection of active methods, with
  `.matched` requiring identical position and alignment widths. On
  `J.elected.k*` rows k identifies the **replaced** position. `.prior` requires
  a preceding proposal change, `.aligned` a preceding change inside the left
  alignment and `.adjacent` one at k − 1. Within `.only-prior`, the two
  proposals are identical from k onward. `.dependent` means the original strict
  procedure failed to make this same replacement at k. `.new-mark` requires k
  originally unmarked.
- In `layers`, `all.E` compares the combination of direct E and `E.full` to
  `T.any`. Other sources work the same way. In `all.J.over-P`, P is the
  baseline. In `left.J.over-P` only J received a qualifying direct reply.
  `right`, `neither` and `both` complete this partition. `matched` restricts
  `both` to equal widths and witness counts. Equal widths and counts for J and P
  or J and E force all participating sites to be the same. For `.J.over-tie` the
  initial reply is `J.full` alone and `active` counts the qualifying direct J
  decisions. `.J.elected` and `.J.phrase` use the direct J and `J.full`
  combination as baseline and test
  [one further change](ballots.md#earlier-paragraphs-under-the-stronger-training-control).
- In `signals`, `available` compares the earlier of the first pair of
  [training proposals](clues.md) to the later. `first.E` uses this same pair
  when E distinguishes exactly one later Mass, and compares the favored first
  Mass to the other. `seek.E` searches for the earliest qualifying pair
  distinguished by E. The other source suffixes work the same way. The selection
  flags in `clues` use bit zero for first, one for seeking in E, two for P and
  three for U. Each membership mask puts the first proposal in bits zero through
  five, the second in bits six through eleven. `.in-*` compares only where the
  named writer chose a first word within this pair, retaining the original reply
  when it already favored this option. `.over-*` takes the unrestricted writer
  on all the opportunities. `.alone-E` means no difference in E membership at
  any other position. `.absent-P` requires neither clue in P, `.opposed`
  requires opposite E and U decisions on the pair in question, and `.two-only`
  requires the first vote to divide exactly between these two Masses. In `first`
  the two opposed groups E and U concern exactly the same pairs. In `seek` the
  alternative chosen for comparison can differ because each source searches
  independently.

`returns.tsv` classifies the **written** six real Masses, even if the author
stopped sooner. `real` counts those with a six-real reference, `hits` exact
sixes and `separate` emitted sixes in doubly screened rows.

In `events.tsv`, methods E, P and J each include the selected training fallback.
The reference and issued counts measure immediate End for `stop`. For other rows
they count exact repeats of the preceding k real positions when k real positions
exist on both sides of the opening. The `alpha` rows restrict the left side to
alphabetic Masses. `reached` counts offers long enough to make this repetition,
and `correct` requires the author to have made the same repetition.

`progress.tsv` uses the `period` groups and requires six real reference
positions. `reference`, `T` and `J` count immediate six-position repeats. `t1`
to `t6` and `j1` to `j6` count the accuracy of that position **alone**. `exact1`
through `exact6` require a correct opening through that position for J. In
`stops.tsv`, length 0 means immediate End, 6 means six real positions and 7
means abstention. The author length is capped at six as well. Shorter and longer
compare the reply's length with the author's length.

`disputes.tsv` separates the first differing position k of a tied-column choice.
`available` includes a reference End at k, counted in `ending`. `base` and
`hits` count agreement at this position **alone**. `reached` requires every
earlier Mass to agree with the reference. `gains` and `losses` apply the same
requirement when counting replies corrected or spoiled here.

The optional `--independent` command recomputes the five main exact counts,
changes at +1 and six, and article signs at six using
[the separate shared scorer](../score.cpp). It checks both direct writers on all
requests, clear paragraphs, first and later paragraphs, and alphabetic next
positions. It checks the thirteen optional decisions on all requests, then
combines `J-elected` with `J-full` into a temporary One-relative exchange and
checks that result too.

## Inspect one answer

[The Python callable](live.py) accepts integer prefix and earlier paragraph
lists without End and the selected training width and answer. It needs no corpus
lookup. `whole=True` takes the corresponding whole ballot.

```python
from ai.training.prose.history.live import complete

answer = complete([1, 2], [[4, 1, 2, 5]], 1, [3, 0])
assert answer.reply == (5, 0, 0, 0, 0, 0)
assert (answer.paragraph, answer.position) == (0, 2)
```

[extras.live](extras.py) takes the same two lists followed by the One column
training origin, all compact One witnesses, training text and the shared
alphabetic and cumulative count arrays, in that order. Pass no witnesses unless
the width reaches three and the count is from two through 256. The result maps
the changed names in `LABELS` to padded answers, always relative to One column.
`extras.elected` uses the same arguments and returns the `J-elected` answer or
an empty tuple indicating no change to `J-full`.

For a recorded run use the zero-based request number and
[the attributed trace](trace.py). The example ledgers use effect zero for a lost
six, one for a gained six present in at least one source, and two for a gained
six absent from all three. Use `--method T-E`, `--method E-T` or
`--method E-slot` at a corresponding recorded request. The trace opens source
titles and revisions only for credit after scoring.

```sh
python3 -m ai.training.prose.history.trace dev 100
python3 -m ai.training.prose.history.trace dev 30887 --method J-rest
python3 -m ai.training.prose.history.trace dev 96896 --method J-rest
python3 -m ai.training.prose.history.trace dev 433063 --method E-rare
python3 -m ai.training.prose.history.trace dev 1390975 --method J-elected
python3 -m ai.training.prose.history.trace dev 12072298 --method J-elected
python3 -m ai.training.prose.history.trace dev 472103 --method E-clue
python3 -m ai.training.prose.history.trace dev 531341 --method E-clue
```

## How two routes can agree

This is an invented [test case](test_history.py), separate from the English
measurements. Suppose the training row is “raised the red flag over the gate”
and the earlier article row is “raised the blue flag over the tower”. The
visible opening ends at “raised”.

| Source        | +1  | +2   | +3   | +4   | +5  | +6    |
| ------------- | --- | ---- | ---- | ---- | --- | ----- |
| Training      | the | red  | flag | over | the | gate  |
| Article       | the | blue | flag | over | the | tower |
| T then E      | the | red  | flag | over | the | tower |
| E then T      | the | blue | flag | over | the | gate  |
| E replacement | the | blue | flag | over | the | gate  |

Both changes of origin keep five positions. In either direction the new origin
is “flag over the” with width three. Agreement on the entire retained opening
would preclude this change of origin. Meanwhile the replacement matches “raised
the” on the left and “flag over the” on the proposed right. It changes red to
blue. The last two rows give a new six, but both depend on **one occurrence** of
blue. A second way of arriving at an answer can reuse the same evidence.

In `revisit`, `opposite.E` compares the two changes of origin wherever both are
active. In `slots`, `E.check.use` accepts an E replacement only when an active
change of origin also constructs the identical reply. `opportunity` requires a
replacement and at least one active change of origin. `agreed` and `rejected`
divide those opportunities, while `same` and `different` divide agreements by
the position of the article Mass used for the replacement. P and J have the
corresponding comparisons.
