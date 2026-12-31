# Can the writer use a name it has never seen?

In the [Jamaica example](../README.md) the writer constructed the new spelling
`ICAJ`. Had it seen the longer name? Yes. We found
`Institute of Chartered Accountants of Jamaica` twice in training. The
[first occurrence](https://en.wikipedia.org/?curid=32272821) began paragraph
70,355,422. Neither mention led into a parenthesis.

Let **w** be a short spelling and **L** the span of visible words supplying its
initials, including skipped positions. We look for cases where **both** were
absent from training. We count an occurrence of either anywhere in the 3.56
billion training tokens, even in another case or with a different meaning.

- Working backward from the actual answer, we found **158** such openings on
  test. Revised got **46** exact pairs. A simple rule taking successive capital
  initials and skipping marked words got **42**.
- Working forward from every opening, Revised **tried 1,994 times** to write a
  pair with both forms absent. Those 46 successes amount to **2.31%**. Prefer,
  which checks the last word too, kept **40 successes in 526 attempts** (7.60%).

The two counts answer different questions. Many openings that look like a
possible definition continue with something else. A correct spelling can also
come from the wrong words. Nothing here requires the writer to know what the
organization or object is.

## Start with the author's words

On **25,699** of 406,365 test openings the author supplied a token of two
through seven ASCII capitals followed by `)`. We tried to identify an L for each
one. The rows below partition those 25,699 cases. The scored outputs were
already fixed. Every score counts exact pairs including case.

| First missing evidence in training |  Cases | Literal |   Skip |  Equal | Revised | Prefer |
| ---------------------------------- | -----: | ------: | -----: | -----: | ------: | -----: |
| Could not identify an L            | 10,301 |   4,134 |  4,007 |  4,007 |   4,007 |  4,032 |
| L absent                           |  1,454 |      78 |    495 |    593 |     628 |    536 |
| L found, `L (` absent              |  1,149 |      31 |    354 |    437 |     463 |    382 |
| `L (` found, `L ( w )` absent      |    532 |       6 |    115 |    136 |     141 |    112 |
| Entire `L ( w )` found             | 12,263 |  10,034 | 10,445 | 10,650 |  10,688 | 10,616 |

[Literal](../README.md) uses previously observed continuations. Revised chooses
between Literal and initials by comparing how often each choice was supported in
its own column. **Skip** and **Equal** use the very same opportunities as
Revised. Skip takes successive initial capitals, allowing marked words to
intervene. Equal uses the Simple positions learned from initial case alone. Both
retain Literal when they cannot form a spelling. Simple, allowed to choose its
own opportunities, got 520 where L was absent.

Of the 1,454 openings with L absent, **1,296** had a familiar w. They account
for 129 of the 133 additional matches Revised got over Skip. On the other 158,
there were eight gains and four losses. The two tied in
[development](development.md). The following comparisons count changes in exact
matches. The page columns count net effects on pages containing a case.

| Evidence       | Revised compared with | Gains | Losses |  Net | Pages better / tied / worse |
| -------------- | --------------------- | ----: | -----: | ---: | --------------------------: |
| L absent       | Literal               |   553 |      3 | +550 |               440 / 528 / 3 |
| L absent       | Skip                  |   146 |     13 | +133 |              128 / 833 / 10 |
| L absent       | Equal                 |    45 |     10 |  +35 |                36 / 926 / 9 |
| L and w absent | Literal               |    46 |      0 |  +46 |                 45 / 84 / 0 |
| L and w absent | Skip                  |     8 |      4 |   +4 |                 8 / 118 / 3 |
| L and w absent | Equal                 |     8 |      0 |   +8 |                 8 / 121 / 0 |

For Prefer against Literal on L absent there were 461 gains and three losses,
with 364 pages better, 604 tied and three worse. On the jointly absent cases all
40 gains came without a loss, across 39 pages.

Keeping just the first example per distinct folded (L, w) when L was absent
leaves 1,397 cases. Revised got 601, Skip 474 and Equal 566. Excluding
paragraphs repeated in full or sharing a run of at least 32 tokens
[with training](../../corpus/articles/overlap.py) instead leaves 1,448, with
625, 493 and 591 respectively. Among the 158 where both forms were absent, 148
passed this screen and also had no earlier w on the same page. Revised got 45,
Skip 41, Equal 37 and Prefer 39 on these.

### Taking a single position or supplying the form

These are separate decisions. The one-position writer chooses its own occasions
for initials. With the form supplied, a short spelling is required.

| Evidence                      | Cases | Next Literal | Next Skip | Next Revised | Next Prefer | Given Skip | Given Revised |
| ----------------------------- | ----: | -----------: | --------: | -----------: | ----------: | ---------: | ------------: |
| L absent                      | 1,454 |           79 |       477 |          602 |         507 |        836 |         1,071 |
| L absent, w familiar          | 1,296 |           79 |       437 |          557 |         468 |        730 |           970 |
| L and w absent                |   158 |            0 |        40 |           45 |          39 |        106 |           101 |
| w absent, including unaligned |   456 |            0 |        68 |           76 |          65 |        182 |           179 |

Of the 456 absent short spellings, 202 could not be aligned and 96 had an L that
occurred in training. Revised got zero exact pairs on the former and 31 on the
latter. Its other 46 came from the 158 jointly absent cases.

Given the form, Skip did slightly better on the jointly absent cases. The
improvement in open writing can depend on which occasions the writer chooses and
what Literal would have said there.

### Case and repetition

With case preserved, L was absent on 1,633 occasions and both forms were absent
on 196. Folding case reduced these to 1,454 and 158. It also showed that the
short spelling was familiar on 102 more occasions and the entire combination on
206 more. Of the latter, Literal got 44 pairs and Revised 91.

| Training occurrences of `L ( w )` after folding | Cases | Literal | Revised | Prefer |
| ----------------------------------------------- | ----: | ------: | ------: | -----: |
| One                                             | 1,011 |     205 |     499 |    453 |
| Two through nine                                | 2,569 |   1,932 |   2,090 |  2,072 |
| Ten or more                                     | 8,683 |   7,897 |   8,099 |  8,091 |

Many repeated combinations were already easy for Literal. These counts measure
exposure, including accidental matches and repeated use on one page.

## Start with the writer's proposals

Now identify L using the positions the writer itself selected. Count each
occasion on which it elected to supply initials, even in agreement with Literal.
Include every miss. The rows within each writer are nested. The controls are
scored on that writer's own occasions.

| Writer  | Evidence about proposal | Attempts | Literal |  Skip | Equal | Projected | Exact fraction |
| ------- | ----------------------- | -------: | ------: | ----: | ----: | --------: | -------------: |
| Revised | All                     |   24,089 |   1,075 | 1,767 | 2,082 |     2,186 |          9.07% |
| Revised | L absent                |   12,297 |     192 |   485 |   529 |       560 |          4.55% |
| Revised | L and w absent          |    1,994 |      11 |    40 |    41 |        46 |          2.31% |
| Prefer  | All                     |    8,107 |     655 | 1,483 | 1,805 |     1,889 |         23.30% |
| Prefer  | L absent                |    2,893 |      22 |   365 |   441 |       466 |         16.11% |
| Prefer  | L and w absent          |      526 |       3 |    33 |    35 |        40 |          7.60% |

Only 172 of Revised's 1,994 jointly unseen proposals actually preceded a short
form and a close. For Prefer this was 134 of 526. Literal can score here by
predicting a different token or pair altogether. On one position, Revised got 45
of 1,346 jointly unseen attempts against 30 for Literal. Prefer got 39 of 438
against seven.

For 2,150 of Revised's 2,186 correct pairs the proposed L agreed with the
backward alignment. All 560 with L absent agreed.
[Development examples](development.md) illustrate how identical letters can come
from different words. A [separate exploratory comparison](exception.md) asks
whether to keep Literal when training contained the opening but never the
proposed definition.

## How the evidence was counted

The [paper](../../../symbols.md) allows an interval of words to be a Collection.
A position within each chosen word supplies a letter. Here L is an unbroken
interval of visible tokens immediately before `(`, including any interior words
whose letters were omitted. We call w the short spelling. The relations between
words and letters are proposals. Uppercase tokens in parentheses include
unrelated abbreviations and codes.

Two choices of L matter.

- **Working backward from the answer,** align the last letter of w with the
  first letter of the word at −1. Take the nearest eligible earlier word for
  each preceding letter in turn, looking back at most ten tokens. This gives the
  shortest possible L. At each step the word chosen is at least as far right as
  that step in any valid alignment. The remaining letters therefore have at
  least the same earlier positions available. If this shortest suffix is absent
  in training, any longer possible L must also be absent, since every one of
  them contains that suffix.
- **Working forward from the opening,** use the actual selection of letter
  positions made by the [writer](../write.py). This can start earlier than the
  shortest possible L for the emitted spelling. We [reconstruct](tally.py) the
  choice from a column describing up to eight visible positions, apply it to the
  preceding words and require it to give the saved spelling exactly. We use each
  writer's own occasions for this second comparison. A choice in agreement with
  Literal still counts as an occasion.

We searched for each of w, L, `L (` and `L ( w )` across **all** training
paragraphs within the 2023 article split, excluding title metadata. Each query
has to match entire tokens in order, within a single paragraph. Count
overlapping occurrences. The [index search](tally.py) folds case and opens one
of the four training parts at a time. For more than three positions it starts
with the least frequent triple inside the query and checks the other tokens on
the same occurrence. The [independent text search](count.cpp) preserves case. A
rare token helps it find candidate positions. Neither search requires the
training author to have used a name or intended a definition.

The [audit](audit.py) compares the queries with their first occurrences in the
original paragraphs, tabulates the literal uppercase single words against the
background inventory and recomputes counts of `L (` and `L ( w )` in both case
conventions from all 40,287,470 previously recorded training openings. For
single folded tokens we retain the frequency alone. All other positive counts
come with zero-based paragraph and token numbers. The checks passed on 91,458
development and 93,444 test locations. The second count verified 61,625 distinct
development and 62,156 test prefixes and pairs.

## Reproduction

Prepare the [four full article indices](../../corpus/articles/README.md) and the
[parent study's training and evaluation files](../README.md). The counting pass
needs C++20 and used under 8 GiB of resident memory. Run from the repository
root. We fixed the diagnostic [plan](plan.md) and programs before inspecting
test results here. The [later comparison](intention.md) was specified after
seeing the parent study's aggregate test scores.

```sh
python3 -m unittest ai/training/initials/provenance/test_*.py
sha256sum -c ai/training/initials/inputs.sha256
sha256sum -c ai/training/initials/provenance/before.sha256
sha256sum -c ai/training/initials/provenance/after.sha256
for split in dev test
do
    python3 -m ai.training.initials.provenance.tally --split "$split"
    python3 -m ai.training.initials.provenance.audit --split "$split"
    python3 -m ai.training.initials.provenance.score --split "$split" > "tmp/symbols/initial-method/$split.report"
    python3 -m ai.training.initials.provenance.issued --split "$split" > "tmp/symbols/initial-method/$split.issued"
    python3 -m ai.training.initials.provenance.exception --split "$split" > "tmp/symbols/initial-method/$split.exception"
done
sha256sum -c ai/training/initials/provenance/results.sha256
```

In `tmp/symbols/initial-method/` each `.keys` line contains the chosen token's
position within the query and the query itself. The same row of `.folded` and
`.exact` gives the occurrence count, paragraph and token position. A negative
location indicates no saved witness. Use the [target tables](score.py) in
`.report` and [proposal tables](issued.py) in `.issued`. The latter use `pair`
and `z` for Revised at two and one positions respectively, and append `.prefer`
for the subset used by Prefer. The `whole` column checks agreement on both w and
the extent of L. This does not establish which Meaning was intended.
