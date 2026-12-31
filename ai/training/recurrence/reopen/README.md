# What happens when the writer keeps going?

**Most of the gain from moving the opening phrase came on the second call.**
Across 2,410,596 test openings with twelve more tokens to write, the literal
writer got 56,127 exactly right. Allowing a return of the opening Collection
gave 57,044. The net gain was 917, with 770 coming after both writers had
already written the same correct first six.

In a [masked reading](reading/README.md), two AI readers judged each distinct
passage. Both accepted 105 of 256 freely continued passages as natural and
plausible with the return rule, 104 with literal writing and 244 for the
original author. When we required only grammatical form, the counts rose to 202,
202 and 245 respectively.

## An example across three decisions

In the introduction to
[Garnet, Michigan](https://en.wikipedia.org/?curid=16765078), the opening names
Garnet, describes its location and stops at `as an unincorporated`. Here is what
Prefer wrote in three successive calls.

```text
community , garnet has no legally
defined boundaries or population statistics of
its own . [End]
```

All 15 real positions and End match. The first supporting training lead,
[Curran](https://en.wikipedia.org/?curid=13361278), supplies the same wording
apart from the place name through `its own`. It continues with `but` and more
text. On the last call the writer instead supplied the period and End. The
literal writer switched to Gould City. The writer committing one position at a
time got through `community , garnet`, then drifted into a record release.

This uses the paper's
[change of origin](../../../symbols.md#3-changing-the-origin). The whole
paragraph is the unit. Every time we place the next unknown at zero, all
previously written positions, including the writer's own, become available for
alignment. Training observations stay fixed. Try any prompt with the
[training tables in place](reproduce.md).

```sh
python3 -m ai.training.recurrence.reopen.draw --prompt 'Meadbrooke Harbor is a village in'
```

A made-up prompt like this can receive a county, census year and precise
population. The decisions establish where such Masses have been observed. They
give no verification of the claims.

## Exact writing from every nonempty prefix

We trained on 310,334,614 tokens from 6,249,159 English Wikipedia introductions.
The test has 63,625 pages and 3,154,827 writing positions. Shorter comparisons
had already used these splits. We [fixed the repeated decisions](plan.md) after
development and before evaluating these longer runs.

- **Whole** takes six positions together from the longest final Collection
  witnessed on at least three training pages. **Prefer** uses the
  [parent's moving proposal](../plan.md) when at least two votes support the
  winning continuation containing a return of the opening X.
- **Column** writes just the next literal Mass and aligns again. **Step**
  switches at those same Prefer decisions to the first Mass from a vote by
  position among the moving proposals. A call can finish before X appears.
- **Raw** and **Near** use
  [closer training intervals](../structure/plan.md#compare-closer-alignments)
  whenever the parent's two origins qualify, otherwise Whole. Raw keeps the
  donor's actual wording. Near allows X to move. Both commit six positions.

A period counts as a real token. End explicitly finishes the paragraph. The
first row includes End. The last requires at least twelve real tokens left, then
the entire remaining text and End, with no length limit.

| Target   |  Openings |     Whole |    Prefer |    Column |      Step |       Raw |      Near |
| -------- | --------: | --------: | --------: | --------: | --------: | --------: | --------: |
| Next     | 3,154,827 | 1,050,895 | 1,052,444 | 1,222,759 | 1,223,738 | 1,057,153 | 1,058,819 |
| 6        | 2,774,261 |   166,978 |   169,055 |   155,959 |   155,918 |   169,575 |   171,770 |
| 12       | 2,410,596 |    56,127 |    57,044 |    52,857 |    52,649 |    56,906 |    58,040 |
| 24       | 1,762,708 |    11,081 |    11,339 |    10,454 |    10,342 |    11,221 |    11,577 |
| 36       | 1,264,820 |     3,941 |     4,094 |     3,645 |     3,640 |     3,945 |     4,119 |
| End, 12+ | 2,410,596 |    16,892 |    17,075 |    15,831 |    15,630 |    17,105 |    17,452 |

At twelve, Prefer moved accuracy from 2.328% to 2.366%. There were 1,154 gains
and 237 losses, including 892 gains and 122 losses after a correct shared six.
Across pages, 339 had a net gain and 112 a net loss. In 10,120 openings, Prefer
started to copy X within the twelve positions with no earlier error. Of the
1,270 exact hits there, 967 first copied on the second call.

Step gained 979 immediate answers over Column and lost a net 208 at twelve.
Where the first discrepancy was Step starting to copy X there were 259 gains and
75 losses. Elsewhere there were 51 gains and 443 losses. Overlapping cuts
matter. Step improved more pages than it worsened (148 against 110), and its net
difference at twelve became +13 after the overlap screen.

## How much had already been written?

Remove introductions with a whole or 32-token match anywhere in a training
paragraph. At twelve, Whole and Prefer then gave 27,450 and 28,220 on 2,276,477
openings. At 24 the counts fell to 698 and 808 on 1,655,977. The screen itself
excludes any 36-token hit copied as a unit.

We also searched each successful continuation directly across all 3,559,279,376
training tokens, then checked the initial prompt. These are
[exact hits absent from both](test.prior.tsv) on the original unrestricted test.

| Real positions | Whole | Prefer | Column | Step | Raw |  Near |
| -------------- | ----: | -----: | -----: | ---: | --: | ----: |
| 12             |    16 |    971 |     38 |  171 |  18 | 1,024 |
| 24             |    11 |    226 |     16 |   41 |  18 |   273 |
| 36             |     8 |     91 |      5 |   13 |   9 |   104 |

Of Prefer's 971 new exact twelves, 955 actually copied X and 909 involved a
single complete transfer. On **869 of those 909**, the recorded donor for the
one moving call already contained the entire twelve apart from X. For 555, even
the opening and continuation together occurred in a training lead after
exchanging both copies of X. The 909 successes involved 304 distinct returns by
page, position and width.

The only exact 36s surviving the screen were four Near hits on three pages out
of 1,185,261 openings. All four had a complete
[exchange witness](test.exchange.tsv). Both
[Jalo Bhati](https://en.wikipedia.org/?curid=51093214) and
[Nurpur Lubhana](https://en.wikipedia.org/?curid=51112518) fit the training lead
for [Alipur](https://en.wikipedia.org/?curid=51047656) with both names
exchanged. Two adjacent cuts in
[Gargrave](https://en.wikipedia.org/?curid=3852530) fit
[Long Preston](https://en.wikipedia.org/?curid=3852472) the same way. Changing
the width of a recurring Collection can preserve a long construction.

## Writing through mistakes

[Exact-run counts](test.hits.tsv) can reuse a recorded decision at the next cut
only if all positions written so far are correct. To see what actually happens
through errors, we also wrote from isolated prompts up to 36 positions on two
disjoint samples of 2,048 pages each. One sampled pages and cuts without
requiring movement. The other sampled initial invocations of Move. We replayed
**all 213,200 decisions** through the original writers on the resulting prompts.
Every decision agreed, including after errors.

- **Stopping.** In the broad sample, Prefer gave End 1,736 times. It was early
  958 times and at the author's position 335 times. The whole reply matched
  through End 235 times. Requiring room for End and at least six real tokens
  left gave 47 exact endings on 1,163 prompts. Another 44 of the 2,048 runs
  abstained and 268 reached the limit.
- **Losing support.** On
  [Matchedje Nampula](https://en.wikipedia.org/?curid=16724931), Step committed
  only `matchedje`. The word had no training occurrence and could support no new
  suffix. Prefer got thirteen tokens right, then changed locations. In the
  selected sample, 62 of Step's 216 abstentions immediately followed its own use
  of a spelling absent from training leads.
- **Cycles.** On [Granite Park Chalet](https://en.wikipedia.org/?curid=4836447),
  Step correctly supplied `montana`. Later it copied only `granite` of a
  three-token X and kept repeating
  `granite lake is a lake in the u . s . state of montana .`. After nine
  additions the writer entered a
  [provable cycle](plan.md#when-does-repetition-prove-an-endless-cycle) of
  length 15. We detected 30 such cycles for Step on selected pages, two for
  Column, four for Prefer and two for Whole. In the broad sample these counts
  were five, eight, zero and one respectively.
- **New writing.** No writer exactly recovered a new first twelve on the broad
  sample. In the selected sample Prefer produced 1,114 new twelves and got 11
  exactly right. Near got 11 of 928. The ability to construct a new sequence
  still leaves many locally possible ways to continue.

These examples use case-folded, tokenized text from the
[November 2023 snapshot](../../corpus/README.md), credited to English Wikipedia
contributors at the linked page IDs. Generated passages can contain incorrect
claims.

See the [masked reading](reading/README.md),
[direct writing counts](test.roll.tsv), [paired comparisons](test.pairs.tsv) and
[reproduction instructions](reproduce.md).
