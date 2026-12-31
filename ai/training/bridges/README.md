# Does recognizing a related word tell us where that word can go?

Take these four questions, all in the English training text.

| Same opening | Variable position | Mark | Tatoeba contributor                                        |
| ------------ | ----------------- | ---- | ---------------------------------------------------------- |
| Is he still  | angry             | ?    | [CK](https://tatoeba.org/en/sentences/show/2763579)        |
| Is he still  | ill               | ?    | [sundown](https://tatoeba.org/en/sentences/show/12417110)  |
| Is he still  | mad               | ?    | [Hybrid](https://tatoeba.org/en/sentences/show/2570897)    |
| Is he still  | sick              | ?    | [shekitten](https://tatoeba.org/en/sentences/show/8714845) |

They agree on every position but one. All four words have the same observed
Mobility **here**. Split them into pairs. Which pairing gives the closest
Meanings? Does that help predict where each word will occur somewhere else?

Look through other utterances, this time for positions with only two observed
occupants. From their shared uses we get `angry` with `mad`, `ill` with `sick`.
Independent readers agreed on these two exchanges and rejected the four
alternatives in this use. Now try finishing `mad` by looking at words that
follow `angry` in books. The first guess, `flush`, turned up after `mad` in just
**one** later book, in “the mad flush of war”. The fourth, `light`, appeared in
eleven, including “the mad light in his eye”.

Across 410 selected groups of four words the learned pairing gave strong
evidence for a new position **relative to swapping the partners**. Simpler
positional comparisons recovered most of the gain. The interesting contribution
from judging Meaning separately was to tell us **which transfers were worth
trying when we wanted to preserve the assertion**.

- [Read a complete transfer from allow to permit](meaning.md)
- [See how frequency, reuse and the number of guesses affect the result](checks/README.md)
- [Inspect the original design](plan.md)

## How we tested both directions

[Similarity from Symbols](../../symbols.md) proposes discovering Mobility by
alignment, using it to learn Meaning, then changing the origin to a similar
Meaning to learn more Mobility. We treat the first pairing as a hypothesis. It
cannot be both the prediction and the standard for judging whether the words
mean the same thing. So we separated four sources of evidence.

| Source | Information available                                                 | Purpose                                                   |
| ------ | --------------------------------------------------------------------- | --------------------------------------------------------- |
| A      | 1,635,630 short English utterances in [Tatoeba](../corpus/tatoeba.md) | Find pairs from the text alone                            |
| B      | First 1,218 PG-19 training books, 100,039,482 tokens                  | Offer positions to transfer                               |
| C      | Remaining 27,382 training books, 2,279,540,850 tokens                 | Confirm or fail to confirm new positions                  |
| D      | Independent readers and links in other Tatoeba components             | Test the proposed Meaning and try supplying it separately |

A and B are the only text used in generation. The Tatoeba split keeps linked
components together. Link labels play no part in discovery. We held out C from
this study until the [rules](plan.md) and [prediction digests](before.sha256)
were recorded in commit `9d70672`. Other studies in this repository have used
the full collection. These book sets follow the prepared order, which carries no
claim about publication dates. Tatoeba examples are credited above and in the
linked reports, tokenized for comparison under
[CC BY 2.0 FR](https://creativecommons.org/licenses/by/2.0/fr/).

### Make the comparison difficult

One frame is an entire utterance with one position left open, keeping
punctuation, Start and End. Fold case. Keep letter-initial occupants with at
least three other letter-initial tokens in the utterance. A repeated occupant in
the same frame counts once. There were 365,909 frames with multiple occupants.
Keep 4–12 alternatives for the first comparison. Form sets of four English
spellings, requiring minimum occurrence counts in A and B and screening out
short, nonalphabetic and normally capitalized words as in the [plan](plan.md).

For each pair count only **other** frames with those two occupants and no
others. Out of $a$ and $b$ total appearances of the two words and $c$ shared
two-occupant frames, use $c/(a+b-c)$. We call this **Narrow**. Each way of
pairing the four words gets the smaller of its two shares. Prefer the highest of
those three scores.

Of 475,958 possible sets, 101,835 gave a unique decision. Take the strongest
decisions first, omitting every word we have already used. This gave 410 groups
and 1,640 distinct words. Selection favors this particular rule. Taking sets in
digest order before checking evidence gave 857 groups of which just 65 had a
unique pairing. We report both panels. They can share words and examples.

### Give each word the same offers under all three assignments

For each word $y$ in turn take up to five words $z$ immediately after it in B.
Each must be alphabetic, outside the group, observed in at least two books and
**absent** in that position with each of the other three words. Neither $y$ nor
any of the other three may already have that follower in A. Prefer more distinct
books and break ties by earlier occurrence. Keep the same proposals under every
assignment. There are three possible partners $x$ for $y$. Does $z$ ever turn up
immediately after $x$ in C?

Count a success if there are at least two books with that adjacency. Check the
same question separately for preceding words. This is a prediction of a new
observed position, without a specific unfinished sentence in C. No evidence in C
leaves the possibility unresolved. This gives an empirical count, with no
guarantee of grammatical or logical acceptability.

### Outcomes

| Which pairing?                             | Following /6,801 | Preceding /7,001 |
| ------------------------------------------ | ---------------: | ---------------: |
| Narrow                                     |            3,173 |            3,311 |
| Other two pairings, mean                   |            2,124 |          2,242.5 |
| All three pairings, mean                   |         2,473.67 |         2,598.67 |
| Raw count of two-occupant frames           |          3,179.5 |            3,315 |
| Shared letters in order                    |          2,650.5 |         2,796.17 |
| Similar word count in A                    |            2,906 |            2,954 |
| Similar word count in B                    |          2,926.5 |          2,979.5 |
| Shared signed neighbors in A               |            3,108 |            3,190 |
| Shared signed neighbors in B               |            3,092 |            3,231 |
| Neighbors in B with one side reflected     |            2,427 |            2,542 |
| Positions two or three places away in B    |         2,624.33 |         2,784.67 |
| Judged closeness in the original utterance |         2,730.83 |         2,876.83 |

Each rule gives the entire group a pairing by the same weaker-member test. Tie
scores above share credit. The [plan](plan.md) specifies the counts. A separate
comparison of one recipient at a time is in the [Meaning report](meaning.md).
Decimal scores have been rounded.

- **On the main comparison**, 1,500 of 1,640 words provided a follower. Across
  the 410 sets, Narrow beat the mean of its two alternatives 293 times, tied 25
  and lost 92. Counting just the first offer from each donor gave 721 hits
  against 492. Counting even single-book confirmation on all offers gave 3,907
  against 2,946.
- **Position and spelling.** Of 245 groups with more distinct spellings, Narrow
  got 1,847 of 4,102 placements against 1,262. The [screen](propose.py) excludes
  sharing a three-letter beginning or ending, one spelling embedded in the
  other, or matching all but one letter in order in the longer spelling. This
  last check can also exclude a moved letter. On 5,189 offers with both
  orientations new for every recipient, looking for the predicted sign gave
  2,194 versus 785 with the sign reversed.
- **Other uses.** On the 65 decidable groups chosen without a preference for
  Narrow, it got **460 of 1,108** followers against 405.5 for swapping. Signed
  neighbors from B got 463. Preceding words gave 487 of 1,129 versus 421 and 498
  respectively. There was no unique decision on the other 792 groups.
- **Exposure.** The number of offers is fixed per donor. Each recipient's
  opportunities can still vary. Requiring the same quota for all four in each
  group gives 2,020 of 4,224 against 1,404. Abandon the one-to-one pairing and
  give each donor the most frequent possible recipient in B. That gets **3,520
  of 6,801** on the main panel. On the 494 offers with closely matched recipient
  frequencies, that shortcut gets 196 against 246 for Narrow and 164 for swapped
  pairs.
- **Repeats.** Requiring different passages as well as different books for
  confirmation gave 3,138 versus 2,095. The
  [additional checks](checks/README.md) explain exactly which repetitions that
  excludes.

The word counts, exact two-occupant frames and signed columns are all
observations of the kind in the paper. Thresholds, the selection of words and
books, the weaker-member rule, ratios and transfer procedure are experimental
choices. A directly useful positional alignment need not amount to discovering
the concept in the new passage.

## Reproduce

[Prepare Tatoeba and PG-19](../corpus/README.md) first. The two PG-19 indices
include a 100-million-token checkpoint for the vocabulary screen and the full
corpus. B also includes the rest of the book at that checkpoint. Skip any index
already prepared. The training commands run from the repository root.

```sh
python3 -m ai.training.utterances.observe --build
python3 -m ai.training.completion.build_large pg19 --millions 100
python3 -m ai.training.completion.build_large pg19
python3 -m ai.training.bridges.frames --build
python3 -m ai.training.bridges.sets --build
python3 -m ai.training.bridges.tables
python3 -m ai.training.bridges.propose
python3 -m ai.training.bridges.probe
sha256sum -c ai/training/bridges/before.sha256
python3 -m ai.training.bridges.probe --confirm
python3 -m ai.training.bridges.compare
python3 -m ai.training.bridges.checks.controls
python3 -m ai.training.bridges.independent
python3 -m ai.training.bridges.meaning
python3 -m ai.training.bridges.skeptical
python3 -m ai.training.bridges.choices
python3 -m ai.training.bridges.trace --group 84
python3 -m ai.training.bridges.trace jumped
python3 -m unittest ai.training.bridges.test_bridges ai.training.bridges.checks.test_controls
```

The C++ counters use the same native four-byte integers as the position indices.
The binary digests here are little-endian. The first probe independently checks
the absence of every transferred adjacency in A and B and the counts of the
originals. The confirmation pass reads just C.
[The fixed reader decisions](meaning.md) use identifiers derived from the actual
text and are checked before scoring. No external service or reader is needed to
replay them.
