# One movement can expose another

Why did the preceding experiment produce `will` where the input said `still`? In
fourteen training contrasts, aligning Start, End, the opening A and the shared
tail T left `will` in `A will T .` opposite `does` and `still` in
`does A still T ?`. The correspondence was strongest **in both directions**.
Another 29 contrasts supported `should` for `did` and `really`.

This led to a different use of [the earlier observation](separate.md) that
`still` and `really` are often inserted after A. Temporarily remove an
insertion, ask the original question about the next available Mass, then restore
the insertion at its original position relative to A. Only restore it when the
new form still contains A in the expected place.

For example, these are new inputs with the program's exact words, capitalized
and spaced for display.

| Input                                      | Earlier                              | Remove one                                 | Repeat as needed                       |
| ------------------------------------------ | ------------------------------------ | ------------------------------------------ | -------------------------------------- |
| Does he still repair the blue clock?       | He will repair the blue clock.       | He still repairs the blue clock.           | He still repairs the blue clock.       |
| He still repairs the blue clock.           | Do he still repairs the blue clock?  | Does he still repair the blue clock?       | Does he still repair the blue clock?   |
| Does she still really need the old hammer? | She will really need the old hammer. | She still does really need the old hammer. | She still really needs the old hammer. |

In the third row, setting aside `still` exposes `really`. Setting aside `really`
exposes `need`. The earlier spelling rule can now produce `needs`. Both removed
words return, in order, between `she` and `needs`.

## How much evidence should license this?

The [plan](insert-plan.md) used the 42 openings A learned from movements and the
twelve H learned from their extensions. Look for both `H A B ?` and `H A Z B ?`
in training, excluding the separately discovered expansion `not`. There were 32
Z with at least three distinct H. Requiring at least three examples for each of
at least three H yields eleven.

| Z        | Distinct H with at least three witnesses | All witnesses |
| -------- | ---------------------------------------: | ------------: |
| really   |                                       10 |           645 |
| still    |                                        5 |           627 |
| guys     |                                        6 |           175 |
| ever     |                                        6 |           160 |
| all      |                                        6 |           143 |
| already  |                                        7 |           120 |
| actually |                                        6 |            58 |
| even     |                                        4 |            38 |
| also     |                                        4 |            32 |
| two      |                                        4 |            30 |
| both     |                                        3 |            26 |

See the [full 32](inserted.tsv). To apply the rule, try the openings in order
from shortest to longest. Remove consecutive permitted words after the first
qualifying A while leaving a tail and at least three words. On questions
restrict the removal to initial `do`, `did` and `does`, learned earlier. Then
apply [the previous writer](confirm.md), restore any words and apply the
[family choice](conditions.md).

## Natural requests

We drew all 423 remaining Tatoeba test questions with an opportunity under the
32-word rule and 423 of 2,478 corresponding development statements. We added 57
other questions from 1,947 and 57 other statements from 77,893. The other inputs
have a learned A and a tail but no qualifying Z. Thirteen of the statements with
a qualifying Z have only three words, preventing any removal. All 960 natural
prompts came from separate groups. The [selection](insertions.py) excluded
previous panels and 800 groups from the unspaced study.

Sixteen new AI writers worked from the [same instructions](guidelines.txt). Each
prompt went to two writers. They agreed on one full answer in 461 cases when
asking and 476 when returning to a statement. They both declined one and two
respectively. All methods tried every prompt. The
[exact scores](insert-scores.tsv) count agreement on the entire new form.

| Operation before the earlier change | Ask / 461 | Gains, losses | Tell / 476 | Gains, losses |
| ----------------------------------- | --------: | ------------: | ---------: | ------------: |
| None                                |       242 |             — |        385 |             — |
| Set aside any one word after A      |       348 |       155, 49 |        399 |        67, 53 |
| Permit all 32                       |       385 |       157, 14 |        422 |        68, 31 |
| Only the leading two                |       271 |         33, 4 |        422 |         37, 0 |
| **Require repeated evidence, 11**   |   **295** |     **58, 5** |    **442** |     **57, 0** |

