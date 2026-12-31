# Which evidence survives a change of origin?

See the [main question](README.md), [pre-scoring plan](plan.md) and
[definitions of the controls](controls.md). All first-place counts below are on
4,480 questions, with equal credit in ties, unless a screen is identified. The
[tables](tables/test-results.tsv) retain counts to four decimal places. These
comparisons reuse questions and books. Small differences between the many
secondary rules deserve caution.

## What can Mass do alone?

| Evidence allowed in the BBE → YLT comparison                         | First places |
| -------------------------------------------------------------------- | -----------: |
| Number of words                                                      |          8.3 |
| Shared distinct words                                                |      3,411.8 |
| Shared distinct words with exposure weights                          |        3,594 |
| Same words in order, uniform weight                                  |      3,680.5 |
| Same words in order, exposure weights                                |        3,893 |
| The preceding comparison with YLT reversed                           |          826 |
| Also accept similar spellings in forward order                       |        3,864 |
| Also accept partners found from shared immediate neighbors alone     |        3,891 |
| Also accept partners from different words in aligned intervals (Gap) |      4,133.5 |
| Gap with YLT reversed                                                |        841.5 |

Start and End give an orientation. Reversing one row preserves its contents and
removes much of the evidence for a match. Changing the number of possible
partners does something quite different. Even after removing links that share
the first or last two letters or contain one another, Gap gives 4,061. Rotating
partners within bands of exposure while preserving each word's number of links
gives 3,721.5. Only eight of the 3,734 links survive that rotation.

On the 445 questions sharing only frequent words or no word at all, uniform
literal order does **better** than the weighted rule, 211.6 versus 191.5. Gap
gives 293, whole-row links 297.5, and links at equal distance from one edge 301.
This screen conditions on the answer. It identifies a limit to the exposure
weighting, without telling a writer when to switch weights.

Gap also increases expected presence among the first ten choices from 4,233.5 to
4,363. Limiting competitors to the same chapter gives 4,269 first places for
literal order and 4,379 for Gap. Job accounts for 109.5 of the 240.5 additional
first places in the full search. Outside Job the counts are 3,186 and 3,317 out
of 3,435.

## Removing every common spelling

Use the fixed digest split from the [plan](plan.md). Each spelling can occur on
only one side. Exchange the halves for the second trial. A word removed from a
text leaves no blank. The two trials use the original full training texts. They
retain 4,467 and 4,464 nonempty pairs respectively. Empty cases stay in the
denominators.

| Comparison                                   | First places even | First places odd |
| -------------------------------------------- | ----------------: | ---------------: |
| Literal order, all tied                      |                 1 |                1 |
| Similar spelling                             |              39.0 |             51.0 |
| Shared neighbors in unpaired training rows   |              17.2 |             15.2 |
| Partners anywhere in recovered training rows |             180.0 |            207.9 |
| Gap                                          |             218.0 |            209.5 |
| Gap without similar spellings                |             101.5 |            127.3 |
| Gap with partners exchanged                  |               1.0 |              2.0 |
| Gap with YLT reversed                        |              67.0 |             74.8 |
| Same distance from one edge                  |             200.0 |            177.0 |

Even after deleting identical spellings, the chosen partners and their order
still help. The **absolute recovery is under 5%** with Gap. Whole-row
association accounts for nearly the entire result in the second partition. The
interval choice is more helpful in the first. Each partition changes both which
links remain possible and which competitors retain their distinguishing words.

For a different test, pair two questions whose true answers have the same
projected length and are in the same chapter. Compare the correct assignment
against exchanging the answers. Ties are frequent and are kept here. Each
question participates in at most one pair per panel.

| Spelling partition and rule              | Correct assignment higher | Exchanged higher | Tied |
| ---------------------------------------- | ------------------------: | ---------------: | ---: |
| Full literal                             |                     1,184 |                2 |    1 |
| Full Gap                                 |                     1,185 |                1 |    1 |
| Even Gap                                 |                     1,089 |              165 |  121 |
| Even with partners exchanged in training |                       470 |              480 |  425 |
| Odd Gap                                  |                     1,058 |              184 |  316 |
| Odd with partners exchanged in training  |                       533 |              538 |  487 |

