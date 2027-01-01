# Can three substitutions be made together?

**A grammatical choice at each position does not guarantee a grammatical
combination.** Of 616 eligible Brown test sentences, 416 allowed each of the
three changes separately. In **23 of those 416** (5.53%) at least one
combination failed. The precise count is sensitive to borderline grammar
judgments. Only one of those 23 had clear agreement on every changed sentence. A
[fresh review](#would-independent-readers-find-the-same-failures) found a
failure again in seven of the 23.

Consider Brown test row 1940, file `cf07`. The program learned three
substitutions from other files. All three replacement pairs were new at their
respective distances. Both readers agreed on each of the seven changes. The
table abbreviates the middle of the question.

| Start of the question                  | With “the loving husband” | With “the loving heart” |
| -------------------------------------- | ------------------------- | ----------------------- |
| Is it necessary to add … the hazard …? | Original                  | Pass                    |
| Is he necessary to add … the hazard …? | Pass                      | Pass                    |
| Is it possible to add … the hazard …?  | Pass                      | Pass                    |
| Is he possible to add … the hazard …?  | Fail                      | Fail                    |

“He” can be the person needed for the task. In “Is he possible to add?” he could
be the one added. Here “the hazard” already occupies that position. Changing
“husband” to “heart” makes no difference to this failure.

## What the program could see

The [plan](plan.md) specifies the choices made before scoring. Training contains
45,583 sentences. For each lower-case alphabetic word with at least 50
occurrences, collect the distinct pairs of words or punctuation immediately
before and after it **in the same occurrence**. Include sentence boundaries.
Keep case and all supplied tokens. Choose the other eligible word with the
largest fraction of shared pairs in the union. Require at least five shared
pairs and a fraction of at least 0.05. This gives 932 fixed substitutions.

The held sentence determines which positions to **test**. Each substitute
depends only on its source word. Take one triple per eligible sentence,
requiring distinct words, at least one adjacent pair of edits and three
previously unseen pairs of replacements at their resulting signed distances. All
unmodified tokens stay in place. This covers 616 of 5,775 rows across all 52
Brown test files. None of the 616 source sentences appeared verbatim in
training. The other 5,159 rows fall outside the experiment.

## Planned sample and follow-up

Draw uniformly with replacement until all three single changes have passed in
320 draws. This took 476 draws of 326 distinct rows from 51 files. The 320
qualifying draws represent 222 rows in 49 files. Conditional on fixed judgments,
the draws sample uniformly from the qualifying population. At a 5% benchmark and
2.5% per tail, the exact binomial test has 92.30% power at 10% and 99.46% at 1%.
It requires at least 25 failures or at most eight.

The observed **22/320** failures (14 distinct rows in 11 files) were
inconclusive, with an exact 95% interval of 4.36%–10.22%. Dropping each file in
turn gave 5.81%–7.14%. The interval addresses sampling variation within these
rows. It cannot account for inconsistent judgments.

We then [planned a census](census.md) and finished the two remaining batches.
The census includes the sample. It gives the observed rate under this rubric for
the entire eligible population, with no further sampling test. Reclassifying
just three failures as passes would put the result below 5% (20/416).

| Among rows where every single edit passed                                       | Planned draws |   Census |
| ------------------------------------------------------------------------------- | ------------: | -------: |
| At least one combination failed                                                 |        22/320 |   23/416 |
| Failed double edits                                                             |        25/960 | 25/1,248 |
| Failed triple edits                                                             |         8/320 |   12/416 |
| Triple failed after all six simpler edits passed                                |         1/299 |    4/397 |
| Any failure when all three pairs were new at **every** distance in either order |          4/51 |     4/73 |
| Any failure with decisive agreement on all seven edits                          |         2/267 |    1/349 |

Census failures span 18 files. The readers and reviewer reached a decision on
every combination in the 416 qualifying rows. Among the 1,248 doubles, 575 pairs
had never shared any training sentence in either order. Eight failed. Of the 673
pairs witnessed at some other distance or direction, 17 failed.

## How reliable are the judgments?

For each row, the seven edited sentences went to seven separate pairs of GPT-6.2
Sol readers at high reasoning effort. Within each pair, readers worked
independently. Each saw the full sentence with a shuffled ID. Readers had no
access to the source answer, related edits or method. Only grammar counted. The
experimenter reviewed every split and uncertainty against the
[rubric](plan.md#reader-instructions). The reviewer knew the study design and
saw the readers' reasons. Exact duplicate texts shared a decision. Across both
splits there were 4,767 distinct changed texts. Readers agreed on 4,431,
including 74 joint uncertainties. The [410 reviews](review.tsv) left 33
uncertain.

In the census, both readers approved all three single changes on 387 rows. They
both rejected the same combined change in four of those. Requiring decisive
agreement on all seven outputs leaves 349 rows with one failure, the “Is he
possible” example above. This stricter subset selects easier judgments. It
cannot estimate the rate on all 416. **None of the four apparent failures unique
to the triple had unanimous judgments throughout.** In row 4577, for example,
both readers were unsure about two double edits involving “head” as a count of
livestock. The review allowed them. The triple failed even though its additional
change was only “morning” to “evening.” Such differences can reflect judgment
noise.

## Would independent readers find the same failures?

**Seven of the 23 failures survived a fresh review.** The total changed much
less than the identities of the failing rows. We
[planned this check](recheck.md) after the census. We kept all 616 original rows
and replaced all seven decisions on the 160 rows where any initial vote was
uncertain or disputed.

| First census                     | All combinations passed | A combination failed | Unresolved | At least one single failed or was uncertain |
| -------------------------------- | ----------------------: | -------------------: | ---------: | ------------------------------------------: |
| 393 all passed                   |                     363 |                   11 |          3 |                                          16 |
| 23 had a failed combination      |                       1 |                    7 |          0 |                                          15 |
| 200 lacked three passing singles |                       2 |                    2 |          0 |                                         196 |

On the original 416 qualifying rows, the second count was 364 passes, 18
failures and three unresolved, with 31 losing a single. Four other rows
qualified. That gives **20 failures in 389 qualifying rows**, with three more
unresolved (5.14%–5.91%). The initial 23 and revised 20 amount to 3.73% and
3.25% of the same 616 source rows. Thirteen failures were new. The two panels
agreed on 923 of 1,120 changed sentences in the disputed rows, and on the full
pattern for 69 of the 160.

Fresh readers also judged the one initially unanimous failure and 40 randomly
selected unanimous successes, mixed into the same packs without identification.
Of the 40 successes, 37 passed again, two lost a single and one failed on a
double. The “Is he possible” example retained all seven decisions. Both new
readers passed each single and rejected both offending combinations. The only
new split was on changing “it” and “husband” together, which the adjudicator
accepted. Replacing the 41 checks too gives **21 failures in 387** and three
unresolved. All 23 original failing rows thus had a fresh review. The seven with
a failed combination in both panels were rows 77, 1940, 2398, 4577, 4616, 4671
and 5160. For instance, both panels rejected “tried done in thought” in row
4616, but the individual “seemed done in thought” is debatable. The repeated
verdict alone cannot establish a grammatical dependency.

Seven fresh pairs of GPT-6.2 Sol readers, at high effort, read 1,407 changed
sentences under the same rubric. Each pair saw one variant per source row. They
agreed decisively on 1,114. A separate GPT-6.3 Astra reader at medium effort for
each pack reviewed the remaining sentences, blinded to both panels' votes. All
judgments were locked before comparison. Shared model behavior can persist
across panels. This check addresses sensitivity to the disputed rows, and leaves
most unanimous decisions unchanged.

## A separate stress test for articles

The training map suggested another failure before scoring. At a lower threshold
of 0.035, “the” maps to “a” (overlap 0.03652). Use every eligible development
sentence where the adjacent replacement also changed a consonant initial to a
vowel initial. Brown development row 1084, file `cd10`, gives “a director” and
“the editor” individually, then **“a editor”** together. The third change,
“world” to “car”, left this pattern intact. Both readers agreed on every edit.

All three single edits passed in 46 of 66 rows. **29/46** failed in combination,
each on the article pair and the triple. This includes 26/43 with decisive
agreement on all seven results, and 7/7 where all three pairs were new at their
signed distances. A vowel letter can still begin a consonant sound, as in
“universe.” The challenge deliberately selects risky cases. Its rate has no
place in the primary estimate.

The main experiment's 0.05 threshold excluded “the” to “a”. Of 33 distinct
following-word changes in the challenge, 21 also occurred across 58 test rows,
but zero test triples contained the article change.

## All attempts

Each cell gives accepted / failed / uncertain. The unchanged original is
automatically exact. All other acceptances are alternatives. There were zero
abstentions within the selected rows.

| Set               | Exact originals |      One change |      Two changes | Three changes |
| ----------------- | --------------: | --------------: | ---------------: | ------------: |
| Planned draws     |             476 | 1,235 / 184 / 9 |  1,073 / 347 / 8 | 318 / 154 / 4 |
| Census            |             616 | 1,611 / 229 / 8 | 1,404 / 433 / 11 | 411 / 199 / 6 |
| Article challenge |              66 |    175 / 20 / 3 |     121 / 72 / 5 |   17 / 49 / 0 |

Allow a combined construction exactly when all its component singles pass. This
uses judgments as a diagnostic, unavailable to the substitution map. Compare
that prediction with each combined result, even when the remaining single
failed.

| Set               | Allowed and passed | Allowed and failed | Excluded and passed | Excluded and failed | Uncertain allowed / excluded |
| ----------------- | -----------------: | -----------------: | ------------------: | ------------------: | ---------------------------: |
| Planned draws     |              1,369 |                 39 |                  22 |                 462 |                       1 / 11 |
| Census            |              1,790 |                 42 |                  25 |                 590 |                       1 / 16 |
| Article challenge |                138 |                 63 |                   0 |                  58 |                        0 / 5 |

## Replay

After [preparing Brown](../../../corpus/README.md), run from the repository
root.

```sh
python3 -m ai.training.mobility.transfer.compose.test_run
python3 -m ai.training.mobility.transfer.compose.run
python3 -m ai.training.mobility.transfer.compose.run --prepare
python3 -m ai.training.mobility.transfer.compose.recheck
python3 -m ai.training.mobility.transfer.compose.recheck --prepare
```

The first `--prepare` command regenerates the blinded texts and `manifest.tsv`
in `tmp/mobility-compose/`. Each manifest line gives split, zero-based source
row, file and the seven IDs in order A, B, C, AB, AC, BC, ABC, with letters
assigned left to right. For ID `2a126`, read item 126 of `2a.txt`.
[Reader decisions](readers.tsv) give ID and two votes. P, F and U mean pass,
fail and uncertain. Use the [review](review.tsv) wherever the votes differ or
either vote is uncertain.

The second `--prepare` command regenerates the independent review in
`tmp/mobility-compose/check/`. [Independent decisions](panel.tsv) give ID and
two fresh votes. Where review was needed the last two columns give the
adjudicator's vote and reason. For ID `a001`, read item 1 in `check/a.txt`.
