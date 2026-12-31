# How much of a name should we write?

The prefix `The Treachery of Images was painted by` elicited **René**. The
[previous procedure](../subjects/README.md) had the right article and the right
place in the article. It stopped too soon. In 89 other articles `René Magritte`
appears as a Collection. None contains the reverse. This matters because
`Magritte` only occurs 464 times. The program continued with **Magritte**.

We tried the same rule on 160 subjects, with two different prompts requesting
the same answer. It restored 11 complete names without losing a correct one.
Simply continuing through capital letters restored 12. The larger problem was
**which name to start**. The same system got 59 of 160 right with the first
phrasing and only 15 with the second. Just nine subjects got both.

## What stayed fixed?

An earlier audit of [100 factual continuations](../subjects/atlas.tsv) revealed
incomplete names. We used those as development for this study. Four new writers
independently prepared [320 prefixes and keys](questions.tsv) and
[160 sources](sources.tsv). The two consecutive requests for each subject retain
the same name and seek the same reference, changing the wording. For example,

- `Bruce Lee was born in the city of`
- `The city in which Bruce Lee was born was`

Each prompt goes in alone, with no indication of the subject boundary, the class
of answer or the existence of the other phrasing. The prescribed wording pairs
vary across six groups. They are clustered observations. We fixed
[the comparison](plan.md) and recorded separate prediction digests from files
with the answers withheld before opening the keys. Fresh runs from the published
files gave the same results. There are 153 distinct reference strings after
tokenizing and folding case, 46 occurrences of an earlier answer and zero
repeated earlier prompts. The earlier set contains the 380 prompts used by the
description and subject studies.

We use the same two [overlapping Wikipedia sources](../corpus/README.md) and the
same exact folded scoring. One alternative spelling, omitted accent, different
level of specificity or middle initial can change the score. A city and an
institution can share a name, and architectural credit can involve several
people. The references express one intended completion.

## Extend the proposed Collection

Run the [subject procedure](../subjects/run.py) first. Only for a name drawn
from the subject's introduction can we continue from its position. Otherwise
retain its fallback. No extension may move the beginning, remove part of the
answer, include punctuation or take the total past four words.

For each longer interval at the same position, count **other rows** in which the
entire interval occurs in the given order. Each row counts once. Compare this
with the number of **occurrences** of each endpoint anywhere in training. This
is our test of whether a Collection has a recurring position internally, as in
[Similarity from Symbols](../../symbols.md). We call the interval supported if
at least two other rows witness it and their number is at least a tenth of the
rarer endpoint's frequency. Take the longest supported interval ending in a
capitalized word. Intermediate words can be lowercase.

The 10% threshold is a choice we explored on development. It missed `New Albany`
for William Faulkner. There were 210 witnesses, with 7,801 occurrences of
`Albany`. For `New Orleans` the counts were 10,434 and 16,339. A rule using only
capitals accepted both. The choice of which interval to **extend** always uses
the supplied title inventory, even when the extension itself uses only
positions.

## Results

A change that replaces a wrong answer with another wrong answer counts as a
change. Gains and losses compare with keeping the original answer. All methods
use the same 320 prompts, with 160 opportunities to get both right.

| Decision at the chosen place            | 2023 right | 2026 changed | 2026 gains | 2026 losses | 2026 right | 2026 both |
| --------------------------------------- | ---------: | -----------: | ---------: | ----------: | ---------: | --------: |
| Keep original                           |         45 |            0 |          0 |           0 |         63 |         6 |
| Truncate every answer to one word       |         35 |          127 |          0 |          21 |         42 |         4 |
| Extend as far as possible               |         47 |           89 |         10 |           7 |         66 |         9 |
| Consecutive capitals                    |         52 |           54 |         12 |           0 |         75 |         9 |
| Final capital                           |         52 |           68 |         12 |           0 |         75 |         9 |
| Known title                             |         48 |           57 |         12 |           1 |         74 |         9 |
| Two other rows                          |         49 |           82 |         10 |           6 |         67 |         9 |
| Two rows and 50% of rarer endpoint      |         48 |            9 |          6 |           0 |         69 |         7 |
| Two rows and 10%                        |         52 |           38 |         11 |           0 |         74 |         9 |
| Two rows and 1%                         |         51 |           65 |         12 |           2 |         73 |         9 |
| Two rows and 10% of both endpoints      |         46 |            8 |          4 |           0 |         67 |         6 |
| Reverse the whole interval for 10% test |         45 |            1 |          0 |           0 |         63 |         6 |
| **10% and final capital**               |     **52** |       **31** |     **11** |       **0** |     **74** |     **9** |
| 10% and known title                     |         48 |           30 |         11 |           0 |         74 |         9 |

