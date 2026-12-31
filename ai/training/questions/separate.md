# Can the same opening lead to different choices?

On the [earlier paired test](conditions.md), checking only the first word came
very close to using the whole set of earlier positions. Here we hold that first
word fixed in every pair. We test two changes independently. The
[plan](separate-plan.md) describes what was known before we obtained new
answers.

## Keep every word, change one position

Here are two questions written for this test, with the corresponding statements
the program produced. Capitalization and spacing have been restored.

| Question                                        | Statement                                        |
| ----------------------------------------------- | ------------------------------------------------ |
| Are there **any** sharks that don't have teeth? | There are **some** sharks that don't have teeth. |
| Are there sharks that don't have **any** teeth? | There are sharks that don't have **any** teeth.  |

Only one word moved. It crossed `don't`. This changes what the question asks
about, and in the second statement `any` now has an earlier anchor.

Four AI authors wrote [80 such pairs](location.tsv). After removing `any` the
words are identical in order. These deliberate contrasts are designed to test
the proposed restriction and often use similar openings. They give no estimate
of prevalence. Other AI writers received one version at a time and tried to
write a corresponding statement. Nobody received both members. We score a pair
only when the two writers for each member agreed on the entire statement.

| Word crossed |  Pairs | Both agreed |  Keep | Check opening word | Check anywhere | Before, first count | Before, second count | Reachable |
| ------------ | -----: | ----------: | ----: | -----------------: | -------------: | ------------------: | -------------------: | --------: |
| didn't       |     20 |          20 |     1 |                  0 |              1 |                  10 |                   12 |        13 |
| not          |     20 |          20 |     3 |                  0 |              3 |                  10 |                   10 |        13 |
| don't        |     20 |          18 |     1 |                  0 |              1 |                   8 |                   10 |        11 |
| without      |     20 |          15 |     0 |                  0 |              0 |                   8 |                    9 |        10 |
| **Total**    | **80** |      **73** | **5** |              **0** |          **5** |              **36** |               **41** |    **47** |

Each score requires **two complete exact answers**. Reachable allows the best
possible choice of spelling at the family site on each side, with everything
else held fixed. The later rules for separately expressed words below made no
difference here. The procedure from the previous study got the same answers. In
64 of the 73 paired agreements the proposed statements before the family choice
retained the same order around `any` after removing it. All 41 two-sided
successes were among those 64.

The difference between checking anywhere and checking before the site is
substantial. The latter gained 40 pairs and lost four. On the side where `any`
came first, it got 46/73. When `any` came second it got 53/80, of which 49
belonged to the 73 paired agreements. A shared family word in an utterance can
be compatible with several different Meanings. We measured the particular form
chosen under instructions to preserve the proposition, including which spelling
each writer retained.

## Replace one word after the opening

Start with the earlier discovery of movers H and extended movers H′ ending in
`n't`. Return to the training text. If one row says `A H′ T .` and a second says
`A H X T .`, which X is most widely supported across these initial words?
**`not`** appeared in 2,232 contrasts involving all twelve H. `never` came next
by breadth with 247 across nine. This evidence about overlapping positions still
cannot establish equivalent Meanings.

Now try inserting Y in a question, changing `H A T ?` into `H A Y T ?`. The
broadest insertion here was **`really`**, with 645 contrasts across eleven H.
Both leaders are also the most frequent in their respective searches. See
[all leading words](separate-counts.tsv).

Take a previously used question with an `any` word and a known opening A. Create
two new questions by inserting X or Y right after A. Six hundred and forty new
prompts come from 320 earlier groups. They are synthetic interventions. Some are
awkward. None of the new inputs appeared even inside a longer training row.
Eight were within one edit of a training row.

Test two existing operations and an additional one.

1. Use the previous procedure without change. It may remove H altogether.
2. On seeing X after A, **retain H before X** in the statement, as in the new
   alignment. Keep the previous spelling decision about `any`. This was the
   primary new procedure.
3. Apply the same return of H on seeing Y too.

| Earlier use of H            | Pairs | Both agreed | Previous | Also return H before X | Return H before either |
| --------------------------- | ----: | ----------: | -------: | ---------------------: | ---------------------: |
| Addition or spelling change |   160 |         153 |        0 |                **135** |                      0 |
| Movement                    |   160 |         144 |       18 |                     18 |                **135** |

The procedure tried every input. On one question in each of the four arms, both
writers declined. The [paired scores](separate-pairs.tsv) and
[individual results](separate-scores.tsv) record every condition.

For `do`, `does` and `did`, the previous procedure failed on **all** 159 agreed
X questions. The new rule got 158. It left the 135/153 matches on Y intact.
Returning H on both arms destroyed those Y answers. For ordinary movers, the new
rule improved the X arm from 146/157 to 157/157 but left Y at 18/146. Returning
H on both arms recovered many of those exact orders. The two kinds of H call for
different decisions.

Word order matters to an exact score, even when two different orders may both be
understandable. The [next test](confirm.md) uses a second insertion, new natural
questions and a separate acceptability review.
