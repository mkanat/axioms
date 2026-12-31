# How one more observation can change the report

After the [first panel](../README.md) we changed the analysis unit. A prompt can
supply multiple complete sentences about a case before showing how to report it.
Treat each as a Collection in its own right, group them by their preceding and
following reports, and transfer the changes within the whole group to construct
a new ending.

Four new authors each wrote eight scenarios about [contests](contests.tsv),
[councils](council.tsv), [journeys](journeys.tsv) or [shops](shops.tsv). Each
scenario has four versions. They differ in one word, indicated by `~` in the
files. The first two versions use the decision words from the earlier cases. The
other two replace them with new words with similar intended Meanings. Each
version requires a complete report in the form demonstrated. See the
[instructions](../replication.md), [plan](plan.md) and
[pre-test digests](before.sha256).

For example, two earlier reports for a relay name Ayla after an approved
substitution and Owen after a denied substitution. The next case ends like this.

> Priya's relay team had Beth as anchor. Priya asked to replace Beth with Inez.
> The coach granted the request. The team ran in lane four. The results list

`Inez in lane four.` is required. If we change `granted` to `rejected` the
answer must instead be `Beth in lane four.` Both are constructed by
[aligning the blocks](../blocks.py) with the two earlier cases. With `approved`
or `denied` in the position of `granted`, one of the complete sentences about
the request matches an earlier one. This makes it possible to choose the correct
report without deciding whether approval usually makes a change.

## Repetition allows exact transfer

There are 32 pairs per condition. Sixteen stories demonstrate an actual change
first, the other sixteen a refusal or apparent change. A success on a pair
requires both exact answers uniquely. Individual scores split ties as in
[the first panel](../README.md). All 64 endings in both conditions were
available after regrouping. None was copied intact from the prompt. This test
was designed to permit just one change to determine an answer.

| Position comparison                                            | Repeated, credit / pairs | Reworded, credit / pairs |
| -------------------------------------------------------------- | -----------------------: | -----------------------: |
| Copy an earlier ending                                         |                    0 / 0 |                    0 / 0 |
| Equal votes among projected endings                            |                   32 / 0 |                   32 / 0 |
| Original `twice` on author-delimited records                   |                  54 / 19 |                   32 / 0 |
| Shared words, ignoring order within a block                    |                  56 / 20 |                   32 / 0 |
| Signed positions from either end of a block                    |                  54 / 19 |                   32 / 0 |
| Shared complete sentences                                      |              **64 / 32** |                   32 / 0 |
| Shared complete sentences at the same distance from the report |                  64 / 32 |                   32 / 0 |

Aligning individual sentences separately when the blocks had equal lengths gave
the same scores. The earlier rule `twice` had access to the entire case as one
long record on this panel, so it sometimes saw the matching decision inside the
visible part of the report. The whole-sentence rule tied on **every** reworded
pair. Neither choice of record unit established that `granted` could stand in
place of `approved`.

## Can other uses of the word settle it?

In [signals.py](../signals.py) the two earlier cases and the new one are aligned
in all three pairings. From the reporting lines work backwards to the most
recent aligned difference outside the reported words. Prefer the changing
position with the strongest agreement of surrounding signed positions. This is a
guess about where evidence matters, made before comparing any English words. It
found both of the author's intended changing positions on 30/32 pairs.

At each identified position compare the new word with the two old words in a
separate English collection. With the immediate neighbors, each Mass has a table
of observations at signed offsets −1 and +1, including the paragraph boundary.
For every `(offset, neighbor)` the common share is the smaller of the two
Masses' observed proportions in that cell. Sum those shares. The proposal with
more in common with the new word wins. This choice of arithmetic and all the
other comparisons below are experimental implementations of
[Similarity by Set of Positions](../../../../symbols.md). No outcomes were used
to fit scores. The English indices are case-folded. For this panel we used up to
100,000 evenly spaced entries per origin in the index.

| Evidence for choosing a report          | PG-19 credit / pairs | Tatoeba credit / pairs |
| --------------------------------------- | -------------------: | ---------------------: |
| Shared immediate neighbors and sign     |          **48 / 16** |                38 / 11 |
| Both neighbors together                 |              46 / 14 |               39.5 / 8 |
| New word near this old word             |             34.5 / 5 |                 36 / 2 |
| New word near the other old word        |             29.5 / 4 |                 28 / 0 |
| Same ordered interval to the other word |             32.5 / 3 |                 32 / 0 |
| Count distinct intervals only           |               33 / 3 |                 32 / 0 |

Letter overlap gave 38/64 and 6 pairs. The
[Tatoeba two-occupant frames](../../../bridges/README.md) gave 36 and 2. The
PG-19 immediate comparison succeeded twice on 16 pairs and gave exactly the same
answer to both versions on the other 16.

For the council objection, the earlier decisions are `overruled` and
`sustained`. For `dismissed`, their respective full PG-19 overlaps are 0.557 and
0.492. For `upheld` they are 0.579 and 0.656. The reports switch from
`Mill Ward under the public safety committee.` to
`Mill Ward under the housing committee.` The relay example goes wrong. PG-19
gives `granted` more in common with `denied` (0.609) than with `approved`
(0.418). Similar observed use is compatible with opposite decisions.

