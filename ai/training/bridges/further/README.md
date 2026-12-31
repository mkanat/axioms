# Can the proposed partners teach us another set of partners?

Start with `feet` and `hands`. In short utterances these two words frequently
fill the same position. A second alignment gives `patience` and `temper`. Now
try a different collection of English. Look immediately to the **left** of each
of those four words in the first 1,218 books of PG-19.

| New word    | Original from the first group | Books | Original from the second group | Books |
| ----------- | ----------------------------- | ----: | ------------------------------ | ----: |
| tireless    | feet                          |     2 | patience                       |     3 |
| industrious | hands                         |     4 | temper                         |     2 |

Both alignments suggest the same new pair, `tireless` with `industrious`. We can
make a new prediction by using those words in turn as the origins. In the next
1,256 books two of them have **tireless brain**. None have **industrious
brain**. Will we ever see that? Yes, four of the remaining 26,126 books have it,
including “the industrious brain of Cassiodorus” in `pg18590`.

That is a selected success in the comparison allowing different numbers of
proposals. In the more stringent test, the four new words in this group
collectively get **zero** proposals. One of them, `cropped`, lacks a qualifying
follower. The two alignments also tell us that `cropped` and `filling` should
make a good pair. In one book someone has `filling eyes`. In another we find
“the art of filling teeth with gold”. The same Mass is doing very different
work.

**Most of the evidence from this second round was for Mobility.** Among 448 new
pairs, readers agreed that 138 would fit grammatically in each other's places,
against 93 on average if we exchanged the partners. They found close concepts in
only **three** of the 448, including `tireless` and `industrious`. A direct
comparison of signed neighbors also found all three.

## How the second round works

The [original study](../README.md) used alignment by Mass to propose a
Similarity of Meaning, then used it as a new origin for predicting a position.
[Similarity from Symbols](../../../symbols.md) suggests this might continue
recursively. Here the newly aligned positions suggest further pairings on a
**separate vocabulary**. We then use those pairs to predict still other
positions. No proposed position is written into an observation table.

| Evidence | Input                                                | Use                                                    |
| -------- | ---------------------------------------------------- | ------------------------------------------------------ |
| A        | 1,635,630 Tatoeba training utterances                | Learn initial pairings                                 |
| B        | First 1,218 PG-19 training books, 100,039,482 tokens | Infer further pairs                                    |
| D        | Next 1,256 books, 100,056,395 tokens                 | Supply new positions and separate passages for reading |
| E        | Remaining 26,126 books, 2,179,484,455 tokens         | Check the placements                                   |

D and E together formed C in the earlier experiment. The division follows the
[prepared book order](../../corpus/README.md), with no claim about dates. Our
[plan](plan.md) and [supply check](supply.md) specify the additional choices
beyond the paper. We saved [the groups](groups.sha256) before using D and
[the predictions](offers.sha256) before checking them in E. Earlier studies used
these same sources.

1. In A, 410 sets of four words each fit an utterance exactly. Elsewhere in A,
   count the utterances that admit only two distinct words in that position.
   Compare the count to their combined occurrences less their shared count.
   Prefer the pairing with the strongest weaker pair.
2. Take one sign per original group, either −1 or +1. Keep a new word in B if it
   occupied that position with **just one** group member in at least two books,
   and with none of the four in A. Keep alphabetic ASCII words with at least
   three letters and 20 occurrences in B, excluding all 1,640 original words.
   This gave 345,454 positions for 45,313 new words.
3. Find another original group, with its own choice of sign, which will align
   the **same four new words**, one per member of each group. Each original
   group gives a pairing of the new words. They can agree or disagree. Within
   each case all six possible exchanges have the same opportunity to align on
   both original groups if we ignore the identities of the partners.
4. Exclude a whole set if any two new words share a complete utterance frame in
   the [A inventory](../frames.py), or if they share any local `L _ R` in A or B
   with distinct endpoints and at most five observed occupants. Count
   punctuation too. The screen removes those two kinds of direct evidence.
   **Ordinary wide frames still connect 444 of the 448 selected pairs.** We
   compare those directly below.
5. Take one admissible set per assignment by digest, without considering whether
   the two original pairings agree. Keep disjoint new words within each panel,
   again in digest order. The same original group can contribute to several
   alignments.

There were 1,806 possible correspondences before the direct evidence screen. Of
the 1,652 remaining, the original groups agreed on 551, almost exactly one
third. Requiring agreement is selective. The disjoint draw kept 224 of those 551
for our primary comparison.

## When a proposed pair becomes a new origin

Take each of the four new words as a donor. Offer up to five followers attested
with that donor in at least two D books and with none of the other three words
there. They must be alphabetic, outside both the original vocabulary of 1,640
words and the current group of four, and absent in that position with any of the
four in A and B. Prefer the most supporting books, then the earliest occurrence.
Each possible pairing gives the **same proposals** to different recipients.

