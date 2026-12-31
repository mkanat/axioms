# Ask about a statement, then reconstruct it

**Can we learn which words to move, which letters to change, and where to put a
moved word back?** Start with English text alone. Keep the endpoints of a
Collection fixed, as in
[Similarity from Symbols](../../symbols.md#alignment-of-collections), and look
for the same pieces when the last Mass changes between `.` and `?`.

We chose which changes of order to look for, starting with `A X T .` alongside
`H A Y T ?`, where A and T stay the same and X and Y can each be absent. Later
we tested openings containing two possible movers. The text supplied the words,
letter changes, positions and contrasts. We used a possible shared Meaning as a
reason to try a new position. The tests measure whether the resulting words
actually work. They give limited evidence about Meaning outside those uses.

On the first blind test, the procedure produced **183 of 228 complete
questions** and **112 of 126 complete statements** exactly as two independent AI
writers did. The full sample had 240 requests in each direction. The difference
matters. Many questions ask for specific information, and some sentences ending
in a period are commands.

Here are two changes the program can make on new text, with case and spacing
restored for display.

| Input                      | Result                       |
| -------------------------- | ---------------------------- |
| He studied music in Wales. | Did he study music in Wales? |
| Did I bring the register?  | I brought the register.      |

A first pass actually wrote `do he studied music in wales ?` and
`i did bring the register .`. Both improved when we used the observed movements
to **align the text again**.

Three results are useful for working with the paper's distinctions.

- **Mass.** [Changes inside a word](#reusing-the-evidence) exposed useful
  movements. Conversely, [earlier movements and spelling changes](support.md)
  helped decide which later words to set aside.
- **Mobility.** [Moving just one occurrence](separate.md) across another word
  could change which spelling worked in the final statement. Word order also
  allowed [more than one acceptable arrangement](confirm.md).
- **Meaning.** [Leaving out a word](omission.md) often preserved grammatical
  form while changing the proposition. A single training use of `ever` in
  [a different sense](slots.md#a-real-position-for-a-different-meaning) licensed
  three bad returns.

## Try it

Prepare [Tatoeba](../corpus/tatoeba.md) first. Run from the repository root with
Python 3.12 or newer. The large files stay under `tmp/symbols/`.

```sh
python3 -m ai.training.questions.discover
python3 -m ai.training.questions.reuse full
python3 -m ai.training.questions.run 'He studied music in Wales.' 'Did I bring the register?'
python3 -m ai.training.questions.construct 'My cousin who has just moved back will visit the twins.' 'Is the mayonnaise too sour?'
```

The first command takes about 16 seconds and 560 MiB of RAM here. `run` shows
the first two passes. Add `--details` for the learned spellings and controls.
`construct` combines the later experiments, scanning the training rows to
collect the needed positions. See [how to reproduce all results](#reproduce).
The program writes folded words and a separate terminal mark. A dash means it
made no proposal.

## Which Mass moved?

The [English training split](../corpus/tatoeba.md) has 1,635,630 rows. After
filtering punctuation and length and folding duplicates separately for each
mark, we have 1,247,249 statements and 151,978 questions. The procedure searches
for one fixed opening A and shared tail T. These examples are from
[Tatoeba](https://tatoeba.org/), licensed under
[CC BY 2.0 FR](https://creativecommons.org/licenses/by/2.0/fr/). Links identify
the originals and their contributors. Punctuation spacing has been adjusted.

| First row                                                                     | Second row                                                               | What the positions show                                      |
| ----------------------------------------------------------------------------- | ------------------------------------------------------------------------ | ------------------------------------------------------------ |
| [You can do it.](https://tatoeba.org/en/sentences/show/1391) (brauliobezerra) | [Can you do it?](https://tatoeba.org/en/sentences/show/2649226) (CK)     | `can` crosses `you`.                                         |
| [He has a dog.](https://tatoeba.org/en/sentences/show/288121) (CK)            | [Does he have a dog?](https://tatoeba.org/en/sentences/show/295974) (CK) | `does` appears at Start and `has` changes to `have`.         |
| [Do what you like.](https://tatoeba.org/en/sentences/show/240656) (CK)        | [What do you like?](https://tatoeba.org/en/sentences/show/16274) (CK)    | The same geometry also occurs with a very different Meaning. |

There are 2,436 observations of `A H T .` alongside `H A T ?`. The frequent ones
include `is` (909), `are` (338), `can` (199) and `was` (193). Requiring three
witnesses admits `what` eight times. **Every one of those examples exchanges it
with the same A**, `do`.

Instead ask whether H moves across an A which also exchanges positions with a
different Mass. This admits 33 moving Masses, including `might` and `shall` with
a single witness apiece, and excludes `what`. On the first test this reduced
proposed statements on the 112 questions both writers declined from 23 to
**one**.

## Reusing the evidence

We also allowed the word adjacent to A to change spelling. Aligning on common
initial letters gives two recurring changes. Removing `s` or `es` goes most
often with `does` at Start. Removing `d` or `ed` goes with `did`. The leading
pure insertion is `do`. These words and endings emerged from the contrasts. See
[methods](methods.md) for all restrictions.

Now return to the statements. Look for a moving Mass that **begins** with one of
the newly found words. CK's
[Tom said that he studied French.](https://tatoeba.org/en/sentences/show/6263013)
aligns with CK's
[Tom said that he didn't study French.](https://tatoeba.org/en/sentences/show/6654588)
The two sentences differ in polarity. They give evidence about the spelling of
`study` after the newly located Mass. Require reciprocal support for each
spelling change. The number of forward word changes rises from 47 to 100.

This can still change the proposition. The same procedure aligns
[She hired him.](https://tatoeba.org/en/sentences/show/887211) (CK) with
[She didn't hurt him.](https://tatoeba.org/en/sentences/show/8521020) (CH).
Fourteen contrasts favor `hired` → `hurt`. The letter change already suggests
`hire`. A later test uses that conflict to reject the new pair.

## First blind test

We took one request per held-out connected group and selected 240 per ending by
hashed ID. Two agents separately wrote the opposite forms, without seeing the
program's answers. The main denominator requires agreement on one nonempty
response. We compare **every word in order and the End mark**, folding case.
These shared-model judgments can contain common errors. A different acceptable
wording also counts as a miss.

| From the same 240 requests per column | Write a question | Write a statement |
| ------------------------------------- | ---------------: | ----------------: |
| Both writers supplied the same answer |              228 |               126 |
| Both declined                         |               11 |               112 |
| Program attempted, all rows           |              240 |               128 |
| Program attempted, both declined      |               11 |                 1 |
| Exact against writer A                |          183/229 |           114/128 |
| Exact against writer B                |          183/228 |           112/128 |
| **Exact on agreed forms**             |      **183/228** |       **112/126** |

The question writer offers too many transformations of commands. Going the other
way, it leaves one agreed question unanswered. The difference between a possible
location and a usable rewrite is consequential here.

| Rule on agreed forms                                  | Question / 228 | Statement / 126 |
| ----------------------------------------------------- | -------------: | --------------: |
| Change End alone                                      |              0 |               0 |
| Also swap the first two words                         |             57 |              66 |
| Reuse the most supported matching opening replacement |             52 |              38 |
| Move a word only                                      |             79 |              67 |
| Also expand attachments and allow simple insertion    |            124 |              96 |
| Add learned letter deletions only                     |            161 |             105 |
| Exact pairs and following-word comparison             |            151 |             103 |
| Both sources, first pass (`joint`)                    |            181 |             111 |
| **Realign and apply again (`again`)**                 |        **183** |         **112** |
| Force a one-word opening on the second pass           |            150 |             110 |
| Omit reciprocal spelling checks                       |            141 |             111 |
| Require the inverse to recover the whole input        |            151 |             108 |
| Remove CK from training                               |            181 |             109 |
| Remove the same number of random training rows        |            187 |             110 |
| Shuffle training End marks within lengths             |            145 |              81 |

- **Repetition.** Among exact results, 179 questions and 99 statements were
  absent even as consecutive words inside any training row. The changed
  beginning alone was absent in 106 and 23 respectively. Excluding inputs
  contained anywhere or within a one-word edit of a training row leaves 100/127
  and 41/48 exact results.
- **Concentration.** CK contributed 597,886 training rows. On held-out CK inputs
  the full method scored 71/89 and 64/73. On other inputs it scored 112/139 and
  48/53. Removing CK changes the text and the amount of text. The matched random
  removal and the End shuffle each use one fixed seed. Shuffling preserves word
  order and the distribution of marks by length before deduplication.
- **Reversibility.** Of 179 agreed questions retained by the round trip, 151
  were exact. A reversible operation can still be wrong.
- **Controlled changes.** In [48 contrasting pairs](changes.tsv) the rule got
  both questions right 19 times and both reverse statements six times. Both
  questions worked for six of eight placement pairs and none of eight embedded
  pairs. The contraction probes deliberately contain identical questions with
  different source spellings. No deterministic reverse operation can recover
  both originals there.

The [first plan](plan.md), [first scores](test-scores.tsv),
[development scores](dev-scores.tsv) and [controlled scores](changes-scores.tsv)
keep the denominators and paired comparisons visible.

## Where does the second pass help?

In the first sample, realignment gained nine questions but lost seven. We
[took fresh components where it changed the output](followup.md). This happened
on 6,671/130,591 remaining statements and 171/15,117 remaining questions. We
took 320 and 160 of those, respectively, and repeated the blind procedure. These
are conditional results.

| What changed                  | Agreed / sampled | First pass | Realign only with identical new Mass and expand attachments | Realign with movers sharing the initial letters | Also guard spelling |
| ----------------------------- | ---------------: | ---------: | ----------------------------------------------------------: | ----------------------------------------------: | ------------------: |
| Separate words when asking    |          153/154 |         13 |                                                          49 |                                             116 |                 128 |
| Joined forms when asking      |          160/166 |         74 |                                                          65 |                                              65 |                  65 |
| Separate words when returning |          154/160 |          0 |                                                          82 |                                             145 |                 145 |

The [spelling check](challenge.py) requires the same first letter and agreement
with any already licensed shortening. Variants with K outside the mover set
contributed only five initial contrasts and changed no retained pair. This
experiment provides little evidence about the need for that particular
restriction. See [all scores](challenge-scores.tsv).

## Does the spelling pair preserve Meaning?

After the experiments we took the [entire inventory](meaning.tsv) of forward
spelling changes from four rules. Two additional AI readers saw just the two
spellings. Could these be forms of the same lexical item in some shared sense?
Two other readers saw triples including the proposed word at Start. Could a
statement and its question use this change and still express the same
proposition? The readers were blind to rule membership. This
[audit](meaning-plan.md) tests possible uses, giving each entry equal weight.
Answers never enter training.

| Inventory                          | Entries | Both accept lexical sense | Both accept proposition |
| ---------------------------------- | ------: | ------------------------: | ----------------------: |
| Direct                             |      47 |                        45 |                      43 |
| Additional after realignment       |      53 |                        48 |                      48 |
| Combined                           |     100 |                        93 |                      91 |
| With the subsequent spelling guard |      95 |                        93 |                      91 |
| Without the reciprocal check       |     286 |                       108 |                      90 |

On the **same 100 original words**, the reciprocal method retained 91 plausible
proposition changes and the one-way method 77. Fifteen worked only with the
reciprocal choice, one only with the one-way choice. The readers agreed that
`drank` and `drink` share a lexical sense. They rejected the proposed change
because using `does` changes tense. The same happened with `belonged` and
`belong`. Selecting a similar word and placing it so as to preserve Meaning are
distinct tests.

The lexical readers agreed on all 294 distinct pairs. The proposition readers
disagreed on one of 305 distinct triples, `needs` with `does` and `have`. A
shared language model can account for agreement as well as a clear distinction
in English. The counts give no guarantee about an individual occurrence or a
word used in another sense.

## What we tried next

- [Movements inside longer Collections](nested.md) shows why choosing the first
  available mover failed and how the words **who, that, which** emerged from the
  earlier position decisions. In the controlled test the procedure got both
  questions in 32/48 pairs, compared with 11/48 for always moving the first or
  last available word. The same procedure failed on other common uses of `that`.
- [Returning a word to its former position](placement.md) tests the paper's
  signed position matrix. In a fresh blind test the new rule gave **195/224**
  exact statements, up from 145. The same page reports what changed with larger
  sets of books.
- [Combining the rules](construct.py) is a retrospective experiment. Before
  allowing a second mover to cross the opening, it checks that the earlier rule
  would actually have moved the first one. This protects an earlier change of
  spelling or an apostrophe expansion. It uses the new position criterion for
  single-word returns. On the first test rows the [replay](replay.tsv) gave
  189/228 and 112/126. Those rows had already been inspected.

## Can moving one word change a distant word?

With **Do you see anybody near the old turbine?**, the final procedure writes
**You see somebody near the old turbine.** With **Don't you see anybody near the
old turbine?**, it writes **You don't see anybody near the old turbine.**

- [The three beginnings](family.md) appeared when we looked for words occupying
  the same position after a movement, both bare and with different common
  endings. The `no` → `any` alignment was more frequent than `some` → `any`. In
  a separate blind test, using `no` produced a grammatical form in 267 of 320
  cases and preserved the proposition in **none**.
- [Aligning on earlier words](conditions.md) needed two passes. At first, `see`
  looked like an indicator for keeping `any` in statements. Count only up
  through the first such indicator in each training row. Much of the evidence
  for `see` then disappears, while `don't` remains. On a new sample of 570 `any`
  questions the two writers agreed on 554. Keeping the word got 34 statements
  exactly, exchanging it got 464, and the second pass got **493**. Of 85
  agreements on book questions it got 68.
- [Internal changes](separate.md) hold the initial mover fixed and test changing
  just one other Mass or its position. In 73 paired agreements where only `any`
  moved, the earlier position rule got both statements exactly on 41 pairs.
  Checking for the same anchors anywhere got five.
- [Alternative word orders](confirm.md) test how much a different position
  actually matters. On 138 controlled questions with `really` where the two
  orders differed, both readers accepted both in 116 cases.

## Can one change expose another?

Given **Does he still repair the blue clock?**, the earlier procedure wrote **He
will repair the blue clock.** Training examples supported exchanging `still` for
`will` in this position. A second use of the text found that `still` could be
inserted here. Set it aside, make the remaining change, then put it back. The
result is **He still repairs the blue clock.**

This [insertion experiment](insertions.md) gave **442/476** exact statements
compared with 385 previously, on questions selected for the opportunity.
Repeating the operation made a difference on questions with two inserted words.
Only one of the 960 natural inputs allowed two such removals, and its result was
unchanged. We used separate paired interventions to test that second
application. Both forms worked on 126/133 paired agreements compared with 79
when removing just one word. Try
`python3 -m ai.training.questions.insertions 'Does she still really need the old hammer?'`
after preparing the Tatoeba tables below.

The [next experiment](support.md) turned this around. Allow even weak evidence
that a word can be inserted, then check whether older evidence of its own
movement or spelling change outweighs it. This rescued `like`, with only three
insertion witnesses against 373 for spelling. On a new sample enriched for these
opportunities it improved complete questions from 772 to **984/1,114** and
complete statements from 1,013 to **1,045/1,076**.

## Does the removed word have to come back?

- On 365 selected questions where the operation changed the answer, two
  [blind readers](omission.md) accepted 354 of the forms with the word put back
  and 354 without it. They accepted the **same proposition** in 339 versus
  only 55. With `never` the comparison was 108 versus zero.
- In the other direction the instructions to preserve `ever` hurt. Both readers
  rejected the 29 changed statements with `ever` restored. Fourteen of them had
  received credit in the exact comparison.
- On [1,045 new questions with ordinary movers](slots.md), prefer the observed
  side of the mover. Drop the inserted word only when two positions are absent
  in statements. Both readers accepted the grammatical form and proposition of
  989 proposals. **385 of 387 omissions concerned `ever`**. A simpler condition
  got 990. Outside `ever`, pooling observations over movers helped more.

After preparing the tables below, try the two operations separately.

```sh
python3 -m ai.training.questions.support 'I almost bought the green telescope.' 'Does she like this little telescope?'
python3 -m ai.training.questions.slots 'Have you ever repaired a brass telescope?' "Don't you ever check the blue toolbox?"
```

## Does the earlier combined writer carry over to other English?

Before the word family and insertion studies, we fixed the
[combined writer](construct.py) and gave it
[320 fresh Brown and Books requests](transfer-plan.md). The procedure uses
Tatoeba evidence throughout. Eight new AI agents wrote two blind references per
row. Take all distinct eligible questions and then statements by hashed row ID,
excluding any normalized whole row also in Tatoeba. We treated Brown's repeated
final question marks as a single mark.

| Source and task | All | Both gave same answer | Earlier `again` | Combined | Attempted / both declined |
| --------------- | --: | --------------------: | --------------: | -------: | ------------------------: |
| Brown, ask      |  93 |                    87 |              55 |       57 |                       6/6 |
| Brown, tell     |  67 |                    31 |              13 |       16 |                      0/36 |
| Books, ask      | 109 |                    99 |              69 |       69 |                       9/9 |
| Books, tell     |  51 |                    22 |              16 |       16 |                      0/29 |

These lower scores show the limits of learning from short conversational
utterances. The combined procedure attempted all the statements, 27 of 67 Brown
questions and 21 of 51 Books questions. On Books, Austen contributed 87 of 99
agreed statements and 21 of 22 agreed questions. Other styles might yield
different results. [All scores](transfer-scores.tsv) use the same tokenizer on
proposals and references. We corrected one trailing apostrophe in Brown's
scoring by applying that rule to both sides. This changed 15/31 to 16/31 without
changing any prediction.

## Reproduce

Run the following after preparing Tatoeba. Each reading panel's checked
reference digests ship here. Reproduction requires no agents or network access
once the matching corpus is available. The English source files and individual
predictions stay local. The original controlled examples in this directory are
[changes](changes.tsv), [series](series.tsv) and [location](location.tsv). Later
interventions are generated from corpus rows.

```sh
for source in full outside subset shuffled
do
  python3 -m ai.training.questions.discover "$source"
done
python3 -m ai.training.questions.reuse full outside subset shuffled
python3 -m ai.training.questions.study dev test changes
python3 -m ai.training.questions.challenge
python3 -m ai.training.questions.revision
python3 -m ai.training.questions.positions
python3 -m ai.training.questions.families
python3 -m ai.training.questions.family
grep -Ev 'full-(transfer|repeat|separate|confirm|insert|support|slots)\.tsv' ai/training/questions/predictions.sha256 | sha256sum --check
python3 -m ai.training.questions.score dev test changes challenge revision series fresh
python3 -m ai.training.questions.audit
python3 -m ai.training.questions.family_score --audit
python3 -m ai.training.questions.family_score --replay
python3 -m ai.training.questions.sense --score
python3 -m ai.training.questions.meaning --verify
python3 -m ai.training.questions.interior
python3 -m ai.training.questions.construct --replay
python3 -m unittest ai.training.questions.test_run
```

For the independent transfer and the tests of internal changes prepare
[Brown, Books and PG-19](../corpus/README.md). These commands use only the
held-out portions of these sources. The insertion panel excludes the
[800 group winners](../movement_letters/separate.tsv) used in the unspaced
study. The final command checks all panels.

```sh
python3 -m ai.training.questions.transfer
python3 -m ai.training.questions.transfer --score
python3 -m ai.training.questions.replicate
python3 -m ai.training.questions.repeat_score --details
python3 -m ai.training.questions.repeat_score --audit
python3 -m ai.training.questions.separate
python3 -m ai.training.questions.separate_score --audit
python3 -m ai.training.questions.confirm
python3 -m ai.training.questions.confirm_score --audit
python3 -m ai.training.questions.order --score
python3 -m ai.training.questions.insertions
python3 -m ai.training.questions.insert_score --audit
python3 -m ai.training.questions.support
python3 -m ai.training.questions.support_score --audit
python3 -m ai.training.questions.omission --score
python3 -m ai.training.questions.slots
python3 -m ai.training.questions.slots_score
sha256sum --check ai/training/questions/predictions.sha256
```

To try the conditional writer after the initial Tatoeba training steps, use
`python3 -m ai.training.questions.replicate 'Do you see anybody near the old turbine?' "Don't you see anybody near the old turbine?"`.
It uses the full and outside training tables and the observed graph shipped
here. The last output per example uses the second count.

The [method notes](methods.md) map all controls and include the review
instructions, thresholds and file conventions. For the additional scale study,
first prepare [PG-19](../corpus/README.md) and run
`python3 -m ai.training.questions.scale`.
