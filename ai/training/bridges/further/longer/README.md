# Which change in a longer row carries over to new positions?

In short English utterances, `floor` and `ground` often fit the same position.
Now consider four passages from different PG-19 books.

| Book    |      |     | New word  | Original word |   |     |
| ------- | ---- | --- | --------- | ------------- | - | --- |
| pg41646 | on   | the | brick     | floor         | , | and |
| pg52231 | on   | the | dewy      | ground        | , | and |
| pg54377 | over | the | spacious  | floor         | , | and |
| pg21679 | over | the | enchanted | ground        | , | and |

What else could follow `brick`? Two later books have `brick chancel`. Try using
that position with a different word. We can choose three ways.

- **Same longer row** selects `dewy`. Change `floor` to its proposed partner
  `ground`, with all four other positions fixed. No further book has
  `dewy chancel`.
- **Same original** selects `spacious`. Keep `floor` and change an outer token.
  We find `spacious chancel` in four further books.
- **Cross** selects `enchanted`. Change `floor` to `ground` and change that
  outer token too. No further book has `enchanted chancel`.

All four new words take turns as the source of a proposed position. Keeping the
original word won five of the 20 offers in this set. The longer row won one,
going from `spacious regions` to `enchanted regions` in 27 books. Crossing
confirmed none. Some offers, such as `brick pavements`, found no support with
any alternative.

**Across 98 such sets, the longer row gave 24 confirmations against 41 keeping
the original and 26 crossing.** The two changed words often did fit similar
grammatical positions. Evidence of close concepts remained very sparse.

## How we held the alternatives fixed

The [paper](../../../../symbols.md) suggests combining the positions of multiple
symbols in one row. After the [previous experiment](../README.md), we wrote a
[follow-up plan](plan.md) for this comparison on the same books. We looked at
the supply of alignments in the first 1,218 books, B, including examples. We
then fixed the [selections](groups.sha256) before measuring new uses for this
comparison in D, the next 1,256 books. We saved the [proposals](offers.sha256)
before checking support in E, the final 26,126 books, and the
[passages](reading.sha256) before the readers responded.

- Start with two original words from the same group of four learned from A, the
  1,635,630 Tatoeba training utterances. Find four new words in B, two adjacent
  to each original on the same side, each in at least two books. As in the
  earlier experiment, disallow these signed adjacencies with any of the four
  original words in A, and with any of the other three in B. All new words occur
  at least 20 times in B. Exclude the 1,640 original words.
- Find four **different books** with rows like the example. The two tokens
  immediately flanking the central two columns stay fixed across all four rows.
  Use both orders of those columns. The two outermost tokens must differ as a
  pair between the first two rows and the last two. Neither of the first two new
  words may share **any** outer pair with either of the last two at these flanks
  in B. A paragraph boundary can fill the first or last position.
- Exclude all six possible pairs if even one shares a complete A utterance frame
  in the [earlier inventory](../../frames.py) or a narrow immediate frame in A
  or B. The latter has distinct endpoints and at most five occupants, including
  punctuation. The same-original comparison deliberately preserves both
  immediate neighbors. These direct frames must be wider or have identical
  endpoints.
- For each original group, sign, two original members and pair of immediate
  flanks, keep one set by digest of the sorted new words. Order the smaller
  outer pair of token IDs first. Prefer earlier distinct-book witnesses. A
  second digest order chooses sets without reusing a new word. **Only then**
  distinguish whether A paired the two originals. Of 232 admissible sets we kept
  175, involving 93 original groups and witnesses from 454 books. In 98 of the
  175 the originals were partners in A.