The full comparison is nearly saturated. After deleting common spellings, the
paired comparison can still succeed when thousands of candidates would overwhelm
the few retained origins.

Only **two** natural source pairs have no shared projected word. Gap misses
both. In Colossians 2:21 (`4028`) one competitor beats the correct answer. Both
suffix procedures below then recover it. In 1 Peter 4:9 (`4262`) there is no Gap
evidence for the correct answer at all. BBE's `keep open house` and YLT's
`hospitable` illustrate an unlearned correspondence across collections. The
artificial partition cannot establish success at this natural extreme.

## The common material behind the positions

Take disjoint groups of 11,428 and 11,447 training passages by whole book,
called a and b. The first letter below gives the available BBE group and the
second the available YLT group. There is one literal comparator, 3,893, because
final exposure weights use the same full unlabelled inventories.

| Training books | Proposed pairs | Gap links |  Full | Each word's quota matched | Only 2,105 pairs, range over three selections |  Even |
| -------------- | -------------: | --------: | ----: | ------------------------: | --------------------------------------------: | ----: |
| aa             |          8,089 |     2,594 | 4,104 |                     4,049 |                                   4,058–4,068 | 190.5 |
| ab             |          2,265 |     1,163 | 3,830 |                     3,835 |                                 3,833.5–3,840 |  18.0 |
| ba             |          2,105 |     1,083 | 3,840 |                   3,842.5 |                                   3,840–3,840 |  10.8 |
| bb             |          6,808 |     2,505 | 4,117 |                   4,054.5 |                               4,063.5–4,080.5 | 180.0 |

The development observation in [controls.md](controls.md) that opposite halves
hurt applies to **full** passages. With disjoint spellings, ab and ba beat the
single first place from literal order even on development (11.55 and 7.06). The
Gap scores in this table show the same distinction on test.

The two matched controls are separate. The quota comparison keeps 826 links in
aa and ab and 827 in ba and bb, with equal counts for each BBE spelling within
the comparison. The 2,105-pair experiment reduces evidence before selecting the
links. All available pairs survive in ba. Book choice also changes style,
vocabulary, and repeated phrases. It remains possible to encounter the same
story in different books. These results identify the dependence of this
procedure on access to closely corresponding material.

## Do proposed word pairs reveal further alignments?

In this experiment learned links have to be unique best partners of one another
and match at equal distance from at least one interval endpoint. Call the first
such inventory `edge`. No already accepted link is replaced. We can now look up
the [original addresses](tables/train-keys.txt) after prediction.

| Origins allowed in training | Proposed | Same editorial address | Same addresses added | Previous addresses lost |
| --------------------------- | -------: | ---------------------: | -------------------: | ----------------------: |
| Literal                     |   14,882 |                 14,472 |               14,472 |                       0 |
| Plus `edge`                 |   17,219 |                 16,889 |                2,620 |                     203 |
| Plus `again`                |   17,376 |                 17,039 |                  220 |                      70 |

The first pass recovers 63.3% of all training addresses and the last 74.5%. An
earlier hypothesis can also displace a correct match. In the held-out books the
extra origins make a smaller difference.

| Link choice                                                       | Links | First places |
| ----------------------------------------------------------------- | ----: | -----------: |
| `edge`                                                            | 1,057 |        4,074 |
| Choose more unused endpoints in the same original rows (`unused`) | 1,219 |      4,080.5 |
| Also divide those rows at new origins (`divide`)                  | 1,227 |      4,078.5 |
| Also recover the training pairs again (`again`)                   | 1,304 |      4,079.5 |
| Repeat this last procedure (`third`)                              | 1,359 |      4,078.5 |

`again` adds 24 unique hits and costs 19 against `edge`. Against `unused`, it
gains nine and costs ten. We can demonstrate that a new origin recovers more
true training correspondences. We see no comparable advantage to recovery over
simply choosing a few more links for use on unfamiliar passages.

[The recursive trace](recursion.md) shows exactly how one proposed link can
change another, and counts the gains and losses of each of the 247 additions.