For the primary comparison use the smallest donor quota in each group for all
four. This equalizes every recipient's opportunities. Of the 896 donors, 763
could offer at least one follower. Only 120 of 224 groups could make a complete
comparison. A success requires two E books with the new adjacency. Repeat
separately for preceding words. Independently, check the newly inferred pairs
for any direct shared narrow local frame in D. Split credit equally on ties.

| How are the new words assigned?              | Confirmed followers /1,156 | Predecessors /1,512 | Shared D frames, pairs /448 | Grammatical exchanges /448 | Close concepts /448 |
| -------------------------------------------- | -------------------------: | ------------------: | --------------------------: | -------------------------: | ------------------: |
| Both original groups agree                   |                        162 |                 211 |                          11 |                        138 |                   3 |
| Other two assignments, mean                  |                        127 |               170.5 |                           7 |                         93 |                   0 |
| All three, mean                              |                     138.67 |                 184 |                        8.33 |                        108 |                   1 |
| All original groups offering partial matches |                     135.33 |                 175 |                           8 |                      107.5 |                0.33 |
| Partial matches as a share                   |                      139.5 |                 188 |                          10 |                      106.5 |                   0 |
| Letters in order                             |                     153.83 |                 201 |                        8.17 |                      128.5 |                   2 |
| Similar counts in B                          |                        132 |                 182 |                          15 |                        114 |                   0 |
| Similar counts in D                          |                        140 |                 171 |                          14 |                     111.33 |                   0 |
| Shared signed neighbors in B                 |                        146 |                 218 |                          13 |                        142 |                   3 |
| Shared signed neighbors in D                 |                        147 |                 223 |                          12 |                     142.33 |                   2 |

The broader partial comparison counts, across **all** 410 groups, how many
original sets support an alignment of the two new words at different members
with the same sign. Divide by the number of original groups supporting either
word for the share. Requiring the members to be actual partners instead
reproduces the assignment in all 224 cases for either count. Counts and spelling
use the [same formulas](../propose.py) as in the original study. The comparisons
using D know the vocabulary and positions in this later block. They had no
access to E. For the grammatical judgments those comparisons can use the very
positions displayed.

- Of the 120 groups with offers, the proposed partners beat the average of the
  other two assignments on 50, tied on 27 and lost on 43. Looking at just the
  first offer gave 73 of 480 against 59.5. Counting even a single confirmation
  book on the full set gave 272 against 244.5.
- Keeping each donor's own quota gave 351 of 3,013 followers against 290.5.
  Pairing by similar counts in D reached 367. Counts can pick a frequent
  recipient for a frequent donor with more proposals.
- The [additional checks](checks.md) show considerable variation with word
  selection, available text and choice of control. On all 551 overlapping cases,
  proposed partners gave 417 of 3,028 followers against 376. Shared signed
  neighbors in B gave **438**.

### Did it depend on both alignments?

We also kept 301 disjoint sets among the 1,101 disagreements. Here we can
compare the two proposed pairings to the one rejected by both. A separate test
uses a single original group and one unchanged neighbor on the other side of
each new word in the same observed row. This produced 1,809 alignments, 427
admissible group and sign choices and 299 disjoint groups. These panels can
reuse words from one another.

| Test                           | Direction | Groups offering | Positions | Proposed | Remaining | B neighbors |
| ------------------------------ | --------- | --------------: | --------: | -------: | --------: | ----------: |
| Two groups agree               | following |       120 / 224 |     1,156 |      162 |       127 |         146 |
| Two groups disagree            | following |       162 / 301 |     1,720 |      200 |       180 |         228 |
| One group and a fixed neighbor | following |       132 / 299 |     1,240 |      159 |     153.5 |         163 |
| Two groups agree               | preceding |       136 / 224 |     1,512 |      211 |     170.5 |         218 |
| Two groups disagree            | preceding |       188 / 301 |     2,092 |      216 |       227 |         265 |
| One group and a fixed neighbor | preceding |       162 / 299 |     1,464 |      160 |     167.5 |         177 |

These make different selections. Agreement looks useful as a way to recognize a
promising alignment. It does not isolate a causal effect of adding one more
origin.

The [longer-row comparison](longer/README.md) keeps four more positions fixed
around two changing words. When we could instead keep both immediate neighbors
of the new word fixed, those direct matches supplied more confirmed placements.

The [comparison with several origins](joint/README.md) holds two specific
exchanges fixed and asks what a third can decide. It also
[tests actual continuations](joint/writing.md) up to five tokens long.

## Reading the proposed Meanings