Take up to five offers per new word from D. Each must occur in at least two D
books with just this word of the four and with none of them in A or B. Exclude
the four new words and all original words. Give all four words the quota of the
least represented one, preferring more books, then earliest occurrence. Require
two books in E for confirmation. These are the
[same placement rules](../plan.md#test-the-new-positions) for all three
assignments.

## What did the new words have in common?

Two separate agent sessions read a short use of each word in D, seeing the two
uses in opposite orders. See the [instructions](../reading.md) and
[grades](ratings.tsv). None of the 48 readers saw the assigned pairing, method,
counts or more than one comparison per set. Readers share a model family and can
err together. We obtained 694 of 700 passages in 472 books, leaving 1,033
comparisons to read of a possible 1,050. Missing comparisons count zero. Concept
judgments agreed 1,022 times, judgments on grammatical exchanges 971 times.

| Original words | Test                   | Pairs | Longer row | Same original | Cross |
| -------------- | ---------------------- | ----: | ---------: | ------------: | ----: |
| Paired by A    | Close or same concept  |   196 |          2 |             6 |     5 |
| Paired by A    | Both swaps grammatical |   196 |        112 |           106 |   107 |
| Paired by A    | New narrow frame in D  |   196 |          3 |             3 |     1 |
| Others         | Close or same concept  |   154 |          0 |             4 |     0 |
| Others         | Both swaps grammatical |   154 |         67 |            89 |    64 |
| Others         | New narrow frame in D  |   154 |          1 |             3 |     1 |

The two close pairs in the first row merit caution. Readers accepted `element`
as in an element of romance and `member` as in a member of the House of Commons
as close, yet both rejected the grammatical exchange. The other two marked words
were the names `Sarah` and `Tim`. After looking at the results we also counted
only pairs with both marked uses starting in lowercase. That retained just 8 of
the 17 close judgments across all assignments. Among paired originals it left
one close pair in 134 longer-row comparisons, one in 133 same-original
comparisons and two in 135 crosses.

Only one pair received two judgments of substantially the **same** concept,
`parted` and `parting`. In B they both immediately followed `lips`. In the
separate D passages one speaker parted with Tom and another passage described
someone's parting words. The exchange of these exact spellings failed.

## Can those words serve as new origins?

Each of the next rows uses all three assignments of the same offers and
recipients. In the first row 282 of 392 donors had a qualifying follower. Only
32 of 98 sets had one for every donor. The longer row beat the same-original
assignment in four sets, tied in 14 and lost in 14. Against crosses it won
eight, tied in 16 and lost in eight. B and D neighbors are the
[direct comparisons](../../propose.py) on the new words. D was available for
proposals. Neither comparison used E.

| Originals | Direction | Sets offering | Offers | Longer row | Same original | Cross | B neighbors | D neighbors |
| --------- | --------- | ------------: | -----: | ---------: | ------------: | ----: | ----------: | ----------: |
| Paired    | Following |       32 / 98 |    260 |         24 |            41 |    26 |          31 |          30 |
| Paired    | Preceding |       28 / 98 |    264 |         32 |            33 |    27 |          37 |          37 |
| Others    | Following |       25 / 77 |    196 |         17 |            29 |    19 |          24 |          21 |
| Others    | Preceding |       32 / 77 |    260 |         22 |            40 |    31 |          37 |          39 |

On those first 260 offers, pairing new words by similar frequencies alone gave
34 confirmations with B counts and 32 with D counts. The spelling comparison
gave 31.5, sharing credit for ties. With each donor's own quota, the longer row
gave 90 of 1,039 followers against 135 keeping the original and 96 crossing.

There were real successes. In group 59 the original words were `really` and
`very`. The first two B rows give `who was really starving , and` and
`who was very avaricious , and`. The other two give
`she was really supernatural , and` and `she was very joyous , and`. Applying
the longer-row exchange to `supernatural effort` gave `joyous effort` in four E
books. The other two choices had no support. Of 12 offers the longer row
confirmed three, the alternatives none.

### Does the distance matter?

Keep just one of the two outer positions, either two or three tokens away from
the new word. Still keep the immediate flanks and the same four-book and
exclusion rules. Cap the supply of new words at five per original member per
five-position row, preferring the most books and then earliest occurrence. The
two independent selections retained 687 of 1,302 sets for distance two and 620
of 1,232 for distance three.

| Distance | Originals | Direction | Sets offering | Offers | Longer row | Same original | Cross | B neighbors |
| -------: | --------- | --------- | ------------: | -----: | ---------: | ------------: | ----: | ----------: |
|        2 | Paired    | Following |      93 / 359 |    696 |         85 |            88 |    73 |          95 |
|        2 | Paired    | Preceding |     117 / 359 |    988 |         92 |           140 |    98 |         128 |
|        3 | Paired    | Following |      91 / 320 |    660 |         71 |            95 |    70 |         102 |
|        3 | Paired    | Preceding |      99 / 320 |    784 |        100 |           132 |    84 |         133 |
|        2 | Others    | Following |     106 / 328 |    920 |        114 |           162 |   118 |         145 |
|        2 | Others    | Preceding |     122 / 328 |  1,084 |        112 |           177 |   108 |         155 |
|        3 | Others    | Following |     113 / 300 |    876 |         88 |           126 |   100 |         115 |
|        3 | Others    | Preceding |     121 / 300 |    984 |        124 |           161 |   113 |         163 |

Keeping the original yielded more confirmations than either other assignment in
all 12 rows of these two placement tables. The rows reuse evidence. The
different distances select different words, and several original words recur.
They cannot identify the contribution of an individual token to a particular
prediction.

In an exploratory check we repeated the six-position selection in 100 further
digest orders. Among sets with paired originals, the longer-row rule always lost
to keeping the original on confirmed followers, by 5.60 to 8.18 percentage
points. Against crossing, it lost 91 times and tied nine. Using all 125
overlapping sets gave 26 against 44 keeping the original and 29 crossing out of
276 offers. Keeping the original also won with the new word before it in B (25
against 12 of 180), and with the new word after it (16 against 12 of 80).

This is a limit on one proposed use of Mobility. Here we can keep both literal
immediate neighbors, or exchange one for a partner and match more distant
tokens. The new words paired by those more distant matches show little sign of
closer Meanings. We have not tested every way of choosing which Masses to align.

## Reproduce and inspect

After the [earlier preparation](../README.md#trace-and-reproduce), run from the
repository root. The additional files in `tmp/symbols/bridges/further/longer/`
include the four absolute book positions for every set. The saved ratings replay
without any reader service.

```sh
python3 -m ai.training.bridges.further.longer.rows
sha256sum -c ai/training/bridges/further/longer/groups.sha256
python3 -m ai.training.bridges.further.longer.forecast
sha256sum -c ai/training/bridges/further/longer/offers.sha256
python3 -m ai.training.bridges.further.longer.reading --prepare
sha256sum -c ai/training/bridges/further/longer/reading.sha256
python3 -m ai.training.bridges.further.longer.reading
python3 -m ai.training.bridges.further.longer.confirm
python3 -m ai.training.bridges.further.longer.report
python3 -m ai.training.bridges.further.longer.trace 35
python3 -m ai.training.bridges.further.longer.trace 59
python3 -m unittest ai.training.bridges.further.longer.test_rows
```

A separate agent reconstructed the eligible rows from the B index, the four book
witnesses and all main and shorter selections. Independent counts agreed on all
61,629 offers across 2,766 cases before the disjoint draws, all 431,758 signed E
queries, the main summaries, the 694 passages and all 2,066 responses in 48
packets. Those audit scripts were temporary. The commands above reproduce the
study itself.

The tokenized Tatoeba utterances used for these examples are from the
[English export](../../../corpus/tatoeba.md), under
[CC BY 2.0 FR](https://creativecommons.org/licenses/by/2.0/fr/). The traces
recover their original texts, contributor names and IDs.

| Group | Exchange in the example                                                                                                                           | Other exchange                                                                                                                       |
| ----- | ------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------ |
| 35    | [floor, supercoolbeas30](https://tatoeba.org/en/sentences/show/7864966), [ground, supercoolbeas30](https://tatoeba.org/en/sentences/show/7864967) | [balcony, Amastan](https://tatoeba.org/en/sentences/show/1840726), [roof, DJ_Saidez](https://tatoeba.org/en/sentences/show/10596992) |
| 59    | [really, CK](https://tatoeba.org/en/sentences/show/7732837), [very, CK](https://tatoeba.org/en/sentences/show/2644284)                            | [horribly, CM](https://tatoeba.org/en/sentences/show/5733440), [terribly, CK](https://tatoeba.org/en/sentences/show/3618559)         |
