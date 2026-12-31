# Can other articles tell us where to put the spaces?

In [the unspaced title experiment](README.md), searching for the discovered
markers inside units gave 30,951 correct spellings on 71,432 test articles. The
initial division got all the spaces right for 11,879 of those spellings. We now
keep every proposed letter fixed. These are exploratory comparisons after
inspecting the initial results.

## Independent occurrences of the whole spelling

For each guess, look for its unspaced spelling in any position in the inferred
training leads. Require a division or row boundary at both ends. Group the
occurrences by the positions of spaces **inside** the spelling. Each article
counts once per division, using the first occurrence in it. A reading has varied
surroundings when it has both at least two different left neighbors and at least
two different right neighbors across articles. Start and End count as neighbors.
The articles can share wording.

The [scanner](witness.cpp) considers only spellings that were actually proposed
on development or test. The 122,882 distinct queries limit storage. They provide
no counts. All the evidence comes from the training leads.

| Best available evidence for any division     | Guesses | Right letters | Also right spaces |
| -------------------------------------------- | ------: | ------------: | ----------------: |
| No guess                                     |   7,771 |             0 |                 0 |
| No division observed                         |  38,713 |        17,524 |             5,668 |
| At most one training article per division    |   6,927 |         5,365 |             2,029 |
| Repeated, neighbors vary on at most one side |   2,583 |         1,477 |               653 |
| Neighbors vary on both sides                 |  15,438 |         6,585 |             3,529 |

When the **initial division itself** appeared in varied surroundings, the
letters were right for 6,175 of 14,664 guesses. Of those, 3,405 (55.14%) also
had correct spaces. Without any observed division the corresponding conditional
figure was 5,668 of 17,524 (32.34%). This gives evidence about the spaces if the
spelling is already known to be right. For deciding whether the entire proposal
is trustworthy, length matters.

| Proposed letters | Agrees with varied contexts | Right letters | Also right spaces | No division observed | Right letters | Also right spaces |
| ---------------- | --------------------------: | ------------: | ----------------: | -------------------: | ------------: | ----------------: |
| 1–8              |                       5,444 |         1,418 |             1,089 |                2,408 |         1,986 |             1,361 |
| 9–12             |                       4,291 |         1,669 |               911 |                5,954 |         5,069 |             1,736 |
| 13–16            |                       2,540 |         1,431 |               712 |                6,670 |         4,710 |             1,229 |
| 17–24            |                       1,656 |         1,111 |               482 |                9,758 |         4,585 |             1,069 |
| 25 or more       |                         733 |           546 |               211 |               13,923 |         1,174 |               273 |

For nine to twelve letters, a larger fraction of the proposals **without** a
witness were right in full. For seventeen to twenty-four letters the ordering
reversed. These are different sets of guesses. An accidental short prefix can
have abundant evidence and still be the wrong name.

## Change only the divisions

- Run the [word divider](../wordspaces/stream.md) on just the guessed spelling
  between Start and End. Try both the original counts and the spread recounts.
- Copy the division observed in the largest number of training articles. Keep
  the initial reading if tied, then use alphabetical order. Try requiring varied
  surroundings before considering a reading. With no witness keep the initial
  reading.
- Look for [repeated beginnings and endings](ends.py) among training names cut
  using the same four strings. Consider splitting a proposal into two parts of
  two to sixteen letters each. Count the distinct other letters following this
  beginning, and those preceding this ending. Excluding the query's own neighbor
  prevents another copy of the same name from helping. Maximize the smaller
  count, then the sum, then take the earliest break. Accept this single break if
  each count reaches three, or separately eight. Otherwise preserve the old
  divisions.
- As a case-assisted control, insert a space before every uppercase letter
  except the first letter of the interval. Only this control sees the original
  case.

All numbers below require the entire title with correct spaces. Test gains and
losses compare each answer to the initial division. New spellings are the 29,593
test titles absent even as unspaced substrings in training.

| Division                            | Dev /71,624 | Test /71,432 | Gained |  Lost | New spellings |
| ----------------------------------- | ----------: | -----------: | -----: | ----: | ------------: |
| Initial                             |      12,003 |       11,879 |      — |     — |         3,613 |
| Divide in isolation                 |      11,467 |       11,402 |    369 |   846 |         3,461 |
| In isolation with spread recounts   |      12,267 |       12,263 |  2,921 | 2,537 |         3,862 |
| Most articles                       |      11,948 |       11,815 |    326 |   390 |         3,613 |
| Require varied surroundings         |      11,989 |       11,853 |    168 |   194 |         3,613 |
| Two parts, at least three neighbors |      10,455 |       10,421 |  4,612 | 6,070 |         3,976 |
| Two parts, at least eight neighbors |      10,633 |       10,609 |  2,850 | 4,120 |         3,868 |
| Varied, then eight, then isolation  |      11,200 |       11,149 |  2,533 | 3,263 |         3,760 |
| Use capitals inside the interval    |      21,240 |       21,410 | 12,322 | 2,791 |         7,611 |

Copying the most frequent division changed 2,217 answers. It fixed 326, broke
390 and left 1,501 wrong. Requiring varied neighbors reduced the changes to
1,254. The two-part rule at three gained on novel titles but lost overall. Among
multiple-word titles it rose from 7,247 to 9,724. Among one-word titles it fell
from 4,632 to 697. We do not know the true number of words when choosing an
answer.

- `Arkansas gubernatorialelection` appeared in 74 training rows with the same
  preceding unit. Seven gave `Arkansas gubernatorial election` with different
  neighbors on both sides. Requiring variety restored the missing space.
- `Bernardis` became `Bernard is` on the strength of 22 articles. One contained
  `cape bernard is located`. A division can make sense there and break the
  surname here.
- The repeated beginnings and endings restored `acaena lucida` from
  `acaenalucida` but divided `alexander pilis` into `alexanderp ilis`. Both
  spellings were new.

## Reproduce

First run the [main study and spread comparison](README.md#reproduce). These
follow-up programs use the same scratch directory. The first three read proposed
names, training observations and projected letter streams. Only the comparison
uses the page-title references.

```sh
python3 -m ai.training.unspaced_titles.witness
python3 -m ai.training.unspaced_titles.ends
python3 -m ai.training.unspaced_titles.restore dev test
python3 -m ai.training.unspaced_titles.compare dev
python3 -m ai.training.unspaced_titles.compare test
```

In `forms.tsv` each reading has its article count and the zero-based indices of
its first witness, first changed left neighbor and first changed right neighbor.
A missing neighbor change has index −1. The first varied witnesses for the
correctly divided election name were rows 416,775 and 4,894,341. For
`bernard is` they were rows 379,779 and 410,500.
