# What changes can we discover by watching Collections move?

We asked what would come up first if we searched English utterances for the same
Masses in different positions. We supplied **no order to find, words to exchange
or marks to change**. The most frequent observation exchanged two interior
Collections. The second most frequent exchanged the first two Collections and
changed a period to a question mark.

Give the [open writer](any/README.md) a sentence such as **She was waiting for
us this morning.** It can choose either change below without being told what
kind of utterance to write.

| How to choose                                                       | Actual output                        |
| ------------------------------------------------------------------- | ------------------------------------ |
| Favor the movement with the most examples of varying one Collection | This morning she was waiting for us. |
| Prefer keeping the words that pass each other just as observed      | Was she waiting for us this morning? |

The strongest clue was **which Collection varies**. Holding the exchanged words
fixed while varying the rest helped especially in asking questions. On separate
Brown and Books test texts the preference above raised agreement between blind
agent readers on a rewording or corresponding question from 65 to 75 of 128
proposals. The count for preserving Meaning alone went from 22 to 21. Requiring
this preference gave 58 successes in 69 answers, 54 of them corresponding
questions or assertions. This stricter rule offered a change on just 387 of
4,350 eligible inputs.

We also asked four narrower questions.

- [Can we make a particular change?](#what-if-we-know-which-change-to-attempt)
  Given the movement but no cuts or words to insert, the program recovered 150
  of 218 entire test rows requiring an insertion.
- [Can the next word depend on a much earlier one?](#which-word-goes-next) On
  matched new openings where a one-word difference should change the next word,
  it got both next words in 37 of 64 pairs.
- [Can one movement help locate another?](scope/README.md) On 48 pairs requiring
  different attachment of the last phrase the first writer got zero pairs. Our
  proposed second step got six. Checking both ends of a Collection got 21.
  Simply checking for whole phrases before commas got 18.
- [Will this help in unmarked prose?](free/README.md) A 2.28-billion-token test
  found rare places where the insertion was useful. Recovering the words that
  should follow it was much harder.

## How the search works

[Similarity from Symbols](../../symbols.md) describes aligning by Mass, asking
which Collections can occupy an interval and using the resulting observations of
Mobility to align again. We used an entire utterance as a Collection. A shorter
or longer interval can itself be a Collection in the next comparison. These are
specific choices of how to look for evidence of Mobility. The paper leaves many
such choices open.

Start with [1,635,630 English utterances](../corpus/tatoeba.md). Use words and
marks as token Masses, folding case. Keep each distinct row of 4–16 tokens once.
This leaves 1,550,633 rows.

1. [Find](mine.py) all pairs with the same inventory, including repetitions,
   after omitting at most one Mass from each. If the inventories already agree,
   omit nothing. When several occurrences of an omitted Mass are possible,
   reject the pair if **any** such choice can preserve the order.
2. Try every pairing of equal retained Masses, including repeated words. A run
   that stays consecutive in the same direction in both rows becomes one
   Collection. Keep the unique pairing that needs the fewest runs. Of 306,292
   differently ordered pairs, 1,908 tied and were set aside.
3. Name the remaining Collections A, B, C and so on in order in the first row.
   Record their order in the second and which Mass, if any, disappeared or
   appeared. Retain both directions, counting each pair once in the
   [survey](survey.py).

Of the **304,384** observations, 11,835 changed order alone, 17,308 added a Mass
in one direction and 275,241 replaced one Mass with another. Counting specific
edits, there were 167,501 different movements and 53,078 recurred. The table
shows the five most frequent and a revealing tenth.

| Rank | Order and edits              | Pairs | Breadth | Linked |
| ---: | ---------------------------- | ----: | ------: | -----: |
|    1 | A B C D → A C B D            | 7,691 |   1,744 |  3,031 |
|    2 | A B C . → B A C ?            | 2,463 |      42 |      0 |
|    3 | `i` A B C → B A `mary` C     | 2,398 |       4 |      1 |
|    4 | A B C → B A C                | 1,554 |     356 |    960 |
|    5 | A , B C → B A C              | 1,389 |     908 |    375 |
|   10 | `ziri` A B C → B A `skura` C |   841 |       1 |      0 |

**Breadth** counts distinct occupants at the least varied position among the
Collections that passed each other, using the canonical direction in
[mine.py](mine.py). By that measure the question change ranks 21st. After
excluding pairs involving CK, the most prolific contributor, the first movement
still leads by count with 1,510. The `ziri` movement comes second with 841 and
the question change third with 630. Creating many similar utterances can elevate
a very specific change.

**Linked** means the two retained English IDs were directly linked or shared
translations in at least two languages. This check uses only IDs. We inspected
link counts on leading training movements before setting up transfer tests. They
never enter the movements or the writer's choices. Links are incomplete and
sometimes connect different uses of the words. They can indicate shared Meaning.
A movement turning an assertion into a question can be useful even with no such
link.

We also counted orders **without specifying the added Mass**. Among additions, A
B C D → A C x B D led with 3,040 observations and 190 different x. The next
order A B C D → A C B x D had 2,609. In the leading order, `to` occurred 833
times, `for` 564, `of` 204, a comma 181 and `with` 122. The corresponding link
counts for the first three were 553, 310 and 70.

## What if we know which change to attempt?

This is easier than the [open choice](any/README.md). We selected leading
movements on training, inspected development and recorded a [plan](plan.md)
before running this search on Tatoeba test. We knew earlier studies of
[questions](../questions/README.md), [participants](../participants/README.md),
[movement](../movement/README.md), [reversal](../reversal/README.md) and
[rephrasing](../rephrase/README.md). The data split uses connected groups of
normalized forms and translation links. Other studies have used these splits
too.

On 193,195 eligible test rows the same search found 6,264 aligned pairs. Select
those exhibiting each requested movement. Give the [writer](write.py) the source
and movement. The other test row therefore **tells us which task is
appropriate**. Use one request per source per task and accept any of its
observed targets. The last row also gives the beginning of the target through A
C. In that row group by source and opening. Directions overlap.

Try all cuts into nonempty Collections. Use a single token for a deletion. If a
Mass must be added, choose one at each cut by these observations.

- Treat the first and last Masses of each Collection as candidate origins. At
  each position count the observations whose occupying Mass occurs there at
  least twice and always with the same insertion. For A B C D the counts in
  order were **76, 669, 203, 285, 231, 554, 33, 0**. The last word of A leads,
  followed by the last of C.
- At the leading origin, take the most common insertion for the occupying Mass.
  Consult the remaining origins in order of decreasing counts if there is a tie
  or no evidence. Use overall counts then alphabetical order to break remaining
  ties.
- Reject any output incompatible with the visible opening or possible without
  displacement. Rank the cuts by the largest number of Collection edges
  simultaneously matching on at least two training observations. The matching
  edges can differ between observations. Use the number of such witnesses, then
  the frequency of these widths, then earliest cuts to settle ties. In a
  removal, require the witnesses for the edge counts to have the same removed
  Mass.

All columns below except **Requests** count exact full targets including
punctuation. **Offered** counts requests where at least one of the generated
choices was right. Uniform gives the expected number correct taking one distinct
generated answer at random. Width chooses the most common widths.
[Adjacent](concordance.py) sums +1 counts divided by the peak count at any
positive offset for each successive pair in the answer, including boundaries. It
uses all Tatoeba training rows. **Edges** is the procedure above. Joint uses the
adjacency sum just after the number of matching edges. All choices consider the
same generated answers and the same single insertion per cut.

| Task                    | Requests | Offered | Uniform | Width | Adjacent | Edges | Joint |
| ----------------------- | -------: | ------: | ------: | ----: | -------: | ----: | ----: |
| A B C D → A C B D       |    1,512 |   1,512 |   76.84 |   349 |    1,068 | 1,313 | 1,361 |
| A B C . → B A C ?       |       36 |      36 |   12.66 |    26 |       15 |    36 |    36 |
| B A C ? → A B C .       |       36 |      36 |   12.66 |    26 |       35 |    33 |    36 |
| A , B C → B A C         |      100 |     100 |   43.58 |    91 |       88 |    91 |    95 |
| A B C D → A C x B D     |      218 |     169 |   15.97 |    84 |      131 |   150 |   155 |
| A C x B D → A B C D     |      220 |     219 |   33.45 |   104 |      183 |   185 |   192 |
| Insert with opening A C |      219 |     169 |  158.03 |   164 |      167 |   166 |   167 |

Knowing the opening often gives the answer away. For 182 of 219 there was only
one distinct generated response. On the remaining 37 the edges rule got 16,
compared with 17 by adjacency. By contrast, for the unprompted insertion given
just the movement, the edges rule was right and adjacency wrong 27 times, with
eight in the other direction. It recovered 107 of 138 requests where **every**
allowed answer was linked to the source.

### Is the writer remembering close examples?

Require the displaced Collections never to have crossed one another in this
combination under the same movement. Also require the source and every accepted
answer to be absent as complete stretches and differ in at least two positions
from every training row of the same length.

| Task                          | Requests left | Width | Adjacent | Edges | Joint |
| ----------------------------- | ------------: | ----: | -------: | ----: | ----: |
| Exchange interior Collections |           209 |    19 |      118 |   108 |   128 |
| Ask a question                |             2 |     1 |        0 |     2 |     2 |
| Inverse question change       |             2 |     1 |        1 |     1 |     2 |
| Remove comma and move         |            42 |    39 |       34 |    39 |    41 |
| Insert                        |            47 |    13 |       22 |    25 |    26 |
| Delete                        |            47 |    18 |       33 |    33 |    35 |
| Insert with opening           |            47 |    34 |       33 |    33 |    33 |

The lead for edges on interior exchanges disappears here. On a different check
excluding all test pairs involving CK it recovered 151 of 228 interior exchanges
against 165 for adjacency. Training retains CK in this comparison. Only two of
the 36 questions pass both novelty checks. The open reading study above checks
question formation on other writing.

**Will the inverse verify the answer?** Often a wrong output also returns to its
starting point. Of 1,512 interior exchanges, 1,402 returned to the source under
the same writer. Of those, 136 had failed the original test. On 218 insertions,
198 returned under deletion and 54 of them had failed. Reversibility alone
leaves the intended placement unresolved.

## Which word goes next?

[Project the movement](prefix.py) onto just the pieces before the new word. Now
we have an opening **without the source**. Search for the cut between A and C by
the same edge procedure. We still specify the family and tell the writer the
insertion goes next.

| Opening only                               | Trials | Edges | Omit leading origin | Last word only | Always `to` | Same offset from leading word | Nearest |
| ------------------------------------------ | -----: | ----: | ------------------: | -------------: | ----------: | ----------------------------: | ------: |
| Test movement openings                     |    213 |   141 |                 145 |            143 |          97 |                            75 |      64 |
| Of these, matched to controls              |    205 |   135 |                 139 |            138 |          96 |                            70 |      62 |
| Other openings, same length and final word |    205 |    12 |                  11 |             11 |          10 |                            13 |      72 |
| Ordinary four-token openings               |  1,024 |    18 |                  39 |             21 |          10 |                            58 |     316 |

The offset control uses ordinary training positions restricted to the 190
insertions. [Nearest](../completion/positions.py) can use every observed Mass.
Each distinct movement opening gets credit for any actual reference. The two
control panels use the first available reference per distinct opening, excluding
the task openings. Their full test rows are held out. The openings themselves
can also occur in training. In the first panel, the leading origin adds little.
In the controls, telling the writer to insert a word at this point is usually
wrong.

### Change one word while keeping the ending identical

The top two insertions suggested a harder [challenge](challenge.md). Eight new
agent sessions wrote eight pairs each. Four other sessions independently
finished the requests, two readings per side, never seeing the mate or being
offered word choices. All 128 had both readers choose the intended word. The
authors deliberately wrote for this contrast. The writer used only Tatoeba
observations.

| Source                     | Unfinished second sentence | Program's continuation |
| -------------------------- | -------------------------- | ---------------------- |
| Maya passed him a biscuit. | Maya passed a biscuit      | to him.                |
| Maya saved him a biscuit.  | Maya saved a biscuit       | for him.               |

In the leading position `passed` had three observations of `to` and `saved`
three of `for` and one of `of`. Neither `biscuit to him` nor `biscuit for him`
occurred together in training. In contrast, for `Dad wrote us a story`, the
program produced `Dad wrote a story to us`. It saw `wrote` at this position with
`to` 25 times and `for` four times. Both readers wanted `for` here.

| Requested output                                      | Individual hits /128 | Both sides right /64 |
| ----------------------------------------------------- | -------------------: | -------------------: |
| Whole new utterance from source, by width             |                   11 |                    5 |
| Whole, by adjacency                                   |                   47 |                   18 |
| Whole, by edges                                       |                   47 |                   20 |
| Whole, joint                                          |                   50 |                   22 |
| Finish entire restatement with source and opening     |                   61 |                   29 |
| Next word with opening alone                          |                   87 |                   37 |
| Next word omitting leading origin                     |                   60 |                    2 |
| Next word using just the last word                    |                   61 |                    0 |
| Next word using [nearest](../completion/positions.py) |                    7 |                    1 |
| Next word given the true cut between A and C          |                  117 |                   53 |

All 128 sources and targets were absent as complete training stretches. One pair
failed the stronger distance check. In 40 pairs the three words around and
including the insertion were new on **both** sides. There the writer got both
next words in 24 pairs and both complete unprompted rewrites in ten. In 17 pairs
both source utterances repeated at least one Mass. The edges procedure got five
of those pairs on each main task, with two pairs correct on all three.

The striking failure was at the end. With no words after the exchanged material
except a period, the writer finished both restatements from a source and opening
in 29 of 32 pairs. With a few more words it got **zero of 32**. That led to
[using one movement to locate another](scope/README.md). The
[book experiment](free/README.md) removes the assumption that we even know where
a movement applies.

## Reproduce

Run from the repository root with Python 3.12 or later. See
[the Tatoeba manifest](../corpus/tatoeba.md) for the required export,
attribution and limitations. Only the local text and position index are needed
once prepared. The scripts below use the standard library.

```sh
python3 -m ai.training.corpus.tatoeba
python3 -m ai.training.utterances.observe --build
python3 -m ai.training.discover_movements.mine train
python3 -m ai.training.discover_movements.survey
python3 -m ai.training.discover_movements.mine dev
python3 -m ai.training.discover_movements.replay dev
python3 -m ai.training.discover_movements.prefix dev
sha256sum -c ai/training/discover_movements/before.sha256
python3 -m ai.training.discover_movements.mine test
python3 -m ai.training.discover_movements.replay test
python3 -m ai.training.discover_movements.prefix test
python3 -m ai.training.discover_movements.challenge
python3 -m ai.training.discover_movements.audit
python3 -m ai.training.discover_movements.write insert "June gave Mel a present ."
python3 -m unittest ai/training/discover_movements/test*.py
```

The [checksums](before.sha256) record the original plan, code, author
[pairs](pairs.tsv), reader [votes](votes.tsv), [instructions](reader.txt) and
inventories of training and development before scoring test.
[requests.py](requests.py) records the original blind assignment. The tests
include an independent exhaustive comparison of all pairs of three- and
four-token rows over three Masses, including repeats and ties. The later studies
have their own plans and reproduction steps for [free choice](any/README.md),
[scope](scope/README.md) and [ordinary completion](free/README.md).
