# Should a writer realign on its own words?

Suppose the source contains two instances of `and`. The writer has just said
`and`. Does it continue from the source position it just used, or look again for
the best alignment with everything said so far?

**Keep the position in most cases.** Repeating the full alignment after every
token lost 25,898 exact six-position continuations on the held-out books.
Waiting for the end of the current Collection reduced the loss to 19,682. A much
narrower use of a new origin gained 585, about **0.020 percentage points** over
2,921,445 openings. This is an exploratory result about exact wording. It cannot
establish better preservation of Meaning.

## What changed

The [paper](../../../../symbols.md#3-changing-the-origin) describes changing
origins. Each writer here starts with a whole source row and the same opening in
a second rendering. They use
[the same training, alignment and vote](../procedure.md). Ordinary Strong
chooses a Collection, consumes the indicated source positions and continues. Its
own newly written words immediately count in the backward columns. **Starting
again** means realigning the whole enlarged opening with the complete source to
decide where to write next.

These comparisons have local names. Once here means realigning once. The main
experiment's lowercase `once` is a separate control.

| Strategy | When to realign                                                                                                                                                          |
| -------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Strong   | Only at the supplied opening                                                                                                                                             |
| Once     | After the first new position                                                                                                                                             |
| Each     | After every new position, even in the middle of a proposal                                                                                                               |
| Units    | After every completed proposal                                                                                                                                           |
| Back     | Consider realignment once, after the first new position. Accept it only if this completes the proposal and chooses an earlier source position than the one just reached. |
| Recover  | Consider realignment after each completed proposal, even a long one. Accept only moves to an earlier source position.                                                    |

Back and Recover came from the development observation that the sign of the move
mattered. The [plan](restart_plan.md) and [analysis checksums](restart.sha256)
record this after development and before evaluating these strategies on the
remaining books. The underlying test forecasts already existed. No writer
received a reference correction.

## A full comparison without supplying the missing words

The ledger has a request for every opening. Suppose a writer says `and`. If the
reference continues with a different word, the attempt has already missed exact
recovery. Count a miss. If it also says `and`, the stored request one position
later has exactly the text a fresh alignment would see. This works again after
any number of correct steps. It counts every eligible attempt, including every
first-word miss. It gives no information about subsequent writing after a miss.

To check that logic, [live.cpp](live.cpp) actually generates text, including
wrong continuations, without seeing the reference. Across the six strategies,
the [independent check](live.py) recovered all six-position hit and miss
indicators in **every** ASV-to-BSB case where those indicators differed,
including Start. That was 510 development and 1,063 held-out cases. A separate
systematic sample of 60 and 80 requests also agreed, including the checks
through End. We took row numbers divisible by 113, starting at zero, at Start
and cut six wherever the next six real positions existed. The groups may
overlap. See the [verification results](results/live.txt) and the
[all-row check after a miss](rolling.md).

## Held-out exact continuations

Count the next six real positions, including punctuation, at all nonempty
openings with that much text remaining. Across all 30 writing directions, the
denominator is **2,921,445**. Gains count openings missed by Strong where the
other method was exact. Losses count the reverse.

| Strategy |   Exact | Percent | Gains | Losses | Directions up / down | Books up / down |
| -------- | ------: | ------: | ----: | -----: | -------------------: | --------------: |
| Strong   | 373,453 | 12.7832 |       |        |                      |                 |
| Once     | 367,480 | 12.5787 | 1,276 |  7,249 |               0 / 30 |          0 / 17 |
| Each     | 347,555 | 11.8967 | 1,735 | 27,633 |               0 / 30 |          0 / 17 |
| Units    | 353,771 | 12.1095 | 1,620 | 21,302 |               0 / 30 |          0 / 17 |
| Back     | 374,038 | 12.8032 | 1,001 |    416 |               27 / 1 |          15 / 0 |
| Recover  | 373,595 | 12.7880 | 1,206 |  1,064 |              18 / 12 |          14 / 3 |

Compared directly with Units, Each gained 244 and lost 6,460. Finishing the
current Collection appears useful. The largest losses remained even when the
writer respected that boundary. A fresh alignment can land in an entirely
different clause.

| Held-out subset                               |     Cases | Strong exact | Back gains / losses | Recover gains / losses |
| --------------------------------------------- | --------: | -----------: | ------------------: | ---------------------: |
| Only six positions supplied                   |   129,905 |       15,817 |             55 / 16 |                60 / 49 |
| Clear of the study's text overlaps            | 2,219,215 |      252,507 |           631 / 230 |              736 / 533 |
| Clear, requires a new word                    | 1,669,425 |       70,293 |            141 / 80 |              177 / 308 |
| All openings, words-only repeat               | 2,395,910 |      327,351 |           678 / 319 |              779 / 947 |
| Clear, requires a new word, words-only repeat | 1,440,540 |       65,535 |            112 / 66 |              140 / 306 |

Clear applies the [study's screen](../plan.md) against all earlier editions. A
new word here is a lexical token in the reference six absent from both visible
texts. The words-only repeat removes punctuation before training too. There Back
improved 29 directions and hurt one. Repeated attempts to move back did worse
overall in this projection. These are small differences and the counts heavily
overlap. Even the three directions that failed to improve with Back in the main
comparison all share a target edition. ASV and WEB to BSB tied Strong, and YLT
to BSB lost 28 net.

The whole-utterance check requires six or more remaining positions and an exact
End. Given six positions, Strong completed 2,661 of 129,905 continuations, Each
2,467 and Units 2,484. Given an empty opening, Strong wrote 1,579 of 134,250
rows exactly, Each 1,379 and Units 1,419. From Start the first six alone were
exact 20,714, 17,340 and 18,668 times respectively.

## Does an earlier position just undo a bad initial match?

We [cross-tabulated](placement.py) the fixed results **after** seeing the test
comparison. Training is the main study's control that keeps both rounds of
inferred exchanges in the training rows while using only literal matches to
locate the supplied opening. It recovered 373,940 exact sixes, just 98 fewer
than Back. Yet Back gained 2,559 and lost 2,461 against this control. Of its
1,001 gains over Strong, only 154 were also exact under Training. The other 847
were missed by both uninterrupted writers.

In the [joint counts](results/placement.txt), each column represents three
exact-match indicators in order, Strong, Training and Back. For example, `001`
counts only Back correct, and `011` counts both Training and Back correct where
Strong missed. The script checks each direction against the original separate
results. This comparison describes overlap and supplies no way to tell which
answer will be correct for an unseen passage.

## What actually moved?

For this diagnosis only, keep openings where the first new token was correct. Of
1,848,368 such cases with a nonempty supplied opening, starting again changed
the next position 39,464 times, gaining 4,866 and losing 22,181 correct
positions including End. In 1,764,773 cases the new and old paths met at the
same completed boundary. The next decision, including its witness and counts,
and the subsequent output through five positions always agreed there.

There were 1,491,878 cases with five more **real** positions. Compare the new
source position with the next source cursor at a completed boundary, or with the
beginning of the interrupted Collection otherwise.

| Placement after one token                          |     Cases | Different next five | Gains | Losses |
| -------------------------------------------------- | --------: | ------------------: | ----: | -----: |
| Same completed boundary                            | 1,416,671 |                   0 |     0 |      0 |
| Completed, earlier source                          |    11,233 |              11,104 | 1,001 |    416 |
| Completed, later source                            |    18,985 |              18,935 |   113 |  3,699 |
| Completed, same source and different target cursor |         1 |                   0 |     0 |      0 |
| Inside, earlier source                             |     1,163 |               1,087 |    89 |     43 |
| Inside, later source                               |    12,076 |              11,677 |    71 |  3,090 |
| Inside, same source and different target cursor    |       323 |                  41 |     1 |      1 |
| Inside, same pair of origins                       |    31,426 |                  23 |     1 |      0 |

The last row allows a change because the newly supplied fragment can eliminate
competing proposals. The same position at a completed boundary supplies exactly
the original question.

## Three development cases

These examples were selected to show the mechanism. All three passed the overlap
screen. The source is ASV and the visible opening comes from BSB. The quoted
continuations below are outputs of the writing experiment. Source positions
start at zero.

- **Nehemiah 2:6, cut 22.** The opening ends `long will your journey take ,`. A
  learned semicolon-to-comma correspondence with 3,058 supporting training rows
  places the writer just before a late `and`. It writes `and i set him a time`.
  Realign after `and`, and a literal match moves the next source position from
  39 back to 24. The writer now gives the exact `when will you return ?`.
  Removing just that punctuation association from the initial opening alignment
  also restores the whole correct answer.
- **Joel 2:17, cut 44.** After `among the nations . why`, colon against period
  with 2,665 supporting rows helps place the source near
  `wherefore should they say`. Strong writes the correct
  `should they say among the peoples`. Realigning after `should` chooses an
  earlier literal occurrence and moves from 47 to 41. The next five become
  `rule over them . why`. Removing that punctuation association from the initial
  query also hurts, producing `over them . why should they`.
- **Ezra 7:22, cut 1.** Given only `up`, Strong completes the proposed `up to`
  opposite `unto` and correctly adds `a hundred talents of silver`. A new
  alignment after `to` finds that literal Mass further on in the source.
  Position 1 becomes 9, and the next five are `a hundred measures of wheat`.
  Back keeps the original continuation here.

The [anchor trace](results/anchors.tsv) gives the rightmost matches and the
query-only removals. The training divisions and all votes stay fixed. The
[other worked examples](examples.md) instead remove an association before
redividing the training passages.

## Try a continuation

After preparing the [paired input files](README.md), the independent writer
accepts the full source, a tab and an opening. Use folded case and separate
punctuation by spaces. An empty second field writes from Start. The command
prints six-position forecasts under all strategies. The optional `--whole` adds
two further columns for Each and Units writing through End or the length bound.

```sh
d=ai/training/editions/write/checks
x=tmp/symbols/editions/write/checks
mkdir -p "$x"
g++ -std=c++20 -O3 "$d/live.cpp" -o "$x/live"
printf '%s\t%s\n' \
  'now therefore , my sons , hearken unto me , and attend to the words of my mouth .' \
  'now , my sons , listen' | "$x/live" "$x/../asv-bsb/train" --whole
```

## Reproduction

After [making the ledgers](README.md), run from the repository root.

```sh
d=ai/training/editions/write/checks
x=tmp/symbols/editions/write/checks
sha256sum --check "$d/restart.sha256"
python3 -m ai.training.editions.write.checks.restart dev
python3 -m ai.training.editions.write.checks.restart test
python3 -m ai.training.editions.write.checks.restart test --words
python3 -m ai.training.editions.write.checks.placement
python3 -m ai.training.editions.write.checks.live
g++ -std=c++20 -O3 "$d/anchors.cpp" -o "$x/anchors"
python3 - <<'PY' | "$x/anchors" "$x/../asv-bsb/train"
from ai.training.editions.write.checks.audit import pairs
from ai.training.editions.write.checks.live import DETAILS
for i, (a, b) in enumerate(pairs("asv-bsb", "dev")):
    for row, q in DETAILS:
        if row == i:
            print(a, " ".join(b[:q]), sep="\t")
PY
```

In the [development](results/dev-restart.txt),
[held-out](results/test-restart.txt) and
[words-only](results/test-words-restart.txt) files, add rows of the same panel
over directions. The `book` rows give the same primary comparison grouped by
book. `normal` counts Strong hits. Gain and loss columns compare with Strong
except `split`, which compares Each with Units. A dash marks an unscored
comparison. `origin` starts a second table with the first-token condition above.
There `correct` is the number of original correct next positions and `correct5`
the original exact fives.
