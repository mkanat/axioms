# Which use of a word fits a proposed partner?

The [original position comparisons](../README.md) paired **cross** with
**angry**. In the
[English entry for cross](https://en.wiktionary.org/w/index.php?oldid=92956330#English)
two uses of the adjective have different listed partners. One concerns acting
against one's interests. The other describes an exchange of angry words. Which
occurrence should we align with `angry`?

Count pairs of words near `cross`. A pair supports `angry` if both words
occurred at exactly those signed positions near one occurrence of `angry` in a
book. Within six positions each way, the first example supplies eight alphabetic
neighbors. Of their 28 pairs, nine have such a witness. In the second, **eight
of ten** do. That favors the second use.

| Original use                   | Align on `opposed` | Align on `angry` |
| ------------------------------ | -----------------: | ---------------: |
| Acting against one's interests |              17/28 |             9/28 |
| An angry exchange              |               2/10 |             8/10 |

The entry supplied `opposed` as a second check. The sum along the dictionary's
assignment is larger than the sum with the two partners exchanged. For
[basic](https://en.wiktionary.org/w/index.php?oldid=92967272#English), the same
test **reverses** the two assignments. For an essential ingredient,
`indispensable` earns 6/15 and `spartan` 4/15. For sparse accommodations they
earn 3/10 and 1/10. The difference in favor of `indispensable` is larger in the
second use. These are illustrations selected after scoring.
[Both have literal usage and synonym templates](tables/illustrations.txt).

## Two partners given in advance

We used the [same entry and part of speech](plan.md) for each pair of examples.
Each partner is listed by the head under just one sense across its entries. We
excluded partners it also calls antonyms. We chose one comparison per spelling,
with a separate set for attributed quotations. The two alternatives are
**supplied** for this test. The assignments are hidden.

We recorded [positions from 28,390 books](tables/training.txt) before reading
the examples, omitting 210 likely reference works by title. The table covers
2,573,457 alphabetic spellings. Keep up to 65,536 occurrences per spelling,
spread across the books. Count punctuation as positions. Use alphabetic tokens
for the comparison. No evidence crosses a paragraph. Discard examples sharing
six consecutive alphabetic words with any training book or prior training row.
For shorter examples check all four or five. These screens can both miss
repetition and reject independent wording.

[Full comparisons](tables/support.txt) give a tie half credit. For each rule we
ask which of the two assignments has the larger sum of fractions supported in
the two examples.

| Observations required                                            | Usage examples, 382 spellings | Quotations, 483 spellings |
| ---------------------------------------------------------------- | ----------------------------: | ------------------------: |
| Two positions at once, exact offset and side                     |                    **67.54%** |                **59.21%** |
| Individual positions, exact offset and side                      |                        62.30% |                    57.56% |
| Two positions at once, reflected left and right                  |                        58.25% |                    55.18% |
| Two words anywhere within six positions either way               |                        67.41% |                    59.94% |
| Exact pair, omit every training neighborhood containing the head |                        67.54% |                    58.90% |

The signed comparison gave **240 agreements, 36 ties and 106 reversals** on
usage examples. The comparison that ignored order gained on 70 spellings and
lost on 70. Joint occurrence carries considerable information here. These
numbers give little evidence that its exact direction and distance improve the
overall result over looking anywhere in the same neighborhood. Reflection is a
weaker control because it puts a natural order backwards.

- Require both examples to agree exactly with
  [explicit usage markup](../../../corpus/entries/markup/README.md). This leaves
  333 spellings and gives 68.77%. The primary designation means an extracted
  usage example with no reference. Authorship remains uncertain.
- Reject even four shared alphabetic words covering the occurrence. The
  remaining 147 spellings give 61.22% against 63.61% without order.
- Require 4,096 book observations for the head and both partners. The 126
  remaining spellings give 71.43% with the full table and 63.10% with exactly
  4,096 observations apiece.
- Disallow reuse of a spelling across questions as either a head or a partner
  within this panel. The 312 remaining spellings give 68.75%.

## Did the text discover those choices?

Only **two of the 382** spelling comparisons had **both** partners proposed in
the earlier studies. Another 32 had one. The first test measures a distinction
that can often be made once someone supplies the alternatives. Discovering both
from the earlier positions is much harder.

Separately we used any partner actually nominated by those studies and listed
for one use. We asked if that partner alone favored its listed use over another
sense of the same entry. Absence of a link to that other sense leaves open the
possibility that it fits there too. The subset was selected for having a witness
on one side.

| Source         | Favors listed use | Ties | Favors other use | Half ties | Use the head itself | Ignore order |
| -------------- | ----------------: | ---: | ---------------: | --------: | ------------------: | -----------: |
| Usage examples |                74 |    3 |               43 |    62.92% |              54.17% |       53.75% |
| Quotations     |                47 |    3 |               31 |    59.88% |              51.23% |       51.85% |

For 116 of the 120 usage questions, a different previously proposed partner was
available. The named partner gave 63.36% on this subset. The alternative nearest
in book occurrence count gave 45.26%. We did not require that the alternative be
unrelated. In quotations these counts give 59.87% and 54.61% among 76 spellings.
Each of these checks describes a small selected sample.

## Open continuation after the ambiguous word

Start with the prefix through the word x alone. No synonym or other dictionary
relationship is required. From the original
[Frame proposals](../../../meaning/open_transfer.md) choose a partner by joint
support for the preceding positions. Use the single-position count to break
ties. From the book observations at that origin, offer the most common
alphabetic spellings at +1. Score exact matches to the next word, splitting ties
at both steps. The alternative with two known positions first restricts the
observations to ones with the same token at −1 and falls back when none offers
an alphabetic next word.

Here are the [results](tables/complete.txt) with that restriction. Both prefixes
through x are used for every spelling. The open procedure sees one prefix at a
time. In the [additional exchange check](cross.md), each uses the partner chosen
on the other. Each row gives the percentage recovered at one and five guesses.

| Origin for the next word                                   | Usage examples, 1,900 prefixes | Quotations, 1,390 prefixes |
| ---------------------------------------------------------- | -----------------------------: | -------------------------: |
| The word x itself                                          |              **18.50 / 35.62** |          **17.55 / 32.80** |
| Partner chosen on this prefix                              |                  11.71 / 23.81 |              10.96 / 23.40 |
| Partner chosen on the other prefix                         |                  12.17 / 24.11 |              11.95 / 22.61 |
| Equal choice among all proposed partners                   |                  11.46 / 23.15 |              11.17 / 21.78 |
| Choose on this prefix among frequency-matched replacements |                   5.69 / 12.80 |               6.03 / 14.56 |

Using x itself was substantially better. At five guesses, transfer from the
selected partner recovered 84.64 usage endings with zero credit for x, while x
recovered 232.93 where the partner received zero. Adding the two chances per
spelling, the partner did better on 102 words, tied on 515 and lost on 333.
Choosing on the other prefix gave almost the same result as choosing on the real
one, even when restricting to the 680 spellings where the choices differed.

With just the origin at zero, the usage result at five guesses was 30.92% for x
and 25.01% for the partner. The corresponding quotation results were 29.28% and
25.29%. The earlier position choices supplied better donors than matched
replacements. The evidence that the prefix identifies a more helpful donor
specifically for this use is weak.

[Checks, limits and reproduction](methods.md) describe the declared choices,
table layout and the independent replay of the book and prefix observations.

## Follow-up tests

The [word-order comparison](order/README.md) kept all visible slots and
spellings fixed. Compared with the exact mean over every rearrangement, the
actual arrangement strengthened the listed two-partner assignment on 250 usage
examples, tied on seven and weakened it on 125. Many already favored the listed
assignment after rearrangement.

In [9,738 fresh continuation tests](augment/README.md), x kept all its observed
endings and a partner helped break ties in the visible frame. This recovered six
highlighted answers and lost four. Rotating the partners' following words gave
the same total. At other positions in the new examples the extra evidence
reduced recovery.
