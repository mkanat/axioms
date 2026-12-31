# What can a change of wording teach us?

An English Wikipedia paragraph changed from “one day **before** the fire” to
“one day **after** the fire.” Every other word and punctuation mark in the
matched paragraph stayed the same. In another article “Rist dances **before** a
camera” became “Rist dances **in front of** a camera.” The same evidence about
position can accompany a reversal of the claim or help us recognize a related
expression.

These are selected training examples from Wikipedia contributors,
[Fort Nez Percés](https://en.wikipedia.org/w/index.php?oldid=1329751327) and
[Pipilotti Rist](https://en.wikipedia.org/w/index.php?oldid=1352199232). The
corresponding [2023 and 2026 source rows](../../corpus/revisions/README.md) are
3154495 → 19693800 and 1476279 → 40263273. The excerpts above compare the two
versions and mark the changed spans. Source text is available under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

The [reserved comparisons](test.md) cover exact rewriting, references, blind
substitutions and borrowing a partner's positions. The [archive](STATUS.md)
includes all five sets of returned judgments.

## From Mass to a possible Meaning

[Similarity from Symbols](../../../symbols.md#a-recursive-process-for-learning)
suggests using Mass to discover Mobility, inferring Meaning from Mobility, and
using that Meaning to learn more about Mobility. Here is how we tested those
steps.

1. **Use a paragraph as the containing Collection.** Identify an interval by two
   unchanged words on each side in two versions of the same paragraph. Let one
   to three words occupy it. Measure the positions on the left from the start of
   the interval and those on the right from its end.
2. **Compare repeated occupants.** For X and Y, count different articles where
   one replaced the other. Also ask whether they share third occupants Z. Make
   an indirect proposal only if no X and Y exchange was observed and the two
   exchanges with Z can be witnessed on four different pages.
3. **Check what the connection means.** Compare these proposals with overlap of
   signed positions in ordinary unchanged paragraphs on separate training
   articles. Use the same candidates for both rules. Save all choices before
   consulting the independent dictionary or editorial references.
4. **Try to use the proposed partner.** Ask whether Y's ordinary positions
   predict previously unseen positions of X. Separately test the assignment of
   changed expressions to their originals and supply the likely replacement when
   the site of a change is known.

An observed [position](../../../symbols.md#position-vs-mobility) identifies one
place a word occurred. Repetitions suggest places it can occupy. For example, we
can count mentions of “station” at −1 relative to “will be,” or shift the origin
to “station” and record a possible first word of the expression at +1. A longer
expression has its own right edge. In “will be fully” the word “fully” is at +1
relative to that edge and at +2 relative to “will.” Measuring from both edges
lets a change in width preserve both immediate neighbors.

The tests of [Meaning](../../../symbols.md#similarity-of-meaning) ask different
questions. Two words can be closely related and still have opposite force.
Sharing a reference, receiving a dictionary label, making the same claim in one
passage and being the editor's actual choice each provide different evidence. We
test the proposed partner's usefulness in further construction even when none of
the first three outcomes is available.

The [training inventory](results/training.txt) contains 31,396,804 aligned
paragraph pairs. Of these, 9,618,350 differ. The two-sided search found
7,434,095 unambiguous nonconflicting intervals. It retained **2,447,347**
alphabetic exchanges, including 831,939 involving a multiword Collection and
694,288 changing width. A further spelling screen requiring at least four
letters on each side and no shared three-letter run retained 805,794. The
initial screen excluded 1,010,761 intervals involving a digit.

| Evidence                                                |      Amount |
| ------------------------------------------------------- | ----------: |
| Different directly observed unordered pairs             |     882,181 |
| Observed on two or more different pages                 |     135,643 |
| Both directions witnessed on separate pages             |      61,972 |
| Different indirect proposals                            |     792,025 |
| With at least two different shared substitutes          |      49,593 |
| Unchanged comparison paragraphs on other articles       |  15,301,919 |
| Positions in those ordinary paragraphs                  | 947,702,202 |
| Retained ordinary uses, at most 64 pages per expression |  21,098,294 |

Only locally anchored changes are visible to this search. Two independent pages
can reflect the same author or editing convention. Different extraction
procedures also produced some differences between snapshots.

## Can the exchanges separate a synonym from an opposite?

For every X with both a listed synonym and an antonym among its proposed
partners, compare every such pair. Give a tie half credit, average within X and
then across X's. The control counts distinct words at the same signed offsets in
the two ordinary samples. Remove every shared article from both samples first.
The [dictionary](../../corpus/entries/README.md) is used for checking already
recorded preferences.

| Comparison                                                               | X's | Choices | Exchange evidence | Signed overlap |
| ------------------------------------------------------------------------ | --: | ------: | ----------------: | -------------: |
| Direct, all                                                              | 353 |   1,201 |            56.14% |         46.28% |
| Direct, both labels on one extracted sense                               | 143 |     345 |            55.00% |         49.51% |
| Direct, both also marked at one source definition                        | 124 |     278 |            55.91% |         49.82% |
| Direct, strict spelling                                                  | 147 |     482 |            55.07% |         52.38% |
| Direct, match ordinary frequency and other partner counts within twofold | 113 |     221 |            62.63% |         50.42% |
| Direct, no reuse of terms                                                | 191 |     191 |            54.19% |         47.91% |
| Indirect, all                                                            |  69 |     211 |            46.19% |         51.21% |

Direct page count beat the signed control for 151 original terms and lost
for 105. With strict spelling separation those counts fell to **56 and 54**. The
direct rule won fewer individual comparisons overall (529 against 541), but tied
far more (252 against 78) and lost fewer (420 against 582). The indirect rule
tied on 128 of 211 comparisons. The gap in the first row is sensitive to which
spellings and which actions on ties we allow.

The [entry for before](https://en.wiktionary.org/w/index.php?oldid=92528813)
illustrates both outcomes. Definition lines 30 and 356 in the
[archived markup](../../corpus/entries/markup/README.md) each mark a synonym and
an antonym. All four pairs below pass the strict spelling screen.

| Alternative | Listed relation in that sense | Exchange pages | Shared signed positions |
| ----------- | ----------------------------- | -------------: | ----------------------: |
| in front of | Synonym, line 30              |             44 |                      16 |
| behind      | Antonym, line 30              |              1 |                      25 |
| previously  | Synonym, line 356             |             26 |                      21 |
| after       | Antonym, line 356             |             98 |                      18 |

The two rules favor different alternatives in each sense. Even requiring both
directions would keep **before** and **after**. We found 39 pages in one
direction and 59 in the other, with 81 different pairs of immediate neighbors in
total. In 36 articles the rest of an exchanged paragraph was identical.

Four more **selected training examples** survive strict spelling separation. All
appeared in both directions. Even after excluding every interval with a digit, a
number written in letters can change. A single article can contain both
directions, so the two direction counts can add to more than the number of
articles.

| X and Y          | Articles | X → Y | Y → X | Articles with an otherwise identical paragraph |
| ---------------- | -------: | ----: | ----: | ---------------------------------------------: |
| twelve, thirteen |      149 |   118 |    31 |                                             50 |
| former, current  |      680 |    27 |   655 |                                            299 |
| east, west       |      338 |   188 |   177 |                                            140 |
| never, always    |        2 |     1 |     1 |                                              1 |

Coverage is narrow. Of 783,096 source terms, direct page count issued 696,553
unique positive choices. Only 2,222 could be checked against either dictionary
label, of which 2,132 were listed synonyms and 90 were listed opposites. This
ratio describes the checked choices only. See the
[direct](results/dictionary.arcs.choices.txt) and
[indirect](results/dictionary.pathways.choices.txt) results and
[independent reconstruction](recheck/README.md).

## Why check the boundary distances separately?

One of many initial diagnostics did better on the dictionary when it counted
exchanges where the distance from Start had also changed. A
[separate follow-up](offsets/README.md) fixes the number of exchanges and the
original signed overlap exactly. It compares change of distance, change of words
elsewhere with fixed distances and an isolated substitution. It also reserves a
disjoint set of readings.

## How much text did the writer need?

The [development comparison](size/README.md) kept every known alternative, every
frequency and all 25,324 questions fixed. It revealed the four positions around
exchanges on progressively more training articles. Using positions **cost**
187–269 exact answers with 1% visible. It gained 501–663 with a third visible
and 1,013 with everything visible. In the last comparison, cases with at least
two articles reaching the winning match count contributed 916 of the net gains.
These figures describe these particular questions and this rule. A
[separate comparison](witnesses/README.md) checks how much of that difference
survives when both alternatives had similar opportunities to appear.

## Reproduce or inspect a proposal

The [plan](plan.md), [reading procedure](reading_protocol.md) and
[count table guide](results/README.md) define the decisions. The
[commands](reproduce.md) include independent implementations of the alignment,
ordinary comparison, [writer](verify/README.md) and
[dictionary check](recheck/README.md).

After training, these commands show evidence and try the conditional writer.

```sh
python3 -m ai.training.revisions.meaning.lookup before after
python3 -m ai.training.revisions.meaning.suggest 'it happened [prior to] the vote .'
```

Square brackets declare which words are assumed to change. The writer uses their
old spelling and just two exterior positions per side. These
[six worked examples](examples/README.md) show competing answers, their
strongest witnesses, and occasions when neither answer recovered the change.
