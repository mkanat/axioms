# Does the continuation still fit the opening?

In a random sample of 256 pages, two masked readers accepted **105** of Prefer's
continuations as natural and locally plausible. They accepted 104 from Whole,
104 from Near and 244 by the original author. There was much more agreement that
the words fit together grammatically.

These are judgments of the
[writers that repeatedly use their own output](../README.md). Whole is the
literal suffix writer. Prefer sometimes moves the opening Collection X. Near
uses closer training intervals and allows a return of X. Each of these writers
adds up to six tokens per call.

## How the readers judged them

We chose pages by a [fixed procedure](plan.md) after seeing the longer writing
results. Each page supplied one opening. Each reader received that opening and
only one proposed continuation, with no source label, title, page ID or marks on
X. A reader never saw two alternatives for the same visible opening. An explicit
`<paragraph-end>` required a complete ending. A display limit could leave the
passage unfinished. Identical displays shared ratings.

We used 64 fresh AI reader sessions with no prior conversation history. Each
read 44 or 45 anonymous passages. Two sessions independently judged each of
1,428 distinct displays using the [earlier rubric](../../reading/fit.md). They
gave the same grade on 1,391. The readers share an underlying model. They can
recognize texts and share errors. This is a check on how the passages read,
without external fact checking or human judgments.

- **Fits** requires two A grades for natural and locally plausible writing.
- **Form** counts a display when both grades are A or M. M allows the
  construction but finds a contextual problem. Either reader grading B for a
  break in the writing or X for unusable input prevents both passes. No reader
  used X. An abstention counts as a miss without a reading.

## Broad sample, through End or 36 positions

These 256 pages came from 2,048 pages sampled without a condition on the writer,
actual ending or length. Short replies including immediate End count. The last
column restricts to the 82 openings where all four supplied at least twelve real
positions.

| Source | Fits / 256 | Form / 256 | Abstentions | Fits on longer replies / 82 |
| ------ | ---------: | ---------: | ----------: | --------------------------: |
| Whole  |        104 |        202 |           3 |                          23 |
| Prefer |        105 |        202 |           4 |                          24 |
| Near   |        104 |        199 |           4 |                          24 |
| Author |        244 |        245 |           0 |                          76 |

Whole and Prefer differed only ten times, with two gains and one loss for
Prefer. Near differed from Whole 43 times, with six gains and six losses. This
leaves little evidence for a broad change in local plausibility.

## Changed sample, first twelve positions

The other 256 pages came from a disjoint sample where Prefer invoked Move
initially. We drew from 726 openings where all three writers supplied twelve
real tokens and at least two of the three replies differed. The author could end
earlier. The last column keeps only the 235 cases where all four excerpts were
exactly twelve real tokens.

| Source | Fits / 256 | Form / 256 | Fits at equal length / 235 |
| ------ | ---------: | ---------: | -------------------------: |
| Whole  |         81 |        233 |                         74 |
| Prefer |         72 |        197 |                         67 |
| Near   |         98 |        223 |                         91 |
| Author |        252 |        252 |                        232 |

Against Whole, Near gained 45 passes and lost 28. Prefer gained 39 and lost 48.
For grammatical form alone Near gained 12 and lost 22, and Prefer gained 12 and
lost 48. Removing all pages seen by any one reader in turn left Near's advantage
in plausibility over Whole between 3.52 and 8.89 percentage points here,
compared with −0.84 to +0.84 points in the broad sample. These are sensitivity
checks on this selection.

Consider [Sulitjelma Chapel](https://en.wikipedia.org/?curid=35328058), where
the opening ends `it is located in the village`. Both Prefer and Near supply
`of sulitjelma . it is an`. Prefer then calls it an administrative division.
Near continues `annex chapel in the herøy parish`. Both readers of Prefer's
display gave M, and both readers of Near's gave A. The author wrote
`sulitjelma parish`. A successful local reading can still miss the specific
fact. This illustration uses case-folded text from the
[2023 English Wikipedia snapshot](../../../corpus/README.md), credited to
contributors at the linked page.

## What accounted for the difference?

An [additional check after scoring](check.txt) grouped the changed cases by
whether Near actually copied an opening position. A literal occurrence of the
same word can also arise without that operation.

| First marked transfer in Near | Openings | Whole fits | Prefer fits | Near fits |
| ----------------------------- | -------: | ---------: | ----------: | --------: |
| First call                    |      130 |         44 |          53 |        56 |
| Second call                   |        4 |          0 |           0 |         1 |
| Neither                       |      122 |         37 |          19 |        41 |

Of Near's 26 net gains over Prefer, 22 came where Near made no such transfer.
Conversely, 12 of its 17 net gains over Whole came where Near copied on the
first call. The observations differ between groups. This comparison cannot
isolate the effect of moving X. Requiring twelve real tokens and excluding every
case where a writer exactly matched the author left 229 openings. Readers
accepted 72, 64, 85 and 226 for Whole, Prefer, Near and author respectively.

## Check the assignments and counts

The [plan and code](before.sha256) were recorded before constructing the
[anonymous packets](issued.sha256). The [ledger](ratings.tsv) contains session,
local number, 24 hexadecimal digits of the display digest and grade. The
[full report](results.txt) includes all paired contrasts and reader omissions.
In the [later check](check.py), the last four columns count Near's gains and
losses against Whole and then against Prefer.

After [preparing the direct test outputs](../reproduce.md), run from the
repository root. This reconstructs every sheet and checks the existing ratings.
Repeating an actual reading would require new sessions and could give different
judgments.

```sh
set -e
d=ai/training/recurrence/reopen/reading
t=tmp/symbols/recurrence/reopen/reading
sha256sum -c "$d/before.sha256"
python3 -m unittest ai.training.recurrence.reopen.reading.test_packets
python3 -m ai.training.recurrence.reopen.reading.packets prepare
sha256sum -c "$d/issued.sha256"
python3 -m ai.training.recurrence.reopen.reading.score > "$t/results.txt"
python3 -m ai.training.recurrence.reopen.reading.check > "$t/check.txt"
cmp "$t/results.txt" "$d/results.txt"
cmp "$t/check.txt" "$d/check.txt"
sha256sum -c "$d/results.sha256"
```

During collection each reader returned a tab-separated local item number and
grade per line in its own `.votes` file. The `collect` mode checks the original
packets and produces the ledger once. No reader judgments enter training, voting
or generation.
