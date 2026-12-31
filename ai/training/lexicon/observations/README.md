# Do the proposed partners share a Meaning?

[Four words occupied the same position](../../bridges/README.md) in English
utterances. Other positions suggested pairing `angry` with `mad` and `ill` with
`sick`. Both exchanges have independent witnesses. The English entry for
[angry](https://en.wiktionary.org/wiki/angry#English) lists `mad`. The entries
for [ill](https://en.wiktionary.org/wiki/ill#English) and
[sick](https://en.wiktionary.org/wiki/sick#English) list each other.

The same procedure paired `father` and `mother`. In the English entry for
[mother](https://en.wiktionary.org/wiki/mother#English) we found `father` listed
as **both a synonym and an antonym**. One hint concerns the most significant
thing of its kind, the other concerns gender. The two earlier readers saw
opposites in the usage that gave rise to the comparison.

We checked four previous experiments on
[Similarity from Symbols](../../../symbols.md) against the
[October 2026 English Wiktionary extraction](../../corpus/entries/README.md).
**Shared positions found many more listed synonyms than swapping partners did.
They also found more listed opposites.** Only the text supplied the predictions.
The [plan](plan.md), [original assignments](../../bridges/before.sha256),
[reconstructed choices and dictionary screen](before.sha256) were fixed before
we looked for a match.

A witness is an explicit synonym link in either direction between the two exact
case-folded spellings, including near-synonyms. We remove externally marked
entries and relations, blank targets and self-links. Repeated records count
once. The resource can be incomplete, an extraction can be wrong, and a link in
one use can fail in another. Unlisted pairs remain unresolved. See the
[direction checks, exceptions and reproduction](details.md).

## Keep the four words fixed

The original study chose 410 groups in which the evidence for one pairing was
strong, without reusing any word. In each group all four words had already been
observed in one position in otherwise identical utterances. For each pair, count
**other utterances admitting just those two occupants**. The main rule divides
by the number of uses of the two words minus that count. Choose the assignment
with the larger share for its weaker pair. There are three assignments and two
pairs per assignment. Compare the other two assignments by their mean. Every
word has an entry. A tie in an alternative rule shares credit equally.

| How to pair the words                            | Listed synonyms /820 | Listed antonyms /820 |
| ------------------------------------------------ | -------------------: | -------------------: |
| Two-occupant share                               |                  122 |                   31 |
| Other assignments, mean                          |                 11.5 |                    4 |
| Raw count of two-occupant positions              |                  123 |                   31 |
| Similar spellings                                |                 66.5 |                17.83 |
| Similar counts in the utterances                 |                 76.5 |                 20.5 |
| Shared signed neighbors in the utterances        |                   98 |                   27 |
| Shared signed neighbors in the first 1,218 books |                   94 |                   28 |
| Reflect one word's neighbors in those books      |                   44 |                   14 |

By group, the preferred assignment had more explicitly linked synonyms than the
two others averaged in **104**, the same number in 296 and fewer in ten. Only
**seven** individual words had both a synonym-only partner and an antonym-only
partner among the other three. The rule chose four synonyms and three antonyms
in those seven decisions.

- Require all four words to [differ more in spelling](../../bridges/propose.py).
  This leaves 245 groups. The rule finds **77/490** against six by swapping.
- Require each word to have some listed synonym **outside the four** and the
  four words to share a part of speech. This leaves 109 groups. The comparison
  gives **56/218** against six.
- Select 857 disjoint groups **before** assessing the strength of the evidence.
  Only 65 have a unique pairing. On these, the rule gives **6/130** against 4.5
  by swapping. Five groups favor it and six favor the other assignments.
  Including ties on all 857 groups gives **33/1,714** against 32 for an equal
  draw among all three assignments.

The large effect in the first table depends on selecting strong evidence. Across
**all 101,835 decisive groups** before selecting disjoint ones, the rule found
10,611 listed synonyms among 203,670 pairs (5.21%), against 3,966.5 (1.95%).
Removing every group containing one of the twenty most heavily reused words left
6,076 against 2,096 among 115,896 pairs. Overlap is substantial. Those first
101,835 groups use just 3,673 distinct words.

## Does the same pair work in a new position?

We joined the original [blind readings](../../bridges/meaning.md) and
[book transfers](../../bridges/README.md) to the labels. All rows below describe
pairs chosen by the same position rule. The old utterance and the new passage
received independent readings. A book passage was available for at most one
exchange per group. The two initial readers had to agree that the assertion was
preserved. The final column requires the two further strict readers to agree as
well. These are agent judgments from the same model family.

| Dictionary evidence | Same assertion in the old use | New following position confirmed | Same assertion in a book | Four readers agree |
| ------------------- | ----------------------------: | -------------------------------: | -----------------------: | -----------------: |
| Synonym alone       |                        87/121 |                        552/1,019 |                    23/61 |               7/61 |
| Antonym alone       |                          0/30 |                          162/282 |                     1/16 |               0/16 |
| Both                |                           0/1 |                             3/10 |                      0/1 |                0/1 |
| Neither             |                       117/668 |                      2,456/5,490 |                   42/322 |             14/322 |

A confirmation means a word that followed the first partner in the early books
also followed the second in at least two later books. That is compatible with
**opposite** Meanings. Both listed relationships did well at this positional
test. Only seven donors had a choice between those two kinds of partner on
identical offers. Those donors gave 23 confirmations with synonyms versus 22
with antonyms out of 35 positions. Repeating for the word **before** the donor
gave 15.5 versus 24 out of 35.

## What if no alternatives are supplied?

In [the open source search](../../meaning/open_transfer.md) 3,884 targets could
choose from 4,358 other Masses. Keep the three best and ties for third. The
measure here is the number of targets receiving at least one listed synonym.

| Source of the choice                 | Targets /3,884 | Replace every choice by a word with similar frequency, mean |
| ------------------------------------ | -------------: | ----------------------------------------------------------: |
| Separate signed neighbors            |            168 |                                                         9.8 |
| Signed neighbors at equal exposure   |            139 |                                                         3.8 |
| Both neighbors in one observed frame |            198 |                                                         7.2 |
| Frames at equal exposure             |            122 |                                                         5.0 |

Frame and separate positions agree on 93 successful targets. Frame gains 105 and
loses 75. Three targets have no source sharing any frame. In a
[follow-up count](tables/scope.txt), only 2,038 of the 3,884 targets have a
listed synonym anywhere in that vocabulary. Frame found one for 9.72% of those
2,038. An unrestricted search is a much harder problem than comparing familiar
words in one position.

## Did recursion discover more synonyms?

[Recursive alignment](../../reciprocity/README.md) linked `allow` and `permit`
on its second pass by allowing one endpoint to change from `himself` to
`themselves`. The
[entry for allow](https://en.wiktionary.org/wiki/allow#English) supports this
link. Can this pass do more than count the same opportunities to realign,
ignoring whether the changed words are themselves linked?

Within groups with similar exposure and the same number of shared frames we gave
each rule the same number of places. Drop groups with no alternatives. The last
row for each corpus also matches the number of opportunities for the change and
the prevalence of eligible partners in bands.

| Pass 2        | Comparable | Recursive | Count possible fixed origins | Common signed neighbors | Matched draw |
| ------------- | ---------: | --------: | ---------------------------: | ----------------------: | -----------: |
| Brown         |     13,305 |       103 |                        89.78 |                   90.78 |        69.94 |
| Brown, strict |      2,050 |        25 |                        24.50 |                   21.17 |        20.91 |
| Books         |     12,789 |        99 |                        87.80 |                   94.06 |        82.03 |
| Books, strict |      1,581 |        11 |                        12.50 |                   13.50 |        10.27 |

The modest advantage over counting possible fixed origins amounts to about one
additional dictionary witness per thousand places in the first and third rows.
It does not hold consistently under the stricter comparison, where little
remains to distinguish and many pairs no longer qualify. The
[other passes and checks](details.md) also leave the result sensitive to the
corpus. Even a real dictionary witness still leaves open which sense a new
sentence calls for.

[Two uses of the same spelling](senses/README.md) tests this question directly.
The examples include a case where the position-based pairing of `cross` and
`angry` favors the intended usage and a case where two supplied partners of
`basic` suggest the reverse assignment. The study also tests
[the contribution of order](senses/order/README.md) and
[continuations on fresh examples](senses/augment/README.md).
