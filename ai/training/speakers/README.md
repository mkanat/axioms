# What does speaker order tell us about the next word?

Start a turn with **“I thank”**. Choosing the most frequent next Mass at each
step produced “the hon. gentleman for his”. When should we expect “my hon.
friend” instead, even if the two speakers have never followed one another in
training?

[Align the two people with a third person](address.md) using positions where
`my` and `the` occur in earlier turns. On 3,954 turns with a previously unseen
pair of speakers and one of 25 selected openings, next-word accuracy rose from
**61.28% to 74.36%**. Applying the same rule
[a second time](address.md#one-complete-inference) raised it to **77.29%**.
These choices concern forms of address. The record gives the order of the
speakers. Whom they meant to address remains uncertain.

What if we let the opening be **anything**? After five visible positions, adding
the speaker pattern raised accuracy from 36.13% to 36.93%. After twelve,
accuracy fell from 20.01% to 19.86%. The studies use different evidence. The
first asks which other speakers two people have in common. The second, below,
uses the pattern of repeated speakers over five consecutive turns.

We applied [Similarity from Symbols](../../symbols.md) at two scales. The Masses
of one row are speaker identifiers in a debate. Another row contains the Masses
of a turn, including punctuation. Aligning the first kind of row can reveal a
possible function of the second. That suggests a test of Meaning. Can the same
person shift between asking and replying, and can their apparent function help
us write the next part of a turn?

The paper supplies the ideas of signed positions, changing origins and reusing
Mobility to form new alignments. We chose the units, how much evidence to
require and how to use the counts when more than one Mass fits. The writers use
only the positions, identities and words in the record. No dictionary, party
memberships, role annotations or reader judgments supply answers.

## Which positions repeat?

We used [ParlaMint-GB](../corpus/speech/README.md). The 2015–20 training record
contains 536,113 turns and 108,720,991 token positions. Most tests need only
openings, speaker order and the final Mass of a turn. The
[interior comparison](move.py) also searches whole held turns. We used 2021 for
development and January through 21 July 2022 for testing. The [plan](plan.md)
fixes the comparisons and reader instructions.

Put the current speaker at zero and count how often the same Mass appears at
successive offsets. Start over at every section, intervening editorial note or
missing identity. In training the rates for −1 through −6 were 0.8%, 44.5%,
3.4%, 35.7%, 4.5% and 31.8%. The two most common alignments of five consecutive
turns accounted for 246,896 of 412,305 training windows.

| Observed position | −4 | −3 | −2 | −1 | Now | Training turns | Test turns | Test turns ending in `?` |
| ----------------- | -- | -- | -- | -- | --- | -------------: | ---------: | -----------------------: |
| Returning         | A  | B  | A  | C  | A   |        124,517 |     13,021 |              133 (1.02%) |
| Entering          | A  | B  | C  | B  | D   |        122,379 |     13,182 |           8,556 (64.91%) |

Different letters mean different people within that row. The first speaker
returns twice in `ABACA`. In `ABCBD` the preceding speaker has just returned and
the current one is new to the five. We know who has taken the floor. We have no
words from this turn yet and no later turns.

### Can a single person have both functions?

Yes. In one debate on 1 February 2022, the same person first said “My hon.
Friend is absolutely correct…” and later asked “Can he tell me more…”. These are
Commons turns `u199` and `u236` that day. The reply came in the returning
position and the request came in the entering position. Both masked readings
independently identified the reply and the request.

To check how common the difference is, match the two positions within groups.
Give every group containing both positions equal weight and count `?` one place
before End.

| What stays the same                                   | Groups | Returning | Entering |
| ----------------------------------------------------- | -----: | --------: | -------: |
| Speaker                                               |    416 |     2.55% |   53.23% |
| Speaker and month                                     |    645 |     3.30% |   45.55% |
| Speaker and debate heading                            |    472 |     3.67% |   25.04% |
| Debate section                                        |  1,441 |     0.97% |   62.60% |
| Chamber and first five Masses, with at least one more |    443 |     1.79% |   60.46% |

Some headings cover many topics. The corpus labels 48 returning and 387 entering
turns as chair contributions. Excluding those after prediction leaves 1.00% and
66.82% ending in `?`.

There is a confound. Counting earlier appearances of the current speaker
separates the two main patterns perfectly. Compare `ABACD` with `ABCBD`. Both
introduce D after four turns with the same counts of identities. In 627 shared
speakers the rates were 33.36% and 58.89%, but in 789 shared debates the gap
narrowed to 46.89% and 50.40%. The comparison with `ABCAD`, where the
immediately preceding speaker also has one earlier turn, reversed within shared
debates, 61.47% against 58.69%. The contrast is much weaker once we control how
often each person spoke.

### Read the turn without the question marks

We chose 96 people with both alignments by hash and took their nearest pair in
time. For 79 the two turns came on the same day. Independent agents received
shuffled extracts with question marks masked, no speaker labels or surrounding
turns, and never both versions of one case in a packet. Two passes agreed on 188
of 192 judgments. They use the same underlying model and are a check on one
reading of the text.

| Function                      | Returning, pass 1 / 2 | Entering, pass 1 / 2 |
| ----------------------------- | --------------------: | -------------------: |
| Responds to a point           |               68 / 67 |              26 / 27 |
| Asks for something            |                 6 / 7 |              45 / 45 |
| Manages proceedings           |                 3 / 3 |                7 / 7 |
| Makes a statement or argument |               18 / 18 |              18 / 17 |
| Unclear                       |                 1 / 1 |                0 / 0 |

In 30 pairs on the first pass and 29 on the second, a person responded in the
returning position and asked in the entering position. Neither pass found the
reverse combination. Taken together, the final marks and the readings support a
change in what the speaker is **doing in that turn**. They give no evidence of a
change of office.

## Write from any opening in either position

Hold Start fixed. Align the visible end of the opening with the longest matching
Collection up to six positions wide supported by eight other speakers. If
necessary use the Start position alone. Take the most frequent occupant of the
next column. Either pool the two patterns or restrict the column to the matching
pattern when each side has at least four other speakers. Omit the current
speaker's own training turns from these counts. Advance from the word just
written, align again, and continue for up to six positions.

For example, these are the program's six positions after “I very much”,
including the punctuation after `hon`.

| Evidence  | Generated fragment                     |
| --------- | -------------------------------------- |
| Pooled    | welcome the statement , the secretary  |
| Returning | agree with my hon . friend             |
| Entering  | welcome the statement , the chancellor |

The writing rows come from 2018–20. We score every sufficiently long test turn
in the two patterns. End is a possible next Mass. The comparison of six
positions requires at least six actual Masses remaining. There are no candidate
lists.

| Visible positions |  Turns | Next, pooled | Next, matching | Next, opposite | Six exact, pooled → matching | Eligible for six |
| ----------------: | -----: | -----------: | -------------: | -------------: | ---------------------------: | ---------------: |
|                 3 | 26,057 |       10,394 |         10,475 |          8,927 |                    337 → 406 |           25,536 |
|                 5 | 25,962 |        9,380 |          9,588 |          8,328 |                    114 → 157 |           25,336 |
|                12 | 25,248 |        5,053 |          5,014 |          4,601 |                      22 → 14 |           24,822 |
|                24 | 24,393 |        4,296 |          4,203 |          3,950 |                       11 → 6 |           23,912 |

At five positions, matching fixed 587 misses and lost 379 hits. The change of
0.80 percentage points had delete-one-group standard errors of 0.13 by speaker
and 0.12 by debate. Using a person's own earlier choice when present gave 9,146
hits. Using all six training years gave 9,814 pooled and 9,978 matching. The
main gain disappeared on the 8,940 openings whose first five Masses had never
started any training turn, 1,524 pooled against 1,513 matching.

The five-position test is also sensitive to speaker counts. If we replace
`ABACA` by `ABACD`, keeping `ABCBD` on the other side, both current speakers are
new to the interval. Separating those positions gave 5,380 hits against 5,399
pooled in 15,238 turns. The original gain cannot be attributed to order alone.

### Do the same Collections move?

Find the three most useful exact openings at each of widths three and five whose
different preferred followers persisted in both training periods. Their
selection uses all training speakers. Forecast counts exclude the speaker being
tested.

| Opening               | Returning  | Entering  |
| --------------------- | ---------- | --------- |
| I very much           | agree      | welcome   |
| I thank the           | hon        | minister  |
| I welcome the         | hon        | secretary |
| My hon. Friend is     | absolutely | making    |
| The hon. Gentleman is | right      | making    |
| The hon. Lady is      | right      | making    |

At Start the two alignments raised exact hits from 681 to 836 of 1,822. Move the
origin inside a held turn and keep the same predictions learned at Start. Hits
rose from 184 to 228 of 1,035. This counts the first interior occurrence per
turn per Collection. A single turn can supply more than one observation. Most of
that gain came from “I thank the”, 47 to 83 of 247. For “I very much” hits fell
from 38 to 37 of 133. [All six movements](results/test.move.txt)

### Can words tell us the position, then help us write?

Hide the speaker pattern. For each of the first six Masses ask which pattern put
that Mass at that position more often relative to its own number of training
rows. Use 2015–17 alone. Require 20 examples across the two patterns for the
word there, one vote per position and no decision on ties. The speaker ID still
lets us exclude the current speaker's contributions.

Of 25,750 turns with another Mass remaining, 17,499 decisions were right and
2,751 abstained. That is 76.09% correct when decided. Reversing the six visible
positions gave 14,553 right and 3,530 abstentions. On six-Mass openings absent
from the earlier two-pattern evidence, 9,125 of 14,302 were right counting
abstentions as misses.

The choices also separated turns in other positions. Consider `ABABA`, where
both speakers recur. Exclude visible question marks. A final `?` appeared in 54
of 708 turns assigned to returning and 49 of 226 assigned to entering. We have
no independent labels of what the speakers were doing on these turns.

Passing this estimate back to the writer reduced accuracy. At twelve visible
positions the opening and the final Collection are disjoint. Pooled writing had
5,053 hits. Matching on the guessed pattern gave 4,954. Using the six early
origins directly gave 5,002. Requiring the preferences to repeat across two
writing periods brought the guessed result to 5,063. On the interior Collections
with six earlier Masses available, it was 149 pooled, 155 with the known pattern
and 136 with the guess, out of 774.

### Do the continuations read naturally?

The [masked comparison](results/test.readings.txt) used 48 distinct prompts per
cut where the methods wrote different continuations. Two sets of fresh agent
readers judged whether syntax and local sense fit. They saw each alternative
separately. We counted cases where **both** accepted it, leaving uncertain
judgments in the denominator.

| Positions visible | Pooled | Matching | Authentic |
| ----------------: | -----: | -------: | --------: |
|                 5 |     24 |       20 |        48 |
|                12 |     14 |       10 |        47 |

After “does the reduction in passengers”, for example, the pooled writer offered
`the hon . gentleman , but` and the other offered
`the minister for his response ,`. Both readings rejected both continuations.
Even an ordinary form of address can be wrong for what the sentence is about.
The small comparison covers disagreements only. It gives no evidence of a
general fluency gain.

[Development counts](results/dev.turns.txt) and
[test counts](results/test.turns.txt) include alternate orders, stability,
chamber, opening, speaker and debate checks. At the two early cuts the inferred
columns repeat pooled writing because the two disjoint sets of visible words are
unavailable.

## Reproduce

From the repository root, use Python 3.12 or later and the
[English parliamentary turns](../corpus/speech/README.md). The programs read the
prepared text and metadata directly. The separate position index is optional.

```sh
python3 -m unittest ai.training.speakers.test_pairs ai.training.speakers.test_speakers
python3 -m ai.training.corpus.speech.prepare
python3 -m ai.training.speakers.run --prompt 'I very much'
sha256sum -c ai/training/speakers/frozen.sha256
mkdir -p tmp/symbols/speakers
for part in dev test
do
    for entry in run move address
    do
        python3 -m ai.training.speakers.$entry --part "$part" > "tmp/symbols/speakers/$part.$entry.txt"
    done
    diff -u "ai/training/speakers/results/$part.turns.txt" "tmp/symbols/speakers/$part.run.txt"
    diff -u "ai/training/speakers/results/$part.move.txt" "tmp/symbols/speakers/$part.move.txt"
    diff -u "ai/training/speakers/results/$part.address.txt" "tmp/symbols/speakers/$part.address.txt"
done
python3 -m ai.training.speakers.read verify --part test
```

The experiment summaries were identical on Python 3.12.13 and 3.14.11. The
[plan](plan.md) and programs were fixed after 2021 development. The
[manifest](frozen.sha256) also covers development summaries. These local
checksums record the files used. They do not independently establish timing.
Full forecasts stay in ignored `tmp/symbols/speakers/`. Their digests appear in
the results. The [reading program](read.py) verifies every packet against
[the original labels](readings.tsv) and recomputes scores. A fresh reading may
differ. The [assignment and scoring instructions](plan.md#masked-reading)
describe both tasks.

Contains Parliamentary information licensed under the
[Open Parliament Licence v3.0](https://www.parliament.uk/site-information/copyright-parliament/open-parliament-licence/).
The UK component of
[ParlaMint 5.0](https://www.clarin.si/repository/xmlui/handle/11356/2004) by
Tomaž Erjavec et al. is available under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We tokenized the
text, folded case, replaced speaker identifiers with stable codes and masked
extracts for the readings. Generated continuations are experimental proposals.
