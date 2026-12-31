# How much of each name was already in training?

We inspected these development articles while choosing the checks in the
[plan](plan.md). The [main experiment](../README.md) compares all openings. Here
we first ask what was available in training when the actual next two positions
contained a short form and a closing mark.

## Two new names

Take the opening ending in `the Prison Officers Vocational Branch (`
([Corrections Association of New Zealand](https://en.wikipedia.org/?curid=5234708),
paragraph row 50,952). The training text contained neither this four-word name
nor the separate spelling `POVB`, even after folding case.

- Literal aligned on `Branch (` and proposed `United States`, seen 93 times in
  3,490 such positions.
- Revised had a pattern of eight earlier positions. Of its 40,234 occurrences,
  20,222 had a short spelling built by taking the initials of the last four
  words. This won the comparison of proportions. Revised and Prefer both wrote
  `POVB )`, the author's exact wording. Taking consecutive capital initials
  worked here too.

Now use `the Air Force Mission Support System (`
([FalconView](https://en.wikipedia.org/?curid=5096577), row 45,270). Both the
five-word name and `AFMSS` were also absent. Taking five successive initials
would give the right spelling. That pattern had 631 witnesses out of 2,209. But
`MSS )` followed `Mission Support System (` in two out of four observations. The
larger proportion won, giving the wrong answer. The given-form task, in which a
short spelling is required, recovered `AFMSS`.

## The first point where evidence ran out

Of 400,530 openings, 27,113 actually had two through seven capital letters as
one token followed by `)`. The writer made its open proposals before seeing
either token. We used the reference only afterwards to infer an interval L for
each short spelling w. It can be an accidental match.

These rows partition those 27,113 opportunities. The first two columns of scores
concern spelling **given the form**. The final four count exact two-position
**open** continuations on the very same openings. Skip takes successive
capitals, jumping over the marked omissions when possible, on Revised's chosen
occasions. Prefer puts an additional requirement on the last word. These are
occurrence counts. We fold case to check the training evidence and require exact
case when scoring.

| Evidence                        |  Cases | Given Skip | Given Revised | Open Literal | Open Skip | Open Revised | Open Prefer |
| ------------------------------- | -----: | ---------: | ------------: | -----------: | --------: | -----------: | ----------: |
| No L can be aligned to w        | 12,274 |          0 |             0 |        3,816 |     3,708 |        3,705 |       3,721 |
| L absent                        |  1,474 |        772 |         1,002 |           99 |       478 |          600 |         518 |
| L present, `L (` absent         |  1,036 |        623 |           858 |           37 |       341 |          442 |         357 |
| `L (` present, `L ( w )` absent |    444 |        252 |           345 |            4 |        82 |           99 |          82 |
| `L ( w )` present               | 11,885 |      6,664 |        10,071 |        9,514 |     9,937 |       10,209 |      10,136 |

Among the 1,474 instances with L absent, the 1,320 with w familiar accounted for
the entire 122-hit advantage of open Revised over Skip. On the **154** where
both were absent, the two tied at **45**, each succeeding seven times where the
other failed. Prefer got 43 and Literal zero. Given the form, Skip got 115 and
Revised 106. On the separate next-token decision open Revised got 44, Skip 43
and Literal zero. A single choice of the next two positions can start with a
different token from the one-position choice.

Ignoring case changed 1,668 absent long forms to 1,474. It also revealed 283
entire `L ( w )` combinations which the literal case check missed. The repeated
combinations varied greatly in frequency. With one training occurrence of the
complete combination, Literal got 180 and Revised 494 out of 1,057. With two
through nine, they got 1,847 and 2,003 of 2,500. With ten or more, they got
7,487 and 7,712 of 8,328. Many positions also share a page or a name.

## The same spelling can come from different positions

In [Applied Mathematics Panel](https://en.wikipedia.org/?curid=4078986) (row
3,473) the opening ends in `Office of Scientific Research and Development (`.
Literal proposed `R &`, the winner after `Research and Development (` at 66
of 470. The frequently observed selection `101101` gave 2,443 of 10,597. This
produced `OSRD )`, which the author wrote. The writer took the O from `Office`.
The backward search given `OSRD` takes it from the closer `of`. Of the 2,082
exact two-position decisions where Revised used initials, 43 had a different
starting point under this backward check. The token score cannot resolve the
ambiguity.

Use the following commands after the [shared setup](README.md#reproduction) to
see the exact training counts. Examples use tokenized text from
[Wikipedia contributors](../../corpus/README.md).

```sh
python3 -m ai.training.initials.provenance.score --examples 8
python3 -m ai.training.initials.write \
  --prompt 'member of the NZCTU but aligned with the Prison Officers Vocational Branch (' \
  --prompt 'the Portable Flight Planning Software into the Air Force Mission Support System (' \
  --prompt 'Committee ( NDRC ) within the Office of Scientific Research and Development ('
```

## What did the writer think it could write?

Now take the interval L from the proposed positions. Count every occasion the
writer chose to project the next two positions, even if Literal would have
produced the same answer. We can check the proposed forms before seeing the
author's words. We use those words to decide which proposals were correct.

| Writer  | Evidence about the proposal | Occasions | Literal |  Skip | Simple positions | Projected |
| ------- | --------------------------- | --------: | ------: | ----: | ---------------: | --------: |
| Revised | All                         |    24,333 |   1,023 | 1,653 |            2,003 |     2,082 |
| Revised | L absent                    |    12,190 |     175 |   420 |              489 |       510 |
| Revised | L and w absent              |     1,939 |      26 |    40 |               40 |        45 |
| Prefer  | All                         |     8,222 |     598 | 1,398 |            1,730 |     1,799 |
| Prefer  | L absent                    |     2,820 |      33 |   334 |              406 |       426 |
| Prefer  | L and w absent              |       484 |       5 |    37 |               37 |        43 |

Prefer retained 43 of 45 successes where neither spelling had appeared, while
proposing 484 such pairs instead of 1,939. The proportion correct rose from
2.32% to 8.88%. The preceding table, selected for actual short forms, cannot
tell us how many unsuccessful proposals were made.

There was one particularly costly decision. Given a proposed L and w, if `L (`
occurred somewhere in training and `L ( w )` never did, Literal got 135 to
Prefer's 78 on 1,787 occasions. This suggested the
[separate follow-up](exception.md).