Three questions are important for interpreting these numbers.

1. **Why restrict the word at all?** On the other inputs, unrestricted skipping
   reduced 45/56 to 12/56 when asking and 53/56 to 31/56 when returning. All 31
   losses on the return with the 32-word rule were on `like` (103/103 to
   72/103). Its three insertion witnesses involve three distinct H. This
   suggested the [next check](support.md).
2. **Did the new word actually compete with spelling?** Of the 288 questions
   eligible under the eleven-word rule, 71 showed a potential conflict. In 37, a
   longer known opening already absorbed `really` after `did`. The rule changed
   only 34 predictions among the 71. It gained 31 with `does` and `still` and
   one with `did` and `really`. On the 70 agreements among all potential
   conflicts it improved 25 to 57.
3. **Did the second removal or the opening choice help?** Only one of those 288
   questions, and none of the 172 eligible statements, permitted a second
   removal. Restricting the procedure to one gave identical results on every
   natural row. Insisting on the longest known opening blocked some sites but
   also left every prediction unchanged. These comparisons cannot distinguish
   the procedures here.

## Two insertions on the same question

To test the second removal, take the most common **adjacent pair** of the eleven
words after a known opening for each spelling head. The winning pair occurred
only twice for each head in training. These were adjacent words, with no
requirement that either word separately drop out of those exact rows.

From further test groups, insert the first word alone or both into otherwise
identical questions. Require neither result anywhere as a whole normalized
Tatoeba row. This left 517 of 518 candidates for `did` and 112 of 118 for
`does`. We took 80 of each and kept the members of a pair with different
writers. These deliberate interventions can make awkward questions. Writers were
asked to preserve `ever` if possible. For the single and double versions of
`did`, the writers both declined two apiece. For `does`, they declined zero and
six together.

| H    | Insertions               | Both agreed / pairs | Earlier | Skip first word regardless of evidence | Remove one of 11 | Repeat with 11 | Gains, losses over one |
| ---- | ------------------------ | ------------------: | ------: | -------------------------------------: | ---------------: | -------------: | ---------------------: |
| did  | ever, then ever really   |               59/80 |       0 |                                     46 |               46 |         **54** |                   8, 0 |
| does | still, then still really |               74/80 |       0 |                                     33 |               33 |         **72** |                  39, 0 |

The [paired results](insert-pairs.tsv) require both complete answers to be
exact. All 32 and the longest-opening control also gave 54 and 72. In 103 of 160
cases, A followed by the second word was itself a known opening. Removing only
the first word could therefore suffice. Repeating changed the full prediction
for 55 double versions, including 48 with agreements on both versions. It gained
47 and lost none on those 48. This establishes an effect of applying the
operation again **on these interventions**. It says little about how often the
second application will help naturally.

## Repetition and contributor checks

The [audit](insert_score.py) found 1,120 separate groups and no original input
occurring as a whole training row. Among dual agreements with an eleven-word
site, the **shortened** form occurred in training for 60/161 statements and
86/285 questions. We additionally removed cases where either original or
shortened input occurred as a stretch of training words or within one word edit
of any training row. On the remaining agreements, applying the rule improved
asking from 18 to 38 of 52 and returning from 49 to 64 of 68. Requiring this for
both interventions in a pair left 56 paired agreements. One removal worked on 22
and repeating worked on 53.

Among the same eligible natural agreements before that extra filter, CK
contributed 88 when asking and 198 when returning. The eleven-word rule improved
exact forms from 51 to 75 and 139 to 187 respectively. On other authors' rows
the changes were 28 to 57 of 73 and 72 to 81 of 87. Natural examples and
interventions share words and familiar openings. The reference writers also
shared a language model. Agreement can reward a particular preferred order even
when another is acceptable, as [the earlier reading test](confirm.md) showed.
