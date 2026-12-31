# Reading the checks

These are the full counts behind the [results](README.md). Each row of a text
table is tab-separated. A count divided by the column `count` gives a fraction
of opportunities under that row's comparison. Some opportunities carry
fractional weight. A listed synonym supplies evidence of **some** related use,
including near-synonyms in this extraction. Neither spelling agreement nor a
link attached to one sense establishes that the two words preserve an assertion
in the particular utterance where we found them.

## What changes with the witness?

In the first 410 groups the following counts compare the same 820 chosen pairs
to the mean of the other two assignments. The spelling submitted to the
dictionary is the lowercased or case-folded Mass in the position ledger. We
require that exact spelling in the dictionary, with no further normalization.
The source is the
[English Wiktionary extraction](../../corpus/entries/README.md). Each
relationship type can overlap any other, including its opposite.

| Column    | Evidence                                            | Chosen | Other |
| --------- | --------------------------------------------------- | -----: | ----: |
| heads     | Both spellings have ordinary entries                |    820 |   820 |
| synonym   | Explicit synonym in either direction                |    122 |  11.5 |
| forward   | First spelling lists the second                     |     92 |     6 |
| reverse   | Second lists the first                              |     81 |     6 |
| mutual    | Each lists the other                                |     51 |   0.5 |
| sense     | Synonym attached to a sense                         |     75 |   5.5 |
| expanded  | Include externally marked sources as well           |    155 |  19.5 |
| inflected | Permit one reported change to a base form           |    157 |    25 |
| apart     | Synonym surviving the pairwise spelling check       |    105 |  10.5 |
| antonym   | Antonym                                             |     31 |     4 |
| both      | Both synonym and antonym                            |      1 |     0 |
| kinds     | Coordinate, type, instance, manner or part relation |     33 |   6.5 |
| related   | Related or derived                                  |     45 |     8 |
| forms     | Form of or variant spelling of                      |     30 |   5.5 |

[All the assignments](tables/fixed.txt) use the earlier
[quartet rules](../../bridges/compare.py). The first word of a pair here depends
on the order of the four words. Only in a directed search does `forward` mean
target to proposed source. Reciprocal dictionary links could result from an
editor copying an earlier relationship in reverse. They supply a stricter test
of coverage. The two links need not refer to the same sense.

The broader `inflected` test also accepts a direct synonym edge between distinct
spellings after replacing either or both endpoints by the unique other target
named by unmarked `form_of` links. Two forms of the same word do not qualify on
that basis alone. The `apart` check rejects pairs sharing their first or last
three letters, embedding all of one spelling in the other in order, or aligning
all but at most one letter of the longer. The `distinct` panel applies this to
**all six possible pairs** before comparing assignments. The exact dictionary
queries are in [labels.py](labels.py).

The `share_wins`, `ties` and `share_losses` columns compare the listed-synonym
count of the two-occupant share rule to that of the row's rule **within each
group**. For example, the raw count gives a slight advantage in two groups and
ties in 408. The `picked_syn_x6` and `picked_ant_x6` columns require the same
anchor to have both kinds of alternative available, excluding ambiguous links as
evidence for either. Divide by six to restore fractional credit over ties.

## Follow-up in the original markup

The [source check](../../corpus/entries/markup/README.md) became available after
the main tabulation. We repeated three tests using only plain arguments of
explicit synonym and antonym templates under definitions in English. This check
comes from the **same dictionary**. It reduces dependence on the extractor's
decisions. It misses valid links in more complex markup.

The [literal counts](tables/literal.txt) include **62** explicit synonyms and
**16** antonyms among the 820 strongly supported pairs. The two other
assignments average **four** synonyms and **one** antonym. Nine chosen pairs
have explicit synonym links in both directions. Counting near-synonym templates
too adds one chosen pair. In the 65 answered groups selected before testing
strength, the rule finds zero explicit synonyms out of 130 pairs. Swapping gives
1.5 on average. The open Frame choices cover 90 targets with explicit synonyms
compared to 4.4 under matched replacements.

For the second recursive pass, Brown gives 59 explicit synonyms versus 48.22 for
counting possible origins with 13,305 comparable places. Books gives 47 versus
41.63 of 12,789. Under the stricter matching, the comparisons become 18 versus
19 in Brown and eight versus seven in Books.

## Reusing the same words

[Before selection](tables/full.txt), 475,958 eligible groups gave 101,835
decisive assignments. Among those, 54,515 distinct pairs could receive credit.
For the `distinct` view, divide each pair's assignment weight by the number of
times it was among the six possibilities. Thus, a pair chosen twice in three
appearances contributes two thirds to the chosen denominator. A pair chosen on
every appearance has weight one in that column regardless of how often the
four-word groups reused it.

