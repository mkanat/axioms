# The missing word can go anywhere

If we supply “in” and “village”, can a writer discover a third word in a
paragraph and put all three in the right order? There is no gap to fill. The
completed row has a known length. One question asks which Mass to add, the next
how to order the result.

**Forcing a move hurt overall in development.** Many short rows are familiar. A
strong clue is whether an earlier filling is present in the current paragraph.
But where a complete short multiset was new, knowing where a word usually occurs
relative to another produced thousands of exact descriptions that literal reuse
could never supply.

## Try four invented observations

Two of the [four pairs](../example.tsv) use the short descriptions “Village in
Niran” and “Village in Elden”. Each paragraph has the missing name one place
after “in” and two places after “village”. This is a small example of
[Mobility seen from two origins](../../../../symbols.md#3-changing-the-origin).
Run from the repository root with Python 3.13 and g++.

```bash
uv run --no-project --python 3.13.15 python -m ai.training.descriptions.order.ask \
  --pairs ai/training/descriptions/order/example.tsv \
  --paragraph 'Aren is a hill village in Talora.' \
  --words 'in village' --missing
```

The literal evidence ties on `elden` and `niran`. In the new paragraph both
displacements point to `talora`. The positional rule adds it to the supplied
words, yielding the sorted multiset `in talora village`. An independent
[order reader](../) then gives **village in talora**. The rule reflecting the
signs gives **village in a**. The rule designed to preserve literal answers
gives **village in elden**, a coherent but unsupported description. These four
invented pairs illustrate the calculation. The numbers below come from the
corpus.

With the [training projection](../reproduce.md) available, omit `--pairs` to use
every training pair, or add `--reduced` for the smaller teaching set. For a
different local corpus use one row per observation, paragraph then description
separated by one tab, with no header. Omit `--missing` to try only the ordering
question.

## Separate the decisions

From the [development pairs](../../../corpus/descriptions/), issue one request
per row with two to seven short tokens and at least two distinct spellings. Draw
one distinct spelling uniformly and remove one occurrence. Preserve punctuation
and fold case. Supply the remaining words alphabetically and the full article
paragraph. The answer reader checks that the spelling draw and the entire
supplied multiset are correct. The writer gets no position for the removed word
or its identity.

In each training description try every distinct removal X once. When it leaves
exactly the supplied multiset, count X as an earlier filling. Also ask where the
first X stood in that paragraph relative to the first occurrence of each
supplied Mass A. At each such signed distance require two or more **different**
earlier fillings. In the new article move from the first A by that distance.
Require the first occurrence of the proposed Mass there. The same displacement
must be usable back in the earlier paragraph, where it points back to X.

Give preference to agreement among several origins. Break ties by the number of
earlier observations then the literal counts in the [plan](plan.md). Without a
transferable position, fall back to the literal counts. Always choose a single
spelling, using alphabetical order on remaining ties. Treat a pass as a miss.
The second stage receives only the completed multiset and the positions of its
Masses. It cannot tell which Mass was added. When the spelling is correct, all
sets of best orders must exactly equal the independently saved
[original order replies](../reproduce.md).

## Development

The main comparison uses 5,010,254 teaching pairs. Of 54,676 requests, 54,082
have **no repeated spellings** in the answer. We kept all of these, including
4,689 with no supplied Mass in the paragraph. The table counts exact first
choices. Punctuation counts as a token.

| How the writer chooses a missing word                            | Word right | Whole row right |
| ---------------------------------------------------------------- | ---------: | --------------: |
| Most frequent literal filling                                    |     28,781 |          28,415 |
| Prefer matching its earlier presence or absence in the paragraph |     33,058 |          32,669 |
| Prefer a literal filling present in the paragraph                |     34,664 |          34,317 |
| **Signed displacement** from supplied Masses                     |     30,246 |          29,883 |
| Reflect those displacements                                      |     19,303 |          19,014 |
| Keep absolute distance and pool both signs                       |     29,608 |          29,258 |
| Use only Start as the origin                                     |     21,955 |          21,655 |
| Accept just one earlier filling at the displacement              |     24,713 |          24,462 |
| Permit later occurrences in the new paragraph                    |     30,423 |          30,052 |
| Broaden to all observations of each origin                       |     20,338 |          19,592 |

In the [original comparison](plan.md), adding the signed rule to matching
presence gained 3,442 whole answers and lost 6,228. It forced movement even when
the exact earlier word would have worked. If all Masses had been supplied, the
order reader would have reconstructed 50,558 rows exactly.

### Where did movement help?

For 14,838 requests the full multiset had never appeared in training, in any
order. There was no literal filling that could recover the hidden word. Only
1,320 of these cases admitted a correct signed proposal under the requirement
that the remaining multiset had appeared earlier. The writer recovered 988 words
and 923 complete rows. Its reflected control recovered 59 rows and its unsigned
control 786.

Dropping the requirement on the remaining multiset allows **any** earlier short
row containing A and X to support their displacement in the paragraph. This
broader rule recovered 4,217 missing Masses and **3,604 complete rows** among
the 14,838. It could draw most proposed words directly from the paragraph. Among
these new multisets the missing word was present in 12,347 paragraphs and absent
from 2,491. None of the tested rules can recover it when both the complete
multiset and the paragraph occurrence are missing.

### Choices made after development

The [follow-up comparisons](changes.md) isolate 11,215 descriptions where the
**remaining** multiset itself never arose from an earlier removal. Literal
inference has no proposal at all. In 244 cases the supplied Masses also give no
origin in the paragraph. Count these pages as usual.

| Displacement evidence                                  | Missing Mass right | Whole row right |
| ------------------------------------------------------ | -----------------: | --------------: |
| Any earlier row with the same origin                   |              3,050 |           2,528 |
| Reflect signs                                          |              1,275 |             902 |
| Pool signs at each distance                            |              2,671 |           2,167 |
| Pool every origin spelling at the same signed distance |              2,720 |           2,078 |

The **combined rule** uses broader evidence only for those 11,215 requests.
Everywhere else it prefers a literal filling present in the paragraph. On all
54,082 requests this gives 37,714 correct words and **36,845 complete rows
(68.13%)**. The same inferred words with paragraph evidence removed from the
order decision give 36,602 complete rows. A further experiment allowing signed
transfer when earlier fillings all lie outside the paragraph gains 799 complete
rows and loses 841. We retain both comparisons. These choices follow inspection
of development.

### A different spelling or a different combination?

Of the 14,838 unseen multisets, only **200** had an omitted spelling absent from
every short row used by the writer. The other 14,638 omitted a familiar word in
a new combination. The writer saw the new spelling in 115 supplied paragraphs.
For 85 it had no source for the word at all. All 200 involved different missing
words and different supplied multisets. See the [spelling check](words.md) and
[full counts](results/dev.words.tsv).

| On those 200 omissions                               | Missing Mass right | Whole row right |
| ---------------------------------------------------- | -----------------: | --------------: |
| Signed displacement with the same remaining multiset |                 16 |               9 |
| Broader signed displacement                          |                 26 |              11 |
| Reflect the broader displacements                    |                 25 |              10 |
| Pool both signs at each distance                     |                 21 |               5 |
| Pool all origin spellings                            |                 33 |              10 |

Only 56 of these rows contained letters alone in every short token. The broader
rule recovered ten words and two rows there. The evidence for transferring a
position to a genuinely new spelling is thin. Even when a writer knows where to
find one in a paragraph, it may have little evidence for where to place it in
the short row.

### Two traces

Consider the article about
[The History of Travel](https://en.wikipedia.org/w/index.php?oldid=1346019510).
We supply the words `by richard travel writings`. There are no teaching rows
leaving exactly these words. The broader rule still identifies **jugge** at
paragraph position 23. It uses the first occurrence of each supplied word.

| Origin   | Position | Move | Earlier observations of this move |
| -------- | -------: | ---: | --------------------------------: |
| by       |       21 |   +2 |                           102,863 |
| richard  |       22 |   +1 |                             1,478 |
| travel   |        4 |  +19 |                                11 |
| writings |       17 |   +6 |                                13 |

These counts refer to pairs of positions in earlier paragraphs when the
corresponding words both appeared in the short description too. They are
observations of other occupants. No teaching description contains `jugge`. The
order writer takes the five words and restores **travel writings by richard
jugge**.

On
[The Debt Collector's Due](https://en.wikipedia.org/w/index.php?oldid=1239329760)
the supplied words are `by novel sethi`. The paragraph says “novel of the Indian
author Adhirath Sethi”. Both `of` and `adhirath` have two supporting origins.
The former is +1 from `novel` and −5 from `sethi`, with 14,911 and three
observations. The latter is +5 and −1, with 9,547 and five observations. The
writer takes the stronger sum and picks **of**. This misses the given name.

These are the first successful and first unsuccessful choices under the same
conditions. We required distinct alphabetic short words, an unfamiliar omitted
word present in the paragraph, no literal filling, a choice supported by two or
more origins, and a correct order if the word were supplied. Replay the
[trace](trace.py) from the repository root after the development run.

```bash
uv run --no-project --python 3.13.15 python -m ai.training.descriptions.order.delete.trace
```

Text adapted from the linked article revisions by English Wikipedia contributors
via Wikimedia Enterprise,
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

### Repetition

There are 594 additional requests with repeated Masses. The signed comparison
restores 282 complete rows. Letting each possible omitted position in training
cast a separate vote gives 283. Among the 115 requests where the omitted
spelling remains visible in the multiset the counts are 52 and 53. On the other
479 they are 230 and 230. The initial comparison counts each distinct removal
once per training article. Giving extra chances to repeated Masses had no effect
on the total for the 54,082 requests with distinct words.

### Could the writer distinguish two available words?

In a [separate check](pairs.md) we held the supplied short multiset fixed. We
found 1,473 such development contrasts with different omissions, using each
supplied multiset only once. Only **36** had both hidden words present in both
paragraphs. This matters because presence alone can otherwise pick between the
two recorded words.

On these 36 the broader signed rule found both words in ten pairs and one word
in 17. In nine pairs it found neither. A literal rule preferring earlier
fillings inside the paragraph found one in every pair. The broader rule
distinguished more pairs, but its total was only **37 of 72 words**, against
**36** for the literal rule. Each of the 37 also gave a complete description.
The stricter condition that both words occur exactly once leaves 12 pairs. This
prompted an [additional withholding study](reserve.md).

## Both candidates are present

To find more contrasts we used the same fifth of training set aside for the
[ordering comparison](../), excluding all 3,286 articles used there and all
12,084 remaining rows with repeated short tokens. This left 1,060,361 possible
omissions. After the draw, 809,543 missing words were present in their own
paragraph. Among these we found 1,074 distinct supplied multisets for which
**both omitted words appeared in each of two paragraphs**. We selected just the
first such contrast per multiset. Only five had no earlier filling for that
multiset. [Selection counts](results/reserve.json) refer to this separate
exercise within training.

The same writers see ordinary open requests, with no hint that another article
offers an alternative. Count the 2,148 individual decisions and also ask how
often the writer gets both right. The last two columns compare the number of
right words for the recorded and exchanged assignments. Many assignments tie.

| Choice of missing word                        | Correct words | Both words right | Both rows right | Favor recorded | Favor exchanged |
| --------------------------------------------- | ------------: | ---------------: | --------------: | -------------: | --------------: |
| Match earlier presence or absence             |           879 |                0 |               0 |             12 |              15 |
| Prefer a literal filling inside the paragraph |         1,011 |                0 |               0 |             26 |              27 |
| Signed displacement, same remaining multiset  |           971 |              198 |             196 |            486 |              81 |
| Broader signed displacement                   |           750 |              157 |             157 |            427 |              87 |
| Reflect the broader displacements             |           203 |               24 |              24 |            128 |              67 |
| Pool the signs of the broader displacements   |           570 |              106 |             105 |            322 |              97 |
| Pool the origin spellings                     |           696 |              140 |             139 |            365 |              93 |

The broader rule found both complete rows on 157 pairs, one on 426 and neither
on 491. Its preferred assignment tied on 560 pairs. A literal presence rule can
at most decide which of the two hidden words it always prefers. It can still get
**more individual words right** by making fewer choices outside that pair. The
original signed rule, which requires the remaining multiset to match, retains
much of this advantage while distinguishing the two paragraphs.

If each candidate must occur exactly once in each paragraph there are 449
contrasts. The broader rule recovers both words in 72 pairs and favors the
recorded assignment 176 times against 40, with 233 ties. Keeping only the first
such contrast for each pair of omitted spellings gives 45 both right among 338
contrasts, with 126 favoring the recording, 30 the exchange and 182 tied. The
[full table](results/reserve.pairs.tsv) includes the counts for each control.
This deliberately selected comparison tests whether the paragraph can separate
two words already known to appear. It says little about how often readers will
face that choice.

See the [full scores](results/dev.score.tsv), the
[matched counts](results/dev.pairs.tsv) and
[reproduction guide](../reproduce.md).