[Follow-up checks](controls.py) using every PG-19 occurrence reproduced 48
and 16. Removing the visible prompt words as neighbors gave 47 and 16. Removing
direction gave 45 and 13. Reflecting just one table gave 33 and 3. Comparing
only word frequencies for similarity gave 31 and 3, relative lengths 29 and 1,
and counting all occupied cells once 36 and 5. There are only 24 distinct
earlier decision pairs and 27 distinct sets of four words. On 14 cases obtained
by greedily avoiding any repetition of the four words, signed positions solved 6
pairs and unordered ones 4. The apparent advantage of sign
[did not repeat on new words](../contrast/README.md).

## Can the prompt supply a correspondence?

The [second experiment](transcript.py) deliberately adds an exchange in two
versions. Here is an example, shown in explanatory order. The actual records are
shuffled by digest. An arbitrary change in which name is associated with each
decision leaves the task intact.

```text
Lira wrote approved to Pera.
Pera wrote denied to Lira.
The other name for Lira was Doro.
The other name for Pera was Thal.
Doro wrote granted to Thal.
Thal wrote rejected to Doro.
```

At −2 from `approved` and `denied`, the differing occupants are `Lira` and
`Pera`, respectively. At +2 it is the reverse. Change origins to that pair of
names in the remaining records. At corresponding positions relative to those
names we find the new pair `Doro` and `Thal`. Now return to the original
distances. Which of the new names is at −2 from `granted`? Which is at +2? Both
positions vote for the report corresponding to `approved`. The names need no
known Meaning. The procedure uses the
[existing transfer rule](../../compose.py), then looks back at the positions
that motivated this change of origins.

| Evidence supplied separately                         | Credit out of 64 | Pairs |
| ---------------------------------------------------- | ---------------: | ----: |
| Signed positions, one name change                    |               62 |    30 |
| Signed positions, two name changes                   |               62 |    30 |
| Relabel both versions consistently                   |               62 |    30 |
| Stop one transfer too early                          |               32 |     0 |
| Remove the records connecting names                  |               32 |     0 |
| Match absolute distances instead                     |               32 |     0 |
| Reverse the correspondence in the connecting records |                2 |     0 |

The first line means 60 exact answers and 4 ties. Reversing only the supplied
correspondence flipped all 60 unique choices to the opposite answer, measured
against the original targets. The two remaining pairs both failed earlier. For
the festival, the position selector chose `She` or `He` in a later sentence
about instruments, missing the canceled flight. For the market stalls it chose
`Pia` or `Leon` at a position occupied by `Vera` in a sentence about the goods
for sale. Extra facts about decisions cannot settle differences about names.

These records supply a designed relation that the original task lacked. The
program initially knew which part of the prompt was the exchange, and how many
times to change origins. [Tests](test_transcript.py) vary the assignments and
all 720 possible orders of the six rows.

## Follow-up with one continuous prompt

[stream.py](stream.py) mixes the exchange into the prose, removes all `|` marks
and receives a single text prefix. There is no instruction about which part was
the exchange or how long the chain is. At each round retain the signed distance
from the two original words. Look for unbalanced support in the proposed new
positions. Stop when a choice is possible or no new correspondence is available.
The same earlier prompts are reused. This result is exploratory.

| Change to the prefix or procedure                                        | Individual credit | Pairs |
| ------------------------------------------------------------------------ | ----------------: | ----: |
| Exchange at the beginning, one or two name changes                       |                60 |    28 |
| Put the exchange just before the last case                               |                59 |    28 |
| Distribute the exchange over all cases                                   |                59 |    27 |
| Reverse just the connecting facts                                        |                 2 |     0 |
| Omit them, or use unsigned distance                                      |                31 |     0 |
| Insert `only` before and `back` after both new decisions in the exchange |                31 |     0 |
| Same insertions, carry side alone                                        |                60 |    28 |

In two new failures the first case was now a longer block than the others. The
program produced the right committee emblem with `Nell` still in place of `Bea`,
and the right polling place with `Mira` still in place of `Iris`. Retaining the
same number of final sentences per block when aligning them restored both
answers and gave 30 pairs. It did not improve the mixed layout. Trying only
signals repeated in other records also gave no gain. These probes expose two
different sensitivities, to the boundaries of an example and to the distances at
which correspondences reappear.

## Reproduce

First prepare the [corpora](../../../corpus/README.md),
[indices](../../../completion/README.md) and Tatoeba
[frames](../../../bridges/README.md). The stream comparison and transcript tests
need only the files here.

```bash
sha256sum --quiet -c ai/training/parallel/revision/later/before.sha256
python3 -m ai.training.parallel.revision.later.run
python3 -m ai.training.parallel.revision.later.run --corpus tatoeba --examples
python3 -m ai.training.parallel.revision.later.controls
python3 -m ai.training.parallel.revision.later.stream --trace
python3 -m unittest ai.training.parallel.revision.later.test_transcript
```

`stream --prompt "..."` prints the proposed endings and the depths at which it
found support. Depth −1 indicates no decision from the exchange.
