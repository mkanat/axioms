# Where do the extra recoveries come from?

In the [four-word test](README.md), the first change of origin improved
whole-ending recovery. Letting a newly changed word become the next origin
improved it a little further. We looked at **who supplied the words** after
seeing those results.

The first step still helped on the 61,910 prompts outside three particular owner
IDs. It gave 2,888 exact endings against 2,650 by copying. On those prompts the
recursive step changed another 102 endings. It gained and lost **no exact
matches**. All 14 gains and five losses elsewhere involved those same three
owners on **both** sides, the test utterance and the training row chosen to
complete it.

## Where the gains occurred

We chose CK, CF and CH by inspecting the gains. This is a retrospective
description. Tatoeba's owner field gives a credit. It cannot establish who
composed a sentence or who contributed the idea behind it. Other includes
missing owners.

| Test owner | Prompts | Copied | Forward | New forward endings | Changed again | Gained | Lost |
| ---------- | ------: | -----: | ------: | ------------------: | ------------: | -----: | ---: |
| CK         |  28,434 |  2,376 |   2,753 |                  61 |           129 |      5 |    3 |
| CF         |   1,397 |    284 |     429 |                  44 |            38 |      8 |    0 |
| CH         |   2,952 |    573 |     978 |                  51 |            10 |      1 |    2 |
| Other      |  61,910 |  2,650 |   2,888 |                  32 |           102 |      0 |    0 |

Copied and Forward count exact endings with punctuation. New counts the exact
forward answers whose **ending words alone** never occurred together, even as
part of a longer training row under the [normalization check](controls.md). The
last three columns compare moving the origin again with Forward. Only three of
those additional gains had new endings. All three were CF's. In each case the
later origin prevented a change that Forward would have made.

Of 82,513 prompts with a source, 20,975 had both sides credited to the three.
These supplied 897 of 1,228 gains over copying and 147 of 188 exact new endings.
On 32,639 with neither side credited to the three there were still 128 gains and
16 losses over copying, including 17 gains with new endings.

## Could one family of utterances explain several gains?

In this panel each opening and each test component appears at most once. The 14
recursive gains use 14 distinct training rows, training components, aligned
frames and output endings. One of their sources also supplied a loss. Among 188
new forward successes we found 183 training components and 182 distinct frames.