The unique reciprocal interval rule gives 4,071.5 first places. Gap permits
several partners for 751 of 1,607 BBE words and gains 62 expected first places.
It also relaxes reciprocity and changes coverage from 1,093 words on each side
to 1,607 BBE and 3,219 YLT words. This comparison cannot isolate the benefit of
multiplicity. Removing only the matched **occurrence** before counting intervals
gives 4,136, just 2.5 more than Gap. Letting exact matches compete with
different partners while choosing those links gives 4,117.5.

## Can another rendering supply a missing relationship?

A proposed link x → z in one pair of editions and z → y in another can suggest x
→ y. We used only training editions for this, changing the Mass on both steps
and requiring x and y to differ. See the
[choice of routes and matched comparisons](controls.md).

| Rule                                                | Additional links | First places |
| --------------------------------------------------- | ---------------: | -----------: |
| Direct Gap                                          |                0 |      4,133.5 |
| Add every route                                     |            8,022 |      4,078.5 |
| Exchange the added partners within exposure bands   |            8,022 |      3,991.5 |
| Require two intermediate editions                   |            1,574 |      4,140.5 |
| Require absence from directly recovered row pairs   |            2,979 |      4,136.5 |
| Equal additions per x from other editions           |            6,164 |      4,072.5 |
| Equal additions per x from remaining direct support |            6,164 |      3,899.5 |

Adding every route does worse than keeping Gap. The two-edition requirement
gains seven here, after losing five on development. At matched counts,
intermediate editions give better suggestions than more direct partners, yet
both additions hurt the original passage comparison.

There is some transfer of **individual** relationships. On the
[address audit](tables/test-keys.txt), 2,697 of 3,734 Gap links have both words
available on the relevant sides in the held-out books. In 1,554 links the two
words appear in a corresponding passage with neither present in the opposite
rendering. For the exchanged links that count is 348 of 2,647 available. Every
original Gap link had co-occurred at a true training address.

Of the additional links through other editions, 2,529 had **never** shared a
true training address on their respective sides. Of these, 113 of 1,514
available do co-occur exclusively in the test books. With exchanged extra
partners the count is 111 of 3,285. The subsets have different compositions.
Even a correct co-occurrence leaves the local [Meaning question](local.md) open.

## What do the letters inside a word contribute?

Take the longest common prefix of at least three letters and allow a suffix
change if supported by at least three different beginnings in Gap. This gives 32
changes, including `ing` → `eth` with 24 beginnings. Another 32 are chosen by
the most frequent suffix changes among **all** vocabulary pairs sharing the
requisite prefix. The lists share 18 changes.

| Source of suffix changes | Alongside literals | Added to Gap | Added to Gap only when a word is new |
| ------------------------ | -----------------: | -----------: | -----------------------------------: |
| Proposed Gap partners    |            3,943.5 |      4,151.5 |                              4,133.5 |
| All vocabulary pairs     |              3,937 |      4,152.5 |                              4,134.5 |

The pattern of endings is useful. We do not see an advantage for deriving it
from the learned partners or much effect for previously unseen spellings. The
earlier restriction to whole alphabetic tokens drops some possessives and
contractions. Case and punctuation are unavailable throughout.

## Other editions

These [sources](../../corpus/editions/README.md) vary in style and shared
revision history. All use the same underlying held-out addresses. The last
column gives the expected Gap hits on questions without a shared uncommon word,
with the size of that screen.

| Edition pair                              | Literal | Whole-row links |   Gap | Gap on disjoint spellings, even | Gap with no shared uncommon word |
| ----------------------------------------- | ------: | --------------: | ----: | ------------------------------: | -------------------------------: |
| BBE → Berean Standard                     | 4,004.5 |           4,142 | 4,173 |                           153.0 |                        278 / 383 |
| Berean Standard → American Standard       |   4,311 |           4,362 | 4,364 |                           235.0 |                          44 / 68 |
| Darby → BBE                               | 4,129.5 |           4,260 | 4,280 |                           208.5 |                        303 / 366 |
| American Standard → World English Updated |   4,436 |           4,443 | 4,442 |                           191.9 |                            5 / 9 |

The last pair has a known revision relationship and the literal order already
recovers almost all passages. The size of the gain depends on the editions. They
reuse source texts, proper names and much of the same phrasing.
