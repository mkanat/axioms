# Can this much text teach us a rule?

**Yes for some local choices. We still lack a procedure for putting the rules
together into a sentence grammar.** On the same English data where the
[continuation experiment](../size.md) recovered zero multiword endings, a search
through thousands of word pairs put `a/an` first every time. Give the system a
noun and a choice between `is` and `are` and it also learns something useful.
Put a second noun between the subject and the verb and it systematically goes
wrong.

[Plan written before scoring](constraints_plan.md) ·
[Test program](constraints.py) · [Column results](results/contrasts.tsv) ·
[Noun swaps](results/agreement.tsv)

## What did the system find by itself?

Take every word as an origin. List the different words one place to its right.
Count how many start with each sign. Compare every two origins with at least 20
different neighbors each. A sign votes for whichever origin has the higher
fraction of neighbors starting that way. Repeat to the left with final signs.
This combines [Mobility columns](../../../../symbols.md#1-similarity-by-column)
with alignment by the [Mass of a word part](../order.md). The choice of
threshold, fractions and ranking is experimental.

Give a correct choice one point and a tie half. Rank by the average of the two
origins' scores on their own lists, so always choosing one scores 50%. Freeze
the pairs and votes before opening the held group. For each origin count each
distinct held neighbor once per fold, excluding words previously seen in this
column of **either** origin. A word can occur on both held lists.

In each of five [35,069-word samples](README.md), train five times, withholding
one document group each time. Each run thus sees about 28,000 words. With the
original sentence divisions there were 3,403–6,903 eligible pairs on the right.
**All 25 searches selected `a/an`.** In 20 runs the signs favoring `an` were
exactly `a e i o u`. Five added `h`. This is a spelling approximation to a
choice English speakers make by sound. It cannot distinguish `an hour` from
`a house`. The search also selected this pair in all 25 runs cutting English to
the manuscript's line lengths.

### Does the choice transfer?

The following check restores the original adjacency before punctuation and other
tokens were removed. Brown's tags identify uses as articles (`AT`) or common
nouns (`NN`, `NNS`) immediately before the verb. Only the examiner reads the
tags. Grade against what was written, even if the adjacent noun is not the
subject. Pool the counts for each alternative, then average the two percentages.
The range repeats this within each of the five disjoint samples.

| Choice     | Held neighbors per side | Facing sign | Sample range | Opposite sign | Entirely new words only |
| ---------- | ----------------------: | ----------: | -----------: | ------------: | ----------------------: |
| `a/an`     |             2,298 / 512 |      98.10% | 96.36–99.15% |        54.17% |                  98.73% |
| `is/are`   |               585 / 331 |      74.82% | 70.42–79.82% |        48.87% |                  78.71% |
| `was/were` |               402 / 248 |      83.64% | 80.12–85.54% |        49.11% |                  84.07% |

We named both verb pairs ourselves. `is/are` ranked 353–2,596 and `was/were`
ranked 100–1,542 in the leftward searches. Knowing which question to ask made a
substantial difference. Even the article result says nothing about when to
introduce an article or which noun to write.

## Which noun controls the verb?

Give the system `is` and `are`, each to be used once. For example, compare
`The key ___` and `The doors ___`. Then try the same assignment in
`The key near the doors ___` and `The doors near the key ___`. The words in
common cancel in comparing the two assignments. Repeat with `was/were`. These
are constructed tests of number agreement. We provide the templates and do not
check the sense of the resulting phrases.

Use held singular and plural common noun spellings, dropping ambiguous numbers
and any noun seen one or four places before either candidate. Pair the two lists
in hash order without replacement within each fold and verb contrast, stopping
when the shorter list runs out. Score each pair once. For each position compare
its vote in the two slots. In the longer example the nearest noun has switched
places, so the margin is the distant margin minus the original short margin.

| Evidence                           | Assignments | Simple | Distant noun alone | Both nouns |
| ---------------------------------- | ----------: | -----: | -----------------: | ---------: |
| Final sign                         |      11,693 | 93.55% |             76.72% |     33.28% |
| Final sign, both nouns unseen      |       2,912 | 93.36% |             77.34% |     34.20% |
| Final sign, same on both nouns     |         472 | 50.00% |             50.00% |     50.00% |
| Other immediate Mobility positions |      11,693 | 56.93% |             49.42% |     45.36% |

For the last row replace the final sign with every distinct signed immediate
position the noun occupied in training. Each votes by its fraction among the
candidate's neighbors, and the majority gives the noun's vote.

The distant column carries information. **We supplied the correct position** in
the middle score. When both positions vote equally, 6,640 of 11,693 assignments
tie and the score falls below 50% in every sample. The 472 identical endings
always tie in the simple spelling test. These results locate two gaps. We need
evidence for which position governs the choice and a way to distinguish roles
when spelling alone cannot.

## What transfers in Voynich?

For each direction keep the ten highest ranked pairs in each fold. Average the
two sides within each pair and then average across pairs and folds, omitting
cases with no fresh test neighbor on one side. Here all observations use the
original experimental layouts without tags. The opposite edge control reads the
other end of the same neighbor.

| Text                            | Neighbor | Scorable pairs | Winner alone | Top ten | Opposite edge | Other origins |
| ------------------------------- | -------- | -------------: | -----------: | ------: | ------------: | ------------: |
| English sentences               | right    |        243/250 |       95.96% |  82.75% |        61.91% |        46.26% |
| English sentences               | left     |        222/250 |       63.68% |  64.63% |        52.68% |        54.14% |
| English cut to length           | right    |        245/250 |       96.48% |  84.22% |        62.05% |        47.29% |
| English cut to length           | left     |        232/250 |       64.84% |  64.02% |        50.59% |        54.50% |
| Voynich                         | right    |          48/50 |       56.62% |  57.43% |        55.07% |        64.75% |
| Voynich                         | left     |          47/50 |       90.46% |  86.70% |        50.52% |        88.45% |
| Voynich ambiguous spaces joined | right    |          50/50 |       55.03% |  61.71% |        58.06% |        67.66% |
| Voynich ambiguous spaces joined | left     |          50/50 |       87.27% |  83.97% |        50.18% |        84.38% |

The final column is a follow-up after seeing the results. Retain the selected
pairs and test cases. Remove both origins from the training evidence for the
vote. For each candidate pool the distinct neighbors of **other** words with the
same sign facing the space. For example, given `air` versus `qokam`, read the
last sign of the preceding word. Learn its vote from words preceding other `a…`
and `q…` forms. This still works well in Voynich. English `a` and `an` end
differently, but other words ending that way do not reliably inherit their
behavior.

The Voynich leftward result is concentrated. In 32 of 50 selections one
candidate is `am`. Only 15 pairs have at least five fresh examples on each side.
Those score 83.58% against 50.91% for the opposite edge. Folds reuse training
data, and the same held neighbor may serve many pairs. The two space conventions
also share most boundaries. We have evidence of a relationship across a
transcribed gap. This cannot establish what kind of boundary it is, whether the
words have the same function, or what they mean.

The [alignment follow-up](../similarity.md) uses these contrasts to look for
relationships between the words occupying a shared position.

## Reproduction

Use the [same prepared inputs](README.md#reproduction) and the original
checksum-verified Brown archive in `tmp/symbols/raw/brown.zip`. The checker
verifies the exact words of every excerpt. Run from the project root.

```sh
python3 -m unittest ai.training.voynich.construct.english.test_constraints
python3 -m ai.training.voynich.construct.english.constraints
```

In the column table `checked` uses original adjacency and tags. `blind` records
the ordinary search and named comparisons. `surrogate` uses the substitute
origins with the original ranking. `inner` and `outer` are the facing and
opposite signs. The score is `(wins + ties/2) / n`. The noun table records both
verb contrasts separately. Samples start at zero.