Distinct components can still share a construction. Align the selected training
row with the complete proposed utterance, keeping Start, End, punctuation and
all agreeing positions after folding case. Look at the remaining positions. Can
some **third** wording from a different component occupy them? Here is the whole
frame for the [drum example](indirect.md#when-the-new-origin-stops-a-change).

| Split | First position | Fixed              | Seventh position | Fixed | Contributor                                                 |
| ----- | -------------- | ------------------ | ---------------- | ----- | ----------------------------------------------------------- |
| Train | Tom            | gave a drum set to | his              | son . | [CK 6221808](https://tatoeba.org/en/sentences/show/6221808) |
| Train | He             | gave a drum set to | his              | son . | [CH 7387880](https://tatoeba.org/en/sentences/show/7387880) |
| Test  | Mary           | gave a drum set to | her              | son . | [CF 7379858](https://tatoeba.org/en/sentences/show/7379858) |
| Test  | She            | gave a drum set to | her              | son . | [CH 7387881](https://tatoeba.org/en/sentences/show/7387881) |

All four components are different. The writer started from the first row. The
true ending of the third row never occurred in training, even though the second
and fourth rows illustrate the same change of a later word. The
[age example](README.md) has only the chosen training row and its test
counterpart under this check.

We [checked every changed answer](concentration.py). For Forward, compare with
copying. For Recursive, compare with Forward. In each case form the frame by
comparing the proposed sentence **with the training source**. Require the third
wording to differ from both, outside the components of the source and the test
prompt. This check can see other test rows only after scoring.

| Rule and restriction       | Changed | Gained | Lost | Gains with new endings |
| -------------------------- | ------: | -----: | ---: | ---------------------: |
| Forward, all               |   8,187 |  1,228 |   63 |                    188 |
| Third wording in training  |   2,590 |    636 |   21 |                     46 |
| Third wording in any split |   2,977 |    773 |   28 |                     65 |
| Recursive, all             |     279 |     14 |    5 |                      3 |
| Third wording in training  |      60 |      4 |    0 |                      1 |
| Third wording in any split |      76 |      5 |    1 |                      1 |

For five of the 14 gains we found a further version somewhere in the splits.
This narrow definition can miss a family if even one further word or mark
changes. It also admits coincidences, especially in short utterances.

## Does the source help vote for its own revision?

Hold every source choice fixed. [Remove both directions](omit.py) of every
training vote touching that source's linked component. Recount the responses,
allowing a minority to become a majority when counterevidence disappears. Keep
the original sets of eligible training pairs, including the exclusion of
positions with more than eight occupants. With no votes removed this calculation
reproduced every original decision and both continuations on every covered
prompt. We used the component labels here to decide which votes to remove. The
original writer saw the English text alone.

Removing those votes changed 135 forward answers and 137 recursive answers. Each
gained 13 exact recoveries and lost two. The totals became 7,059 and 7,068 out
of 94,693. **The same 14 recursive gains and five losses remained.** This checks
the response to a source. Its selection still used all training rows.

## What if we remove all three owners from training?

We [rebuilt the alignments](owners.py) on the remaining 952,308 training rows,
9,053,232 tokens. Compare with three draws of exactly as many rows at each
length from all training owners. At each length we matched the number of
eligible forms for each terminal mark, grouping the remaining forms separately.
Within those groups take rows by the smallest digest of the sample name and
English ID, then restore original ID order. The three samples include 379,749,
379,765 and 379,726 rows credited to the three owners. Repeated forms still
count once for alignment, so numbers of distinct forms can differ slightly.

Keep the same 94,693 test prompts and count missing answers as failures.
Continue to check novelty against **all** the original training text.

| Training rows        | Source available | Copied | Forward | New forward endings | Recursive | Gained | Lost |
| -------------------- | ---------------: | -----: | ------: | ------------------: | --------: | -----: | ---: |
| Full                 |           82,513 |  5,883 |   7,048 |                 188 |     7,057 |     14 |    5 |
| Three owners removed |           79,322 |  3,282 |   3,536 |                  29 |     3,537 |      1 |    0 |
| Matched 0            |           78,958 |  4,396 |   5,288 |                 115 |     5,292 |      5 |    1 |
| Matched 1            |           79,016 |  4,384 |   5,289 |                 122 |     5,295 |      6 |    0 |
| Matched 2            |           78,975 |  4,376 |   5,312 |                 136 |     5,314 |      4 |    2 |

Removing the three still gave a source about as often. But that source was much
less useful on their own 32,783 prompts. Forward got **1,113** there against
3,123–3,188 in the matched draws. On the other 61,910 prompts the direction
reversed. Forward got **2,423** against 2,118–2,165. Copying alone also improved
on these other prompts, from 1,953–1,986 to 2,275. The exclusion keeps more
training material by other owners than any matched draw. These overlapping draws
check sensitivity to the sample.

Finally, change one source of information at a time. Use the full or reduced
observations to choose the earlier row, including the available vocabulary and
the counts supporting the change in the opening. Independently choose the
observations for how to change its ending. Copy an unmatched word unchanged.

| Rows for source choice | Rows for changing its ending |     Forward | New forward endings |   Recursive |
| ---------------------- | ---------------------------- | ----------: | ------------------: | ----------: |
| Full                   | Full                         |       7,048 |                 188 |       7,057 |
| Full                   | Three removed                |       6,510 |                 117 |       6,509 |
| Full                   | Matched samples              | 6,974–7,001 |             175–184 | 6,976–7,005 |
| Three removed          | Full                         |       3,626 |                  37 |       3,628 |
| Matched samples        | Full                         | 5,342–5,357 |             121–135 | 5,348–5,363 |
| Three removed          | Three removed                |       3,536 |                  29 |       3,537 |

Returning the full response table to the smaller pool of sources brought back 90
forward answers on balance. Returning the full source choice while retaining the
smaller response table brought back 2,974. That includes both availability and
ranking of the sources. Even after this second change only eight of the original
14 recursive successes remained exact. Forward already got all eight. Regularity
in which rows are available carries much of this result.

## Reproduce

First follow the [four-word study](README.md#reproduce-the-counts) through the
normalized training index and `test-4.tsv`. The following commands use the
original data in `tmp/symbols`. Pass `--reuse` to the `owners` command to repeat
just the evaluation once all four samples have been built.

```sh
python3 -m unittest ai.training.utterances.test_concentration
python3 -m ai.training.utterances.concentration --show 7736984 7379858
python3 -m ai.training.utterances.omit
python3 -m ai.training.utterances.owners excluded sample0 sample1 sample2
wc -w tmp/symbols/utterances/owners/*/train.txt
```

On Python 3.12 and 3.14 all 32 sampled text, index, pair and decision files
matched byte for byte. All summary counts agreed.

The examples are tokenized versions of the linked
[Tatoeba rows](../corpus/tatoeba.md) under
[CC BY 2.0 FR](https://creativecommons.org/licenses/by/2.0/fr/).