| View of the decisive groups                  |         Share rule |  Other assignments |
| -------------------------------------------- | -----------------: | -----------------: |
| All occurrences                              |   10,611 / 203,670 |  3,966.5 / 203,670 |
| Average weight per distinct pair             | 468.75 / 10,237.44 | 179.13 / 22,138.78 |
| Exclude groups with the 20 most reused words |    6,076 / 115,896 |    2,096 / 115,896 |

On all 475,958 groups including ties the comparable occurrence counts are 20,539
versus 13,894.5 out of 951,916. The `crossed` comparison for ties takes the
average over the two alternatives for each possible winning choice, then
averages over those choices. A three-way tie therefore gives equal credit
everywhere. The overlapping groups cannot support an estimate of uncertainty
that treats each group as an independent trial.

## Finding partners without a shortlist

The [open proposals](tables/ranked.txt) give each answering target one unit of
weight, dividing it equally across its nominations. The `any_synonym` column
counts each target with one or more witnesses once. A control column averages
five complete sets of replacements from the
[original frequency comparison](../../meaning/open_transfer.md).
[Paired changes](tables/changes.txt) compare all 3,884 targets.

For Frame, 215 of 11,930 individual proposals had witnesses. They covered 198
targets. Keeping only nominations where the other word chose the target in
return gives 103 targets with a witness among 1,630 with a mutual proposal.
There are 102 among 3,632 with a one-way proposal. A target may have both kinds.
The [vocabulary check](tables/scope.txt) is an exploratory follow-up. It counts
all available dictionary partners, including ones with no shared position. It
also records where to find selected examples by entry, sense and link ordinal.

In a second search, a word and its proposed partner each had to be the other's
sole best choice. Their shared frames had two to eight different observed
occupants. They needed at least two such frames. Count those frames as a
fraction of the two words' combined frame counts minus the shared count. Repeat
on the [two halves](../../linked/controls.md) obtained by hashing entire
case-folded utterances. The [table](tables/halves.txt) keeps **both
orientations** for every mutual first choice. Dividing the full counts by two
gives 83 listed synonyms among 1,226 pairs and 96 among 1,195 in the other half.
The 287 pairs proposed by both halves have 37 listed synonyms, 23 antonyms and
two bearing both marks.

Restrict to directed choices that admit an alternative. Compare to the strongest
other partner for the same target, splitting ties. Separately replace the
proposed partner by each other eligible first choice in its power-of-two
occurrence band, excluding the target itself. Average over eligible
replacements, holding the target fixed.

| Half | Directed choices with another candidate | Chosen | Strongest alternative | Eligible for exchange | Chosen | Exchanged |
| ---- | --------------------------------------: | -----: | --------------------: | --------------------: | -----: | --------: |
| 0    |                                   2,011 |    145 |                    63 |                 2,451 |    166 |      1.28 |
| 1    |                                   1,994 |    169 |                  77.5 |                 2,389 |    192 |      1.14 |

Requiring alphabetic words of at least three letters and the spelling screen
leaves 57/812 and 63/801 listed pairs in the two halves. These are repeated
checks on related material. They measure recovery of documented links, with no
fixed ratio of unrecorded ones implied.

## Recursive additions

[All passes](tables/passes.txt) list the observed links by exact pass under
`raw`, including pass zero for links still unchosen. In the matched comparisons
pass three pools **all later additions** starting at three. Guard 1 requires
[the extra one-eighth overlap](../../reciprocity/align.py). The opportunity
comparisons follow [the earlier design](../../reciprocity/scale.md). They count
the number of possible unchanged origins without requiring the other two
endpoints to be linked. The partial check also matches a band for the count with
active endpoints. Both must appear in some first-pass link. Strict adds bands
for the number of such endpoint pairs and the sum of the products of their
first-pass partner counts. All bands use 0, 1, 2–3, 4–7 and so on.

| Panel                                       | Corpus | Places | Recursive | Count possible origins | Common signed neighbors |
| ------------------------------------------- | ------ | -----: | --------: | ---------------------: | ----------------------: |
| Second pass, partial                        | Brown  | 11,150 |        85 |                  70.71 |                   78.63 |
| Second pass, partial                        | Books  |  9,904 |        80 |                  73.85 |                   76.40 |
| Second pass, exclude 20 most frequent words | Brown  |  9,372 |       100 |                  86.78 |                   87.78 |
| Second pass, exclude 20 most frequent words | Books  |  9,920 |        99 |                  87.14 |                   93.06 |
| Second pass, guard 1                        | Brown  |  1,803 |        44 |                  42.50 |                   37.53 |
| Second pass, guard 1                        | Books  |  2,675 |        53 |                  42.12 |                   54.09 |
| Passes three and later, guard 0             | Brown  |  3,554 |        23 |                  17.40 |                   15.55 |
| Passes three and later, guard 0             | Books  |  2,840 |        12 |                  16.74 |                   13.69 |

