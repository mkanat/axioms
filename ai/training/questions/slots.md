# Two positions, or neither?

The [previous reading test](omission.md) found a word so mobile in questions
that it could reveal another spelling change, yet the restored statements failed
on every reviewed case. Could the training positions themselves tell us to leave
it out? We tested other questions, with ordinary moving words, and let the text
choose between **two locations and an omission**.

These examples are newly written, with the [program's outputs](slots.py) in
normal capitalization and spacing. The last output is a failure.

| Input                                             | Output                                            |
| ------------------------------------------------- | ------------------------------------------------- |
| Have you ever repaired a brass telescope?         | You have repaired a brass telescope.              |
| Don't you ever check the blue toolbox?            | You don't ever check the blue toolbox.            |
| Are you guys ready for the old trail?             | You guys are ready for the old trail.             |
| Are you already reading the blue notebook?        | You are already reading the blue notebook.        |
| Are you ever going to paint that brass telescope? | You are ever going to paint that brass telescope. |

## The observations

In a question `H A Z B ?`, let H be one of the learned movers, excluding the
addition and spelling heads. Take the first qualifying opening A with one of the
[90 insertions](support.md) Z followed by a nonempty tail B. In training
statements count these three positions with **any** learned A. For the first
two, retain the same H. The training tail T can be any nonempty sequence.

| Z       | H     | A H Z T | A Z H T | A Z T |
| ------- | ----- | ------: | ------: | ----: |
| ever    | have  |       0 |       0 |     0 |
| ever    | don't |      50 |       0 |     0 |
| ever    | won't |     103 |       0 |     0 |
| guys    | are   |       0 |      86 |   229 |
| already | are   |      23 |       0 |   695 |
| ever    | are   |       1 |       0 |     0 |

Prefer the more frequently observed position of H with Z. If neither occurs,
pool the evidence across H. Break ties in favor of H first. Omit Z when **both
positions with this H are absent and there is also no A Z T**. The last column
includes any witness of the second, so when the last count is zero only the
first position can veto omission. The [plan](slots-plan.md) records what was
already known about the words and the sample. See
[all counts](slots-counts.tsv).

Hold A and the rest of B fixed. The earlier family decision runs on each
candidate. It changed no spelling here. Rank the possibilities in advance and
have readers judge all three, in an independently shuffled order for each
reader.

## Whole statements on new requests

Take all 1,045 remaining eligible Tatoeba groups, 577 from test and 468 from
development. There were 65 distinct Z. Of 406 questions containing `ever`, 400
had it at the chosen site. In the others, an earlier permitted word occupied the
site.

Each input and its three possible statements went to two of 26 AI readers
following the [earlier instructions](reading.txt). No alternative counts unless
**both** readers accept its grammatical form and preservation of the
proposition. All rows remain in the denominator.

| How H and Z are placed                          | All / 1,045 | Z is ever / 400 | Other Z / 645 |
| ----------------------------------------------- | ----------: | --------------: | ------------: |
| Always H first                                  |         574 |              13 |           561 |
| Always Z first                                  |         456 |               0 |           456 |
| Always omit Z                                   |         658 |             395 |           263 |
| Pool positions over H                           |         616 |              13 |           603 |
| Use only positions for the same H               |         605 |              13 |           592 |
| Prefer same H, use pooled positions when absent |         608 |              13 |           595 |
| Also omit if neither position with H occurs     |         985 |             394 |           591 |
| Instead omit if no A Z T occurs                 |     **990** |         **395** |           595 |
| **Omit only on both absences**                  |     **989** |         **394** |       **595** |

The [fixed decisions](slots-choices.tsv) were H first 570 times, Z first 88
times and omission 387 times. On the combined rule 1,007 statements were
accepted for form, and 989 for form and proposition. Reader A alone accepted
990, reader B 991. They gave the same grade in 1,042 cases. They shared a model
and saw the alternatives side by side. The results reflect these judgments,
including the permission to accept multiple answers and minor changes of
emphasis.

- In 21 cases, neither order nor the omission worked for both readers. Exactly
  one worked in 574 cases, two in 236, and all three in 214.
- The combined rule gave 541/577 acceptable statements in test and 448/468 in
  development. It gave 525/557 for CK and 464/488 for other contributors. No
  input matched a whole normalized training row. Excluding inputs contained in
  training or within a word edit left 447/473, including 198/200 with `ever` and
  249/273 others. Of all 1,045 selected outputs, 86 occurred in training as a
  stretch of words.
- The main gain concerns **one Mass**. Of 387 proposed omissions, 385 were
  `ever`. Only `any` and `perhaps` also qualified for omission. Dropping the
  second check changes just thirteen decisions. Dropping the first changes
  fifteen, all with `ever`, gaining three and losing two. There is no advantage
  here for the combined rule over the simpler check of A Z T alone.
- Outside `ever` the pooled procedure scores higher. It gains thirteen over the
  combined rule and loses five. Of the nineteen questions with `guys`, both
  readers accepted putting it before the mover in seventeen and after it in
  none. With `really` all three versions worked in 119 of 120 cases. With
  `always` all 25 worked with H first, and none when omitted. See the
  [word-level results](slots-words.tsv).

## A real position for a different Meaning

The single witness for `are ever` in the table above is Scott's
[We are ever brutal to those who love and serve us in silence.](https://tatoeba.org/en/sentences/show/639359)
Here `ever` can mean continually. The same position in CK's
[Are you ever going to tell me?](https://tatoeba.org/en/sentences/show/3201021)
has a different use. Those examples are from [Tatoeba](https://tatoeba.org/),
[CC BY 2.0 FR](https://creativecommons.org/licenses/by/2.0/fr/), with
punctuation spacing adjusted.

The one witness blocked omission in all three `Are you ever going to` questions.
For each, both readers rejected both placements and accepted the omission. The
repeated opening makes this a single narrow failure pattern, but it illustrates
the paper's [multiple Meanings](../../symbols.md#multiple-meanings) directly.
Combining different uses of a Mass can give a real position the wrong influence
on the next decision.

Try the position comparison after preparing the Tatoeba training tables in the
[reproduction steps](README.md#reproduce).

```sh
python3 -m ai.training.questions.slots 'Have you ever repaired a brass telescope?' "Don't you ever check the blue toolbox?" 'Are you guys ready for the old trail?'
```

This tool is specific to the tested opportunities. For other statements and
questions use [the earlier procedure](support.md). In the two score files `base`
means H first, `swap` Z first and `origin` omission. The
[reading scores](slots-scores.tsv) compare the three individual possibilities,
and [the combined comparisons](slots-choices.tsv) additionally show the
positions selected from the training counts.
