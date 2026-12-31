# When should the next name change?

| Beginning                                      | First answer |
| ---------------------------------------------- | ------------ |
| Edgar Allan Poe was born in the city of        | Boston       |
| The city in which Edgar Allan Poe was born was | Boston       |
| Edgar Allan Poe died in the city of            | Baltimore    |
| The city in which Edgar Allan Poe died was     | Baltimore    |

The [earlier study](../names/README.md) often found the right article, then lost
the answer when the question changed wording. We tried changing the origin.
After finding Poe, we can read the introductions for the _proposed_ cities, and
look for Poe and the cities in other articles. The proposed city can occupy a
position in each of these Collections, even when we have never seen the entire
prompt.

The result above is one of **only two complete successes in 120 subjects**. The
other was Myanmar. Asking for the same fact twice went much better. On the
[2026 source](../corpus/README.md) the old method answered both versions of 3
out of 240 requests correctly. The new one did so 71 times. Yet just 17 of 240
changes of the requested fact gave two correct, different answers.

We followed that failure in three directions.

- [Learn a description from a position](descriptions/README.md). An answer
  becomes available when `was shot by` suggests `cinematographer`.
- [Learn the direction of a relationship](ordering/README.md). One change of
  neighbors between introductions distinguished the predecessor from the
  successor, even though the program never read a number as a number.
- [Change one Mass in natural text](contrasts/README.md). Test thousands of
  unrepeated pairs of placements, supplying the same two names for each side.

Finally we [tried choosing between the two readings](selection/README.md) on the
same 1,000 factual beginnings. The exploratory rule raised exact hits from 451
to 509. Which groups got which method explains nearly all of this. Requiring
agreement on the subject article in a further check gave 541. The comparison
includes a command for trying new prompts with an explanation of each proposal.

## What did we test?

The [development set](../names/questions.tsv) had two phrasings each for 160
subjects. We tried choices of spelling comparison, length, order, and what
counts to combine before writing down a [test plan](plan.md). On these 320
starts the earlier rule got 59 of the first phrasing and 15 of the second,
including nine successful pairs. The new rule got 81 and 83, including 70 pairs.
All of these results informed development.

For the new test we specified the wording and the subject families. Four agents
independently selected 30 subjects apiece, checking the references on sites
other than Wikipedia. The 120 [answer rows](answers.tsv) give family, subject,
two distinct answers and two sources per subject. There are 155 distinct URLs on
75 hosts. Consecutive blocks of four [prompts](prompts.tsv) ask about the first
answer twice, then the second twice. There are no repeats of a development
subject or prompt. Eleven of 209 distinct answer strings occur as development
answers. Two subject-answer pairs appear in the earlier
[atlas](../subjects/atlas.tsv), 10 in the [country list](../facts/probes.tsv)
and 16 in the [states](../facts/states.tsv). No list of pairs goes into the
method.

Predict each continuation separately. We withheld the subject boundaries, other
phrasings, topics, sources and answers from the predictor. We recorded
[digests](protocol.sha256) for the decisions and alternatives on both snapshots,
including the [earlier rule](../names/run.py), before reading the new keys.
Score a complete name by exact match after tokenization and case folding. This
penalizes aliases, missing accents, middle initials and other variants. For
instance, the short-title inventory cannot produce `Washington, D.C.` with
punctuation. We kept all subjects. A correct short string also need not identify
the right person or place.

The test is clustered by template and subject. Its 480 completions are not 480
independent samples of English. The four tasks have different levels of
difficulty and evidence. Our prespecified primary test was the number of
subjects answering all four correctly on Structured. The older source overlaps
with it and provides a check of sensitivity to the text.

## Read a proposed answer as another origin

These are experimental choices based on
[Similarity from Symbols](../../symbols.md), which describes alignment on Mass,
Collections, direction and changes of origin. The headings are supplied by the
corpus. We have no list of places, people, relationships or grammatical roles
for the program. We treat words describing an answer near the start of its
article as evidence of its possible Meaning. A spelling or position alone cannot
decide its Meaning.