The `retained` and `retained_synonyms` columns show how many original choices
and explicit links survive on average when an alternative fills the same quota.
For example, counting possible origins on the main Brown comparison retains
9,165.03 of 13,305 choices with 70.84 of the 103 links. Thus the difference
between 103 and 89.78 witnesses comes from about 4,140 changed selections. The
checks with stricter matching are much smaller and address a different subset.

## Actual sentences and transfers

[Earlier readings](tables/readings.txt) concern a specific exchange in an
utterance (A) or in an available book passage (B). Fewer exchanges received book
readings. A strict agreement there requires agreement from both earlier readers
as well. The agents share a model family and could know dictionary material.
These ratings describe the readings in
[the earlier study](../../bridges/meaning.md). They play no role in finding
links.

[All placement comparisons](tables/placements.txt) use the original directed
offers. Sign 1 means a following word and −1 a preceding word. To control for
which donor supplied the offers, take only donors with both kinds of recipient,
keeping all offers fixed. The comparison across recipients counts how often
those exact positions subsequently occurred in at least two later books. Where
several recipients carry the same kind of link, average their answers. The
`band` check also requires the recipients to fall in the same early-book
frequency band.

- For 66 donors offering 310 following positions, synonym-only recipients gained
  182 confirmations against 107 for unmarked recipients. Among those donors the
  first group did better 40 times and worse ten times, with 16 ties.
- For the preceding position the corresponding counts are 183 versus 115 of 305
  and 38 wins, 15 ties and 13 losses.
- Antonym-only recipients also gained confirmations. On the following side they
  gave 31 versus 25 of 73 positions, on the preceding side 45 versus 28.5 of 75.
  Only two matched donors could compare synonyms to antonyms directly.

Book positions and vocabulary eligibility here come from the original
[training and confirmation sets](../../bridges/README.md), which could include
reference works or repeated passages. The main pairing itself uses positions in
Tatoeba. Independent sourcing of proposed pairs and of the external checks does
not guarantee disjoint authors or utterances.

## Reproduction and audit

From the repository root, first prepare the
[English corpora](../../corpus/README.md), including the Brown and Books
training splits, the [bridges files](../../bridges/README.md) through
`probe --confirm`, and the [English entries](../../corpus/entries/README.md).
Use Python 3.12 or later. The six derivation runs require only the position
studies. No dictionary need be present for them.

```sh
set -e
P=ai/training/lexicon/observations
O=tmp/symbols/lexicon/observations
for mode in ranked brown books quartets half0 half1
do
  python3 -m ai.training.lexicon.observations.derive "$mode"
done
sha256sum -c "$P/before.sha256"
sha256sum -c "$P/scoring.sha256"
python3 -m ai.training.lexicon.observations.report
python3 -m ai.training.lexicon.observations.scope > "$O/scope.txt"
python3 -m ai.training.lexicon.observations.audit
sha256sum -c "$P/tested.sha256"
python3 -m unittest ai.training.lexicon.observations.test_observations
```

[The first manifest](before.sha256) fixed the hypotheses, dictionary rules and
[plan](plan.md) before looking up labels. [Scoring](scoring.sha256) records the
final tabulation code. The first tabulation stopped when it required the target
inventories for separate neighbors and joint frames to agree. Three targets
(`los`, `angeles`, `talb`) have no positive shared frame. We counted them as
unanswered in the all-target comparison. In the per-target table `count` remains
the number with a nomination. We also removed an aggregate labeled as if every
mixed group had two other assignments. Only 65 groups have a unique choice, and
their comparison was already in `mixed/unique/crossed`. No hypotheses or
dictionary decisions changed.

[The audit](audit.py) bypasses the database and scans the original extracted
English JSON. It reconstructs both orientations of the decisive assignments from
the old four-word files. It also rebuilds the second-pass quotas in each corpus
using the original matching code. These counts agreed. We replayed the
tabulation on Python 3.14 and 3.12 and checked the
[table digests](tested.sha256).

For the additional markup comparison first follow the
[source instructions](../../corpus/entries/markup/README.md). Then check the
additional results and compare the local files with all saved tables.

```sh
python3 -m ai.training.lexicon.observations.literal > "$O/literal.txt"
sha256sum -c "$P/literal.sha256"
for f in "$P"/tables/*.txt
do
  cmp "$f" "$O/${f##*/}"
done
```
