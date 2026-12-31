# How a word link found another word link

This is a **post-study explanation** of the frozen
[recursive comparison](findings.md). It illustrates a mechanism and its failure
modes. We selected this case after seeing results. It supplies no independent
estimate of how often the mechanism works.

The comparison uses the stricter `edge` rule. A pair of different words must
have equal distance from the preceding or following origin in at least two
recovered training pairs. They must also be unique best partners of each other.
The first such set has 1,057 links. Admitting these as origins and discovering
the training pairs again gives `again`, with another 247 links.

## Why were more training pairs found?

We checked each true pair's ordered path against the two-uncommon-origins
requirement, using the text of that one pair for evaluation. All 22,875
addresses are known to this [audit](audit_training.py). The training runs
themselves had separate lists of words with no addresses.

| Training round | True pairs eligible | True pairs recovered | New recoveries | New recoveries previously ineligible |
| -------------- | ------------------: | -------------------: | -------------: | -----------------------------------: |
| Literal        |              16,324 |               14,472 |              — |                                    — |
| With `edge`    |              18,754 |               16,889 |          2,620 |                                2,111 |
| With `again`   |              18,923 |               17,039 |            220 |                                  142 |

Of the 2,620 newly found in the second round, 1,957 shared fewer than two
uncommon spellings **anywhere** in the original two passages. The first round
could never have admitted them. Of the 203 lost, only 19 failed eligibility in
the new round. Most lost despite remaining eligible.
[The counts](tables/eligibility.tsv) separate these two effects.

## A specific path through three books

First identify any held-out question where `again` alone reaches unique first
among `edge` and the controls that choose more partners on the same training
rows (`unused` and `divide`). There are **four**. The opposite change, a loss
where all three originally succeeded, also occurs four times.
[All eight cases](tables/changes.tsv) are preserved. We chose Job 12:4 (`1616`)
for a closer look because it gained a partner with different spelling, and the
extra training evidence was particularly easy to follow.

All words below are tokenized from
[Hooke's Bible in Basic English and Young's Literal Translation](../../corpus/editions/README.md).
Addresses are supplied retrospectively.

1. The first pass finds `true` → `truth` from 16 qualifying training pairs,
   `tongues` → `tongue` from two and `say` → `speak` from 66. For instance,
   Psalm 68:23 aligns `the [tongues] of` with `the [tongue] of`.
2. Jeremiah 9:5 has **no shared uncommon spelling** across the two renderings.
   The first pass actually puts the BBE passage with Deuteronomy 19:4. In the
   second pass, `true` → `truth` and `tongues` → `tongue` give two uncommon
   origins. The pair can enter the competition. `say` → `speak` increases the
   score further.
3. In the new alignment, `neighbour` and `friend` both follow `his`. Jeremiah
   9:4 had already supplied one such observation. Now there are two, sufficient
   to propose `neighbour` → `friend`. They come from adjacent passages, so the
   evidence can reflect one passage formula. Neither adjacency nor the reference
   numbers are visible to the learner.
4. In Job 12:4 the words `to his neighbour` can now align to `to his friend`.
   None of the three BBE words from step one occurs in the question. With all
   4,480 candidate texts, literal order puts the answer 81st, `edge` places it
   second and `again` places it first. Adding the single new link to `edge`
   makes the answer first. Removing the link from `again` leaves it third.
   [Adding it to literal order alone](tables/single.tsv) gives fifth.

## Test each step by removing it

We [reran](audit_chain.cpp) the complete second pass with just one link removed
from the original 1,057. All unrelated links could still change in response to
the new row pairs. We checked the untouched replay byte for byte. The table
gives the match to Jeremiah 9:5 before the common factor of two. Deuteronomy
19:4 scored 27/302 throughout.

| Link removed         | Jeremiah eligible | Jeremiah score | Learns `neighbour` → `friend` | Job rank |
| -------------------- | ----------------- | -------------: | ----------------------------- | -------: |
| None                 | Yes               |         34/326 | Yes                           |        1 |
| `true` → `truth`     | No                |         30/326 | No                            |        3 |
| `tongues` → `tongue` | No                |         25/326 | No                            |        3 |
| `say` → `speak`      | Yes               |         29/326 | No                            |        3 |
| `looking` → `looked` | Yes               |         34/326 | Yes                           |        1 |
| `clouds` → `cloud`   | Yes               |         34/326 | Yes                           |        1 |
| `family` → `house`   | Yes               |         34/326 | Yes                           |        1 |

The three later omissions are controls. For each earlier link use the same
number of supporting pairs and the closest sum of exposures among links whose
BBE word is absent from both Jeremiah questions and the Job question. We added
these controls after inspecting the first three interventions. Restoring just
`neighbour` → `friend` after each intervention restores first place in Job.

The score 30/326 would beat the rival but cannot compete without two uncommon
origins. The score 29/326 is eligible and falls just short of 27/302. In those
three omissions Deuteronomy again wins the training pair.
[The recomputation](tables/chain.tsv) shows both roles of an origin. This route
is one explanation of a success. The whole-row rule also solves Job 12:4 without
this particular chain.

## How typical is this example?

We tested **every** one of the 247 additions twice. Add it alone to `edge`, or
add it last to all the others. Each time we compare the same candidates before
and after allowing that link. In 16,942 combinations of BBE question and new
link, the first word occurs in the question. The remaining combinations cannot
change. Of 247 links, 229 have a first word appearing in some question.

| Order of adding the link | Distinct links gaining unique hits | Distinct links losing unique hits | Links doing both | Gains across question and link pairs | Losses across question and link pairs |
| ------------------------ | ---------------------------------: | --------------------------------: | ---------------: | -----------------------------------: | ------------------------------------: |
| Alone                    |                                 21 |                                15 |                6 |                                   31 |                                    20 |
| Last                     |                                 17 |                                18 |                8 |                                   26 |                                    28 |

Counting question and link pairs allows the same question to occur more than
once. The effects need not add. The entire change together gives 24 new unique
hits and 19 losses. See [all links](tables/margins.tsv) and
[affected questions](tables/affected.tsv).

For example, `dropping` → `drop` rescues Job 36:28 (`2225`), jumping from 1,084
candidates ahead to unique first. The same permission costs Job 15:33 (`1720`).
A use in Amos 7:16 outcompetes the actual answer when `dropping` can match
`drop`. Both changes persist whether the link is added alone or last.

The [reproduction guide](reproduce.md) includes the interventions and the
independent replay of all 105 changes across the two comparisons.