Show one use in D of each word, keeping the eight original words and other three
new words out of the display. We found extracts for 894 distinct words in 564
books. Two fresh agent sessions read each pair of passages in opposite orders.
The 48 readers saw at most one comparison per group. None saw an assignment,
method or count. The [instructions](reading.md) distinguish the concepts of the
marked words from the grammaticality of exchanging those exact spellings.
Readers share a model family and may make correlated mistakes. No human
assessment was involved.

Of 1,344 possible pair comparisons, 1,338 had both uses available. Count the
other six as zero. Readers agreed on 1,336 concept grades and 1,289 grammar
grades. They put 1,334 pairs in the broad remainder category. In **no** case did
both judge the concepts substantially the same. The only three reaching the
broader standard of two close or identical judgments were `hardship` with
`troubles`, `tireless` with `industrious`, and `prevailing` with
`characteristic`. Even the first of these failed the grammar test. Changing
“Aury's troubles were” to “Aury's hardship were” makes the reason plain.

**An equal-quota example.** The initial utterances allow `school` and `work` in
one position, `everywhere` and `perfectly` in another. Both pairs are selected
even though the second has very different Meanings. B has `prevailing school`
and `characteristic work`, as well as `everywhere prevailing` and
`perfectly characteristic`. The induced pair `prevailing` and `characteristic`
scored close on the two later uses. From `prevailing notion` in five D books we
proposed `characteristic notion` and found it in four E books. The same transfer
from `prevailing creeds` in three D books yielded no `characteristic creeds` in
E. Another proposed pair, `spare` and `prevented`, failed both readers' concept
and grammar checks. Yet `spare lady` in two D books predicted `prevented lady`
in 13 E books. One book spoke of sparing Lady Helena, another of preventing Lady
Bab from doing something.

## Trace and reproduce

From the repository root run the [earlier preparation](../README.md#reproduce)
through the initial positions and proposals, then build the B-only index once.
The new files stay under `tmp/symbols/bridges/further/`. The scanners use a
C++20 compiler and the same local integer format as the position index. Allow
about 2 GiB of extra disk for this study. The scans and comparisons took several
minutes here.

```sh
python3 -m ai.training.bridges.prefix.index
python3 -m ai.training.bridges.further.discover --build
sha256sum -c ai/training/bridges/further/groups.sha256
python3 -m ai.training.bridges.further.prepare
python3 -m ai.training.bridges.further.forecast
sha256sum -c ai/training/bridges/further/offers.sha256
python3 -m ai.training.bridges.further.assess --prepare
sha256sum -c ai/training/bridges/further/reading.sha256
python3 -m ai.training.bridges.further.assess
python3 -m ai.training.bridges.further.confirm
python3 -m ai.training.bridges.further.confirm --confirm
python3 -m ai.training.bridges.further.report
python3 -m ai.training.bridges.further.checks
python3 -m ai.training.bridges.further.trace 116
python3 -m ai.training.bridges.further.trace 130
python3 -m unittest ai.training.bridges.further.test_further
```

The [saved grades](ratings.tsv) replay without any service. The
[trace](trace.py) lists the original Tatoeba contributors and IDs, each
witnessing book, every attempted transfer and its alternatives. The two examples
above come from the following Tatoeba rows, tokenized and aligned under
[CC BY 2.0 FR](https://creativecommons.org/licenses/by/2.0/fr/).

| Example           | Other exchange                                                                                                                     | Exchange in the example                                                                                                                   |
| ----------------- | ---------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------- |
| 116, first group  | [ears, CK](https://tatoeba.org/en/sentences/show/5850521), [eyes, CK](https://tatoeba.org/en/sentences/show/5850514)               | [feet, CK](https://tatoeba.org/en/sentences/show/5850507), [hands, Lindoula](https://tatoeba.org/en/sentences/show/3626582)               |
| 116, second group | [hair, CK](https://tatoeba.org/en/sentences/show/7544616), [teeth, CK](https://tatoeba.org/en/sentences/show/10370255)             | [patience, CK](https://tatoeba.org/en/sentences/show/2543987), [temper, Ergulis](https://tatoeba.org/en/sentences/show/13873018)          |
| 130, first group  | [bed, CK](https://tatoeba.org/en/sentences/show/3393009), [sleep, Amastan](https://tatoeba.org/en/sentences/show/10328215)         | [school, CK](https://tatoeba.org/en/sentences/show/3409378), [work, Amastan](https://tatoeba.org/en/sentences/show/10328217)              |
| 130, second group | [well, Amastan](https://tatoeba.org/en/sentences/show/7866718), [properly, Amastan](https://tatoeba.org/en/sentences/show/8255682) | [everywhere, Amastan](https://tatoeba.org/en/sentences/show/8552131), [perfectly, Amastan](https://tatoeba.org/en/sentences/show/8257914) |
