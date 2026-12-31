# Whole replies to questions from books

> Have you suddenly lost your mind?
>
> I have not suddenly lost my mind.

The [question](https://www.gutenberg.org/ebooks/27454) is from a held-out book.
The reply is constructed. In particular, the reference to _your_ mind became
_my_ mind. Neither sequence of words occurs in the two training texts, even
inside a longer passage. With only that change disabled, the reply was “I have
not suddenly lost your mind.” Both readers accepted the first and rejected the
second.

The distinction between **carrying over a detail** and **adding a new one**
matters. On all 200 distinct book questions where the stricter transfer applied,
132 replies fit and incorporated details of the question. Only 23 added relevant
specific information. Simply reusing an observed frequent reply fit more often,
153 times, and incorporated details 31 times. There was no gain in overall
acceptance on the general sample.

## Extending the order

The [earlier method](README.md) needs two changes in a repeated pair of whole
turns with everything else fixed. Only 13 of 586 Tatoeba test questions fit any
of those orders. None of the recorded replies even had the required form with up
to four words at Y. We tried a different extension of
[the paper](../../symbols.md), aligning parts of the two turns at several
origins. No words identifying kinds of questions, kinds of answers or kinds of
speakers enter the procedure.

1. [Pair adjacent quoted turns](conversations.py). Add 271,607 pairs from
   [PG-19](../corpus/README.md) training books to 4,469 pairs in Tatoeba
   training. Each book turn occupies a whole quoted paragraph of 2–20 tokens.
   The first ends in a question mark. The next can itself be a question. There
   are no speaker labels or intervening paragraphs.
2. [Set the origin](carry.py) at any word occurring once in each turn. Compare
   positions −1 with −1 and +1 with +1. Count every distinct change at each sign
   once per pair. Count matches too. Keep a change if it wins at least twenty
   votes and at least four times as many as the next placement. That gave the
   following observations when both texts were available.

| Relative position | Changes found                                                                      |
| ----------------- | ---------------------------------------------------------------------------------- |
| −1                | me → you, my → your, whose → the, you → I, you'll → I'll, you've → I've, your → my |
| +1                | me → you, yourself → myself                                                        |

3. Find a contiguous Collection shared between the question and reply. It can be
   a single word or many. Within an old pair, allow the changes above beside an
   identical word on the appropriate side. Keep at least one exact word inside.
   Keep a nonempty question beginning and at least one more word elsewhere in
   the answer. For transfers, use answers with one final period or exclamation
   and no earlier sentence stop.
4. A new question can have the same beginning and ending around a **different**
   Collection. Put that Collection in the corresponding position of the answer.
   Apply the changes beside an alphabetic-initial word within the new interval.
   Require the answer to start differently from the question and to retain at
   least one word absent from it.
5. Treat the resulting answer as a new set of positional claims. Check whether
   every consecutive pair and triple touching the replacement occurred somewhere
   in either training text, including punctuation. Different checks can succeed
   in different rows.

In the example, the training pair came from
[book 9179](https://www.gutenberg.org/ebooks/9179).

|             | Question                              | Answer                                |
| ----------- | ------------------------------------- | ------------------------------------- |
| Observed    | Have you **explained it there**?      | I have not **explained it there**.    |
| Constructed | Have you **suddenly lost your mind**? | I have not **suddenly lost my mind**. |

Two different old intervals supported those unchanged ends. The word _mind_
supplies a following position for the change at −1. Reversing the sign also
works in this case because _lost_ occurs on the other side.
[Another question](https://www.gutenberg.org/ebooks/5770) shows where adding
words can go wrong. The answer to “Were you cut adrift?” continued with an
elaborate story about coming into a village, carried intact from
[a different book](https://www.gutenberg.org/ebooks/36923). Both readers
accepted it. The procedure has no evidence that this actually happened.

The [fixed plan](dialogue_plan.md) gives all priorities, tie breaks and
development decisions. **Literal** ranks by the total number of unchanged
positions in the question and then the length of the shared opening. **Joined**
first prefers full pair and triple support, then pair support, then neither. At
equal support it prefers orders witnessed with more than one old interval before
comparing shared positions. **Trusted** uses the joined choice among proposals
passing all three stronger checks.

- All new pairs and triples occur.
- At least two positions match at the start of the question.
- There are at least two different old intervals in the same order, or the old
  one has at least two tokens and the new one differs in length by at most two.

We chose these checks after examining 558 Tatoeba and 347 PG-19 development
pairs. Development gave 177 and 64 stricter replies respectively. We froze the
choices before extracting the PG-19 test exchanges. We treat Tatoeba test as
exploratory because we had previously measured the earlier method's coverage on
it.

## How far can a question get?

After the [existing overlap screen](../corpus/overlap.md), 59 test books
remained available and 23 supplied 1,104 eligible exchanges. The program saw the
complete question alone. It had no answer prefix, length or candidate list. It
[recorded predictions](dialogue.py) before comparison with the following turns.
Counts here include repeated questions.

| Last check passed before stopping                                  |     PG-19 | Tatoeba |
| ------------------------------------------------------------------ | --------: | ------: |
| No training question with this opening token                       |        27 |       7 |
| Opening observed, no eligible transfer                             |       197 |      57 |
| Transfer exists, none satisfies every pair and triple              |       252 |     150 |
| All pairs and triples fit, shared beginning too short              |       256 |      95 |
| Beginning long enough, insufficient repetition or length agreement |       163 |      90 |
| All checks passed                                                  |       209 |     187 |
| **Total**                                                          | **1,104** | **586** |

The first major bottleneck in the book sample after finding a possible transfer
is corroborating the resulting placements. Even their agreement can be
misleading. “Where is your home?” produced “My home is on the desk.” The
[question](https://www.gutenberg.org/ebooks/49529) inherited its answer ends
from a question about a book on a desk by
[Ergulis, Tatoeba 10588309](https://tatoeba.org/en/sentences/show/10588309). The
adaptation changes the object and the speaker reference under
[CC BY 2.0 FR](https://creativecommons.org/licenses/by/2.0/fr/). Local Mobility
was compatible with this combination. The positional tests failed to exclude an
implausible relationship.

| Training source | PG-19 any transfer | PG-19 stricter | Tatoeba any transfer | Tatoeba stricter |
| --------------- | -----------------: | -------------: | -------------------: | ---------------: |
| Tatoeba alone   |                242 |             35 |                  286 |               71 |
| PG-19 alone     |                878 |            204 |                  519 |              157 |
| Both            |                880 |            209 |                  522 |              187 |

In this comparison both transfer evidence and checking text change. The largest
gain comes from adding the many book pairs. The stricter rule exactly matched
**zero** of the 1,104 recorded book replies and one of 586 in Tatoeba. We
therefore separately measured conversational fit.

## Blinded comparison

For each text take the first occurrence of each distinct case-folded question.
Read the first 64 by a [fixed hash order](displays.py), plus **every** question
with a stricter transfer. The sets overlap in 16 book and 17 Tatoeba questions.
The stricter sets contain 200 of 1,059 distinct book questions and 171 of 537
Tatoeba questions. They draw on only 117 and 73 different training pairs. The
200 book questions come from 19 books. Treat examples as related.

Forty agent readers received anonymous, shuffled exchanges in identical case and
spacing. Each distinct display got two readings. No reader saw two versions of
the same question. Require both to give at least the level indicated by the
[criteria](dialogue_rubric.md). Of 2,208 distinct displays the readers agreed on
the exact level for 2,108 and on acceptance for 2,157. These are judgments from
a shared underlying model. Even the recorded turns sometimes need context
missing from the display.

**Common** uses the most frequent complete answer after the longest observed
beginning of the question where that answer occurred at least twice. **Near**
allows a single observation. Both can fall back to the empty beginning.
**Combined** uses stricter transfer where available and common elsewhere.
**Displaced** gives each question the next combined reply in the circular order
of the 64. A missing transfer is a miss.

Each triple in the next table counts sensible replies, replies also
incorporating a specific detail, and replies adding specific information. The
latter two are progressively stricter subsets.

| General sample        | PG-19 out of 64 | Tatoeba out of 64 |
| --------------------- | --------------: | ----------------: |
| Combined              |     48 / 17 / 6 |      42 / 23 / 11 |
| Common                |      48 / 9 / 8 |      42 / 13 / 12 |
| Near                  |    46 / 18 / 16 |      41 / 24 / 22 |
| Literal               |     23 / 23 / 7 |      23 / 23 / 13 |
| Joined                |     22 / 21 / 2 |      29 / 29 / 13 |
| Displaced             |      26 / 3 / 3 |        14 / 2 / 2 |
| Actual following turn |    56 / 45 / 39 |      64 / 51 / 46 |

On the book sample, combined gained two acceptances and lost two relative to
common. Specific replies gained ten and lost two. Using the nearest answer
produced more added details. In the complete set of book rows, common used the
same one-word affirmative reply 534 times. Common matched 53 recorded answers
exactly, near 29 and combined 41. The corresponding Tatoeba counts are 11, 8
and 7.

## What did the transfer contribute?

These results apply **only** where the stricter procedure could make a transfer.
The same three levels are shown. The intervention in the fourth row preserves
the selected answer entirely. In the last two interventions we keep the selected
position fixed and change only the words within it.

| Stricter subset                                | PG-19 out of 200 | Tatoeba out of 171 |
| ---------------------------------------------- | ---------------: | -----------------: |
| Stricter transfer                              |   132 / 132 / 23 |     119 / 118 / 15 |
| Common                                         |    153 / 31 / 30 |      137 / 27 / 25 |
| Near                                           |    144 / 75 / 69 |      137 / 61 / 54 |
| Copy chosen training reply unchanged           |     30 / 24 / 20 |       19 / 15 / 12 |
| Carry words literally without learned changes  |   119 / 119 / 23 |        97 / 96 / 9 |
| Apply changes on the other side of each anchor |   130 / 130 / 23 |     111 / 110 / 10 |
| Actual following turn                          |  188 / 132 / 120 |     169 / 112 / 88 |

Against copying the chosen source in the book subset, moving the interval gained
108 acceptances and lost six. Against common it gained 18 and lost 39. It gained
116 specific replies and lost 15. Since combined and common agree on every other
question by construction, that also gives their exact **differences** over all
1,059 distinct questions. The broader sample's tie on overall acceptance was
optimistic.

- **Word changes.** Among the 32 book questions where transfer changed a word,
  14 were accepted, against one with literal words and twelve with the direction
  reversed. Among the 37 Tatoeba questions, 22 were accepted, against zero and
  fourteen. _Me_ can become _you_ on either side and internal positions often
  have two neighbors, so reversal frequently leaves the output unchanged. These
  are interventions on an already selected position. The follow-up below
  reselects the position.
- **New combinations.** Removing the terminal mark gave 150 new book replies, 88
  accepted, and 123 new Tatoeba replies, 76 accepted. A
  [second audit](novelty.py) ignored every standalone punctuation token and
  searched all training rows in both corpora. This left 142 book replies, 83
  accepted, and 123 Tatoeba replies, 76 accepted. Where **both** question and
  reply were new even then, 52 of 82 book and 30 of 49 Tatoeba transfers passed.
  The unchanged chosen replies passed five and two times. Only six and two of
  the transfers added specific information.
- **Unwarranted detail.** The reply to “How many other children are there?” used
  _twenty_ from “How many years ago?” in another book.
  [The new question](https://www.gutenberg.org/ebooks/28988) and
  [the training exchange](https://www.gutenberg.org/ebooks/41032) share an
  opening. The construction has no basis for the number. The readers still
  credited a specific answer.

## What if the changes affected which position won?

In the first comparison, we picked a position with the changes available and
then switched them off. The changed words had already passed the checks on new
pairs and triples. Their literal replacements could fail those same checks. That
comparison could therefore favor the learned changes even if a search from the
beginning could have found another good answer.

In an [exploratory follow-up](reselect.py) we rebuilt **all** old
correspondences with no changes, then again with their signs reversed. Each
condition got a fresh search, positional checks and selection. A repeat with the
original changes had to reproduce every earlier choice and abstention. Compare
every distinct question, including previous failures. Either intervention
changed a reply or abstention for 67 book and 70 Tatoeba questions. Twelve fresh
blinded agent readers rated all alternatives in this union, with two readings
per display and the same criteria. They agreed on the exact level for 489 of 509
displays and on acceptance for 500.

| Procedure      | Book transfers out of 1,059 | Accepted in the 67 | Tatoeba transfers out of 537 | Accepted in the 70 |
| -------------- | --------------------------: | -----------------: | ---------------------------: | -----------------: |
| Original       |                         200 |                 30 |                          171 |                 45 |
| No changes     |                         190 |                 11 |                          168 |                 22 |
| Signs reversed |                         195 |                 25 |                          173 |                 37 |

These are stricter transfers only. Count an abstention as a miss. Relative to
disabling changes, keeping them gained 20 accepts and lost one in books, and
gained 23 and lost none in Tatoeba. With common fallback instead of abstention
the respective gains and losses were 23 and nine, then 24 and one. The methods
agree everywhere outside this comparison. Reversing the signs had a much smaller
effect than suppressing the changes. This check reuses the test texts, and it
does not establish that the program can identify speakers in general.

These results support using entire Collections to move content between turns and
show a role for direction when the speaker changes. They also locate the limit.
Having enough observations to place a detail in the reply says little about
which **new** detail is true.

[Reproduce the study or try an individual question](replay.md).
