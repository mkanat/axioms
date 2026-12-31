# What reaches the second sentence?

The [first trial](README.md) left two questions. Did the prominence of the word
in the opening matter? Could the ending identify that word without dropping the
requirement that every piece can also stand between periods?

**Changing which evidence comes first was enough.** Keeping the same opening,
first addition, four-book constraint and candidate endings, we went from 12 to
34 correct assignments in 35 eligible pairs. Those 35 came from 64 attempted
pairs. Only **three of 128 openings** under the latter rule passed the stricter
passage review and were correctly identified from their final sentence alone.
All three came from one pair of topics.

## Follow one construction

> Just before supper the thunder shook the panes in their frames. There was
> thunder in the air, and there was no wind. The rain had ceased, and the
> lightning began to flash.

Try it from the repository root after the
[corpus setup](README.md#how-to-reproduce-the-experiment).

```sh
python3 -m ai.training.beyond.order --prompt 'Just before supper the thunder shook the panes in their frames.'
```

The writer tries `thunder`, `panes` and `frames` in that order and succeeds with
the first. The first addition takes its pieces from pg4296 and pg2415, where the
commas were four and six places after `thunder`. The second uses pg21384 and
pg31419, at distances eight and one. The separate uses between periods came from
four more books.

Of 49,686 appearances of `thunder`, 5,517 distinct paragraphs had `lightning` in
the next forty places after the sampled origin. With 48,067 uses of `lightning`,
the score is $(5517-1)/(49686+48067)$, about 0.0564. The corresponding count for
`rain` was 2,613 and its score about 0.0142. Those links select the last two
pieces, even though neither contains the word `thunder`. Both ordinary and both
stricter readers accepted this passage. Another pair identified the opening from
the last sentence alone when offered `cannon` as the alternative. This is a
selected success.

## A fresh panel with two interventions

Two independent agents wrote 16 pairs each about [living things](living.tsv) and
[scenes and objects](scene.tsv). All 64 changed words differed from those
manipulated in the earlier panels. Each pair appears twice. In the first order
the changed word is second. In the other a final phrase of two to five words
moves to the front. The same words are present. Moving a phrase can change
emphasis and occasionally the reading. These are 32 frames and 128 openings,
with substantial dependence between them.

The [construction](order.py) always uses Hold to select the origin and first
addition S1. It never sees the paired opening. Only the selection of the second
addition S2 changes. Use the same
[ranking criteria](README.md#how-one-proposal-wins) in four ways.

| Rule  | What takes priority in S2                                                                  | Ending for the thunder example                              |
| ----- | ------------------------------------------------------------------------------------------ | ----------------------------------------------------------- |
| Books | Original Hold. Match columns, then count books, then compare links.                        | It was very dark, and it was a dead calm.                   |
| Topic | Match columns, then compare links, then count books.                                       | The shell had burst, and the storm had passed.              |
| Front | Compare links first, then match columns, then count books.                                 | The rain had ceased, and the lightning began to flash.      |
| Fixed | Keep both piece lengths from Books. Drop the standalone filter and book count only for S2. | Then the lightning flickered, and then the cloud passed on. |

The links are the two pieces' strongest connections to the chosen origin,
comparing the weaker one first. All three of the first rules still require each
piece to occur between periods elsewhere. In Fixed, neither of the last two
thunder pieces had such evidence. Each was found next to the connector. All
methods check reuse with and without the comma.

The earlier lead panel motivated the design. The four rules were set before
these trials. Readers were new to the study. Two independently read every
distinct display under the [same instructions](reading.md). They were kept apart
from the writers and had no method labels. A passage reader saw at most one
version for each changed word. An assignment reader saw at most one question per
frame, across both orders and all rules. Passage readers agreed on all five
judgments for 406 of 448 displays, and assignment readers agreed on 135 of 139.
Identical displays share ratings. The model family and possible shared biases
remain the same.

## Changing the order

Two openings had no viable S1. Three others stopped at S1. All four rules wrote
both additions on the same 123 openings. No opening occurred intact in training.
The origin called $x$ is the first feasible word among the three least frequent,
in reading order. Moving the phrase changes which word comes first, and changes
the alignment with S1.

| Out of 64 openings or 32 pairs per order          | Changed word early | Changed word later |
| ------------------------------------------------- | -----------------: | -----------------: |
| Wrote both additions                              |                 62 |                 61 |
| Changed word selected as $x$                      |                 38 |                 19 |
| Both versions selected their changed word         |                 14 |                  6 |
| Pairs missing at least one output                 |                  2 |                  2 |
| Remaining pairs with identical S2                 |                  7 |                 18 |
| Remaining pairs with a literal changed word in S2 |                  0 |                  0 |
| Eligible questions                                |                 23 |                 12 |
| Correct pair under Books                          |                  8 |                  4 |
| Correct pair under Topic                          |                 17 |                  8 |
| Correct pair under Front                          |                 22 |                 12 |
| Correct pair under Fixed                          |                 20 |                 11 |

Nineteen openings lost the changed word as origin when moved, none gained it. Of
61 openings completed both ways, 26 retained the same S1. Under Front, all 12
correct late pairs were correct in early order as well. Ten more were correct
only in early order. Thus the main change here is how many pairs can be
distinguished at all.

For example, changing `tailor` to `soldier` in the following opening leaves both
additions intact under Front. Even the stricter readers accepted both versions.
The subject of the continuation has become the shutters.

> Behind the green shutters the tailor heard a faint tapping. The shutters were
> not yet closed, and the blinds were up. The window was open, and the doors had
> been bolted.

Moving the phrase to the end gave two different origins, `tailor` and `faint`.
For the first the ending included “he was a good workman”. For the second it was
“She uttered a loud cry, and a smile was upon his lips.” One informative clue
can decide a pair.

## Keeping the same S1

Credit requires both graders. Whole requires two intelligible sentences, both
local links and continued development of the opening. Joint also requires a
correct assignment of S2 to its opening in the paired task. Passage counts are
out of 128. Pair counts are out of 35 eligible of 64. Every non-correct
assignment was unresolved. None was unanimously reversed.

| Rule  | S2 readable | Both readable | Opening to S1 | S1 to S2 | Whole | Pair | Joint | Pairs both joint |
| ----- | ----------: | ------------: | ------------: | -------: | ----: | ---: | ----: | ---------------: |
| Books |         121 |           102 |            37 |       31 |    17 |   12 |     7 |                2 |
| Topic |         118 |            98 |            35 |       43 |    14 |   25 |     9 |                0 |
| Front |         102 |            87 |            37 |       30 |    11 |   34 |     5 |                2 |
| Fixed |         103 |            86 |            38 |       40 |    20 |   31 |    10 |                1 |

S1 was literally identical under every rule for each opening. Its grades still
vary with the readers and the visible S2. On the 123 shared attempts Books
gained 20 readable second sentences over Fixed and lost two. Against Topic it
gained three and lost none. Topic gained 21 accepted S1-to-S2 links over Books
and lost nine. None of these comparisons supports a large improvement in entire
passages.

By writing panel, Front recovered 10 of 11 eligible pairs about living things
and 24 of 24 about scenes and objects, each out of 32 attempted. Fixed recovered
8 and 23. All ten of Fixed's joint successes were in scenes and objects. The
simple difference between authors or kinds of writing could matter.

## A second reading with only one ending

The paired task can succeed by elimination. Another 32 fresh agents in 16 pairs
saw one S2 alone with the two openings, at most one question per frame per
reader. They agreed on 248 of 257 distinct displays. Each rule has 70 endings
from the 35 eligible pairs. Of those, 55 used the changed word itself as origin.
The other 15 used an unchanged word.

| Rule  | Right | Wrong | Unclear | Right when chosen / 55 | Right otherwise / 15 | Right and Whole / 128 | Right and strict / 128 |
| ----- | ----: | ----: | ------: | ---------------------: | -------------------: | --------------------: | ---------------------: |
| Books |    16 |     2 |      52 |                     15 |                    1 |                     7 |                      5 |
| Topic |    31 |     3 |      36 |                     30 |                    1 |                    10 |                      7 |
| Front |    48 |     4 |      18 |                     48 |                    0 |                     5 |                      3 |
| Fixed |    44 |     3 |      23 |                     43 |                    1 |                    10 |                      6 |

Under Front, 33 of 37 early and 15 of 18 late endings were identifiable when the
changed word was the origin. The contrast between 48 of 55 and zero of 15 is
descriptive. Easy words may be easier both to choose and to recognize. Only
three individual successes also survived strict passage review, all from
`thunder` and `cannon`. The two orders share much text.

Consider a pair scored correct in **both** orders under Front. The first version
about a carpet is below.

> The carpet still bore a dark stain in the west room. There was no carpet on
> the floor, and there was neither table nor chair. Other furniture there was
> none, and there were two windows.

When the opening named a desk, that version ended “He laid down his pen, and I
handed it to him.” With both endings present readers matched the pen to the desk
and assigned the other ending to the carpet. When shown the furniture sentence
alone **both** readers assigned it to the desk in each order. The passage
readers rejected the link from a stained carpet to an absent one. Three separate
tests exposed three different properties of the same continuation.

## How sensitive are the judgments?

After inspecting some generous readings, we asked two fresh readers per passage
to apply [stricter checks](reading.md#additional-review) for support, syntax and
local continuity. We kept the original ratings. This additional threshold
requires the original two passes and both new approvals. Of 56 distinct passages
with two initial approvals in this trial, 30 survived. None of 56 other passages
selected by hash received both new approvals.

| Rule  | Strict passage / 128 | Strict and correct pair / 128 |
| ----- | -------------------: | ----------------------------: |
| Books |                    8 |                             5 |
| Topic |                    9 |                             6 |
| Front |                    7 |                             3 |
| Fixed |                    8 |                             6 |

Even four favorable readings can be disputed. For the early `cannon` opening,
Front produced “The fort replied with spirit, and a considerable quantity of
powder.” The readers allowed “with” to govern both “spirit” and “powder”.
Whether that stretched construction works is open to judgment. The writing tests
measure agreement under explicit instructions.

## Overlap checks

- Across all rules 336 sentence bodies were distinct. One had both pieces in
  order in the same training paragraph. After removing punctuation, only one
  exceeded 75% consecutive reuse and none occurred intact. Average lexical runs
  for Books, Topic, Front and Fixed were 62.90%, 62.71%, 61.19% and 61.24%. All
  four pieces remain literal source text.
- Nine S1 outputs appeared in the earlier panels. Earlier S2 counts were eleven,
  five, zero and seven. Excluding a whole frame if **any** rule ever reused such
  a sentence left 26 frames, 104 openings, 99 completions each and 29 eligible
  pairs. Correct assignments were 10, 20, 29 and 26. This extra check was added
  after seeing the repeats.
- Exclude any pair with an ending word sharing the first four letters of either
  manipulated word. Correct assignments were 12/35, 24/34, 32/33 and 26/30. In
  the single-ending test they were 16/70, 29/68, 44/66 and 34/60. This spelling
  screen cannot exclude every related form.
- Independent uses between periods occurred for 492 of 492 pieces under each of
  the first three rules. Fixed kept the same 246 S1 pieces. Only 53 of its 246
  S2 pieces had that further use.

## Reproduction

Run the [main study](README.md#how-to-reproduce-the-experiment) first. These
commands use its ledgers to check overlap and recheck approvals. The
[judge](judge.py) verifies every ID in [whole](order-whole.tsv) and
[paired](order-match.tsv) readings. The [additional checks](strict.py) use the
[individual](order-single.tsv) and [stricter](order-strict.tsv) readings. The
two commands with `--blind` regenerate anonymous displays from the ledgers. The
saved judgments capture the readings used here. A new reading can differ.

```sh
python3 -m ai.training.beyond.order
python3 -m ai.training.beyond.order --audit
python3 -m ai.training.beyond.judge --blind
python3 -m ai.training.beyond.judge
python3 -m ai.training.beyond.strict --blind
python3 -m ai.training.beyond.strict
```