1. Find a subject title as in [the subject study](../subjects/README.md). From
   the remaining prompt take up to four least frequent known alphanumeric
   Masses, each occurring at most once per thousand corpus positions. Two
   spellings match if identical or if their first `max(4, n - 2)` letters agree,
   where `n` is the shorter length and must be at least four. This lets
   `director` match `directed`. It can also conflate unrelated words.
2. From the first 160 positions of the subject's introduction take the earlier
   eligible title Collections, keeping only maximal intervals at each place. A
   short title has one to four alphanumeric words. It starts with a capital here
   and contains at least one word that is usually capitalized at interior
   positions.
3. Look up the same subject in the training introductions. Up to 24 positions on
   either side, stopping at `.`, `!` or `?`, collect maximal short titles with
   usually capitalized beginnings and ends. Skip the selected subject row and
   each candidate's own assigned row for that candidate. Count distinct
   remaining rows. For more than 8,192 occurrences sample evenly in index order.
   Retain the 24 most frequent titles and the 24 most often placed within five
   positions of a prompt origin. Pool them with step 2. Omit visible prompt
   titles throughout.
4. For each candidate, count distinct prompt origins in the first 20 positions
   of its own introduction. Add the number of distinct origins within five
   positions of its eligible occurrences in step 2. Use the nearest edge of a
   whole name to measure distance. Add one for each of the following.
   - The subject title occurs within the candidate's first 160 positions.
   - At least three consecutive final prompt Masses precede the entire name
     somewhere in training.
   - At least two other rows in step 3 place both names within five positions of
     the _same occurrence_ of a prompt origin outside those names.
5. Choose the highest total. Break ties by the last row count, all joint
   mentions in step 3, length of the witnessed ending up to six, closest local
   prompt origin, earliest eligible occurrence and finally alphabetic order.
   Thirteen of 480 decisions required alphabetic order. Sharing credit over
   those ties gives 163 instead of 162.

For Poe, row 6,955,174 places Boston two positions after `born`. Boston and
Baltimore both have `city` near the start of their own introductions. When asked
about death, the method actually breaks a tie by the number of outside rows
mentioning each city with Poe, eleven for Baltimore and four for Boston. It has
much better evidence for the birthplace. For Herbert Hoover, all four
completions were Charles Curtis. The word `president` occurred near both men in
other articles, evidence that also fits the vice president.

## Results

A successful pair means both phrasings of the same request are right. A
successful switch means both requests in the same phrasing are right. The last
column requires both.

| 2026 Structured                                        | Exact /480 | Pairs /240 | Switches /240 | All four /120 |
| ------------------------------------------------------ | ---------: | ---------: | ------------: | ------------: |
| Earlier name completion                                |         48 |          3 |             3 |             0 |
| First eligible local name                              |         10 |          5 |             0 |             0 |
| Most joint mentions                                    |         20 |         10 |             0 |             0 |
| Count outside rows placing both close to one origin    |         75 |         33 |             7 |             2 |
| Local names and final prompt positions                 |         36 |          2 |             0 |             0 |
| Local names and both introductions plus ending         |        123 |         50 |            17 |             3 |
| **Joint rule**                                         |    **162** |     **71** |        **17** |         **2** |
| Omit candidate introduction                            |        126 |         50 |            20 |             4 |
| Rotate candidate introductions by half the sorted list |         79 |         18 |            10 |             1 |
| Omit nearby origins in subject introduction            |        140 |         56 |            14 |             4 |
| Omit ending evidence                                   |        158 |         72 |            17 |             2 |
| Omit outside votes after nomination                    |        148 |         55 |            18 |             2 |
| Exact spellings in the two introductions               |        149 |         59 |            16 |             2 |
| Outside votes for name after nearby origin             |        180 |         77 |            24 |             3 |
| Outside votes for name before nearby origin            |        139 |         57 |            16 |             2 |
| 2023 earlier completion                                |         26 |          2 |             1 |             0 |
| 2023 joint rule                                        |         87 |         35 |            15 |             5 |