In 2026, 14 original answers were strict beginnings of the intended answer. Only
twelve were extendible to the correct name at that spot. The two `New` errors
for Truman Capote and Lake Taupō required a different spot or another row. The
primary rule corrected 11 of those twelve. These endpoint errors are a small
fraction of the 257 original misses. In 2023 seven of eight short answers were
reachable, and the primary rule got all seven. The comparison with capitals
gives **no evidence of a gain from the additional position test** here.

| 2026 group                           | Prompts | Keep original | Capitalized and supported | Consecutive capitals |
| ------------------------------------ | ------: | ------------: | ------------------------: | -------------------: |
| Paintings or sculptures              |      40 |             4 |                         5 |                    5 |
| Buildings                            |      40 |             4 |                         4 |                    4 |
| Birthplaces                          |      80 |             6 |                        11 |                   12 |
| Campuses                             |      40 |            20 |                        23 |                   23 |
| Successors                           |      40 |             0 |                         0 |                    0 |
| Landmarks                            |      80 |            29 |                        31 |                   31 |
| One-word reference                   |     132 |            42 |                        42 |                   42 |
| Longer reference                     |     188 |            21 |                        32 |                   33 |
| Reference absent from earlier panels |     274 |            48 |                        59 |                   60 |

### Why was the wording so important?

The position test used to **start** an answer requires evidence of the last two
words of the prompt immediately followed by the whole proposal. The evidence
needed to start the right answer changes radically across phrasings.

| 2026 evidence, out of 160 per column                | First | Second |
| --------------------------------------------------- | ----: | -----: |
| Selected title matches the writer's subject         |   131 |    135 |
| Correct answer occurs in the selected opening       |    92 |     97 |
| Correct answer ever followed final two prompt words |   127 |     20 |
| Subject rule activated                              |   140 |     40 |
| Exact after extension                               |    59 |     15 |

In 152 pairs the same subject row won both times. In **55 of those pairs** one
phrasing succeeded and the other failed. The older source showed the same
imbalance (121 vs 20 after the last two, 40 vs 12 exact). The introduction and
the right words were often available. Their alignment on the last words of the
request rarely survived the change in phrasing.

No complete prompt plus answer occurred in either training index. Of the 74
correct answers on the newer source, 62 followed the final three words in some
training row, including 7 of the 11 improvements. All eleven had followed the
last word somewhere. We have evidence for selecting a familiar Collection for a
new prompt. We have little evidence for assembling wholly new names.

## Reproduce

Follow the [subject setup](../subjects/README.md#reproduce) through the position
indexes and initial letter counts. Run from the repository root.

```sh
python3 -m ai.training.names.run --ask 'The Treachery of Images was painted by' 'William Faulkner was born in the city of'
python3 -m ai.training.names.run --dev
python3 -m ai.training.names.score --group dev --source structured
for source in encyclopedia structured
do
  python3 -m ai.training.names.run --source "$source"
  python3 -m ai.training.names.audit "$source"
done
python3 -m ai.training.names.score
python3 -m unittest ai.training.names.test_run
```

Label-free file digests in `tmp/symbols/whole_names/` from the masked runs,
verified again on the scored runs, are

```text
242aec8077b5f7c9e2628f295974d204d0d40b01fed25aa36d97e9a87ad07461  encyclopedia-test.tsv
8a2d76f3b47987cfbbf4c0de3ce7c252ebe29bed08b07fd8bfa26a11786d3677  structured-test.tsv
```