The joint rule gained 125 exact answers over the earlier completion and lost 11.
It repeated the same name on 165/240 changes of phrasing and 137/240 changes of
request. The two direction checks require only the candidate close to the
origin, relaxing the constraint on the subject equally in both. Their ranking
reversed in 2023 with 79 and 90 hits respectively. These secondary comparisons
offer many chances to find an apparent improvement.

| 2026 group                          | First request, two phrasings /30 each | Second request /30 each | Repeated name after changed request /60 | All four /30 |
| ----------------------------------- | ------------------------------------: | ----------------------: | --------------------------------------: | -----------: |
| Birth and death cities              |                                 10, 9 |                    6, 4 |                                      39 |            1 |
| Predecessor and successor in office |                                  4, 4 |                    4, 3 |                                      60 |            0 |
| Director and cinematographer        |                                24, 24 |                    0, 2 |                                       9 |            0 |
| Capital and largest city            |                                17, 14 |                  18, 19 |                                      29 |            1 |

All 120 blocks use the same selected article throughout. In 112 the selected
title is exactly the intended subject, which can still be ambiguous. In 460
prompts the intended answer is a short heading, in 182 it occurs within the
first 160 positions of the selected article and in 176 it is eligible there.
Other articles raise the number of eligible answers to 310. Of 162 hits, 38
require candidates from outside the first list. Two full prompt-plus-answer
strings occurred in training. One of them was answered correctly. The answer had
followed the final three Masses somewhere in training on 53 hits.

## Does the wording actually decide?

As a further diagnostic after opening the keys, keep only candidates present in
**all four lists** for each subject. Keep all 120 subjects. Exchange one part of
the evidence with the corresponding question about the other relationship. For
instance, use placements from the death question with the ending from the birth
question. The same origins may occur in both questions.

| Fixed candidate lists        | Exact /480 | Other request's answer /480 | Correct switches /240 |
| ---------------------------- | ---------: | --------------------------: | --------------------: |
| Joint                        |        158 |                          66 |                    18 |
| Use the other ending         |        157 |                          72 |                    18 |
| Use the other prompt origins |         72 |                         157 |                     0 |
| Remove those origins         |         50 |                          47 |                     1 |

There is evidence that matching the requested origins chooses a different
answer. The available names also make a big difference. Only 46 subjects have
both intended answers available on all four starts. The unrestricted joint rule
succeeded throughout on two of these. Even given **only the two correct names to
choose between** on these same subjects, it got all four right on seven. This
last test supplies the references as alternatives and measures a different
ability from continuation.

## Reproduce

Prepare the [two Wikipedia training sources](../corpus/README.md), their
[position indexes](../completion/README.md) and the
[interior capitalization counts](../subjects/README.md#reproduce). Run from the
repository root with Python 3.12 or newer.

```sh
python3 -m unittest ai.training.phrasing.test_run
python3 -m ai.training.phrasing.run --ask 'Edgar Allan Poe was born in the city of' 'Edgar Allan Poe died in the city of'
python3 -m ai.training.phrasing.data structured dev
python3 -m ai.training.phrasing.run --panel dev
python3 -m ai.training.phrasing.score --panel dev
python3 -m ai.training.phrasing.audit --panel dev
for source in structured encyclopedia
do
  python3 -m ai.training.phrasing.data "$source" test
  python3 -m ai.training.phrasing.run --source "$source"
  python3 -m ai.training.phrasing.score --source "$source"
  python3 -m ai.training.phrasing.audit --source "$source"
  python3 -m ai.training.phrasing.compare --source "$source"
done
sha256sum -c ai/training/phrasing/protocol.sha256
```
