# Same beginning, different ending

Give the writer a full utterance and the beginning of another. Ask it to finish
the second so it says the same thing. Here are two
[author-written probes](fern.tsv) with an invented name. The writer had never
seen that name.

| First utterance                          | Given beginning | Writer supplied                    |
| ---------------------------------------- | --------------- | ---------------------------------- |
| Nelra doesn't have any clean socks left. | Nelra has       | **no** clean socks left.           |
| Nelra must leave before the sun rises.   | Nelra has       | **to** leave before the sun rises. |

The first answer was difficult even with those clues. In 130 different full
English frames, `has` occupied the position of `doesn't have`. This would give
_Nelra has any clean socks left._ Only 79 frames supported exchanging the
**Collection** `doesn't have any` for `has no`. But these forms shared a much
larger fraction of their uses, $79/1636$ against $130/50276$. That comparison
supplied the missing `no`. In the other question, 75 frames supported exchanging
`must` for `has to`. Keeping the very same beginning and changing what was being
said reversed which completion made sense.

**Only one of 40 independently written pairs came out exactly right on both
lines.** This was that pair. In another, _Lenvi is older than Sovin._ and _Sovin
is_ gave _Sovin is older than Sovin._ No exchange was found, so the writer kept
the source after `is`. Merely getting plausible English words in the next
positions can lose the assertion altogether.

## What could be supplied?

We used the [Tatoeba component split](../../corpus/tatoeba.md) under
[CC BY 2.0 FR](https://creativecommons.org/licenses/by/2.0/fr/). The writer
observed only 1,635,630 English training rows. Given an English source, we kept
the first two words of a linked English utterance whose first two words differed
in **at least one** place. We gave no choices, expected length, IDs or reference
links. The source itself is a strong clue. This tests conditional completion
with a supplied restatement goal.

The [design](design.md) excludes all 8,913 test components used in the
[earlier comparisons](../README.md). One directed question per remaining
eligible component per panel. None of the 5,357 selected source and target texts
appeared verbatim in training after case folding. Direct English links and other
pairs sharing a translation in at least two languages can involve some of the
same components. Keep the results separate.

The table counts **exact entire endings**, through all punctuation, accepting
any qualifying linked target of that source with that beginning. We folded case.
The three rows for each panel divide the total according to what copying alone
could have done with a perfect choice of cut.

| Reference endings            | Questions |   Correct |
| ---------------------------- | --------: | --------: |
| Direct, any                  | **1,251** | **1,021** |
| Same cut as the prefix       |       290 |       287 |
| Source suffix at another cut |       541 |       516 |
| No source suffix works       |       420 |       218 |
| Indirect, any                | **1,407** |   **668** |
| Same cut as the prefix       |       403 |       382 |
| Source suffix at another cut |       265 |       205 |
| No source suffix works       |       739 |        81 |

**When does the writer have to contribute a new word?** Require every accepted
ending to contain some lexical Mass absent from the entire source and visible
beginning. Count the minimum number of such positions across accepted endings. A
token starting with a letter or digit counts as lexical.

| Required new positions          |      Direct |   Indirect |
| ------------------------------- | ----------: | ---------: |
| One                             |     153/235 |     66/377 |
| Two                             |        9/36 |      6/133 |
| Three or more                   |        0/22 |       0/92 |
| **Any new**                     | **162/293** | **72/602** |
| Any new, no apostrophe anywhere |        9/58 |     42/319 |
| Any new, no row owned by CK     |       18/85 |     29/302 |
| Any new, no near training row   |       41/91 |      6/150 |

The last three checks each select from “Any new.” A near row matches a source or
reference except for at most one gap with zero to two tokens per side. Deeper
checks show how much the direct result depends on a handful of common
contractions and the work of one contributor. The five most successful changes
accounted for 113 of 162 direct successes and 15 of 72 indirect. Giving equal
weight to each changed interval instead of each question gave 22.5% direct and
9.7% indirect. See [the audit](audit.py) and [comparisons](comparisons.md).

## How the ending was made

[Similarity from Symbols](../../../symbols.md) describes aligning on Mass,
treating Collections as units, measuring Mobility from different origins and
using the resulting alignments to look again. We chose the widths, counts,
priorities and stopping conditions here. We gave no initial dictionary, list of
contractions, grammatical rules or paired training utterances.

1. **Align two whole rows.** When `L X R` and `L Y R` share the entire ordered
   left and right parts, either `X` or `Y` can occupy the interval. We reused
   [the discovery procedure](../../rephrase/methods.md) on the training text.
   Each Collection has one to three lexical tokens. Keep three other lexical
   tokens, two to four alternatives, different first and last tokens of the
   changed part, and at least three distinct frames per pair. This gave 44,734
   exchanges among 21,542 forms. With $c$ distinct shared frames and $a,b$
   occurrences of the two forms, compare $c/(a+b-c)$, called coverage. Repeated
   rows count in $a,b$, once per frame in $c$.
2. **Account for the supplied words.** Match literal words from Start. At the
   first disagreement try every exchange whose left member occurs here and whose
   right member agrees with the visible words. An empty member is allowed
   separately if the change has occurred between these immediate neighbors. If a
   change leaves part of the prefix unexplained, repeat from the new position,
   with at most three changes. Prefer the path with highest minimum coverage,
   then highest minimum shared count. If an empty member can participate,
   compare minimum local count first. Further ties take the first encountered.
3. **Finish the Collection.** When an exchange carries past the end of the
   prefix, write its unseen remainder, then keep the rest of the source. Thus
   the writer can add **at most two new words**, however long the ending. If
   nothing applies, copy after realigning to the end of the prefix.
4. **Check movement at Start.** Among distinct training rows with identical
   Masses, compare order. Look for exact exchanges of two adjacent Collections
   with nothing else changing. If such a movement was observed at Start and
   gives the requested beginning, use it in preference to step 3. Prefer the
   most witnessed. Movement can rearrange many existing words but supplies no
   new Mass.

For indirect questions needing a new word, only **90 of 602** had any discovered
path to an exact ending. The rule selected 72, 32 of them using a final change
never seen between those two immediate neighbors. Getting enough useful
exchanges was a larger problem than choosing among the ones we had.

## What did the answers convey?

Four fresh agent sessions saw shuffled source and completed texts, with no IDs
from Tatoeba, provenance, methods or references marked. Two saw the writer's
answers. Two saw controls. We required both readers on each side to endorse
natural complete English and separately both to endorse preservation of the
assertion, question or instruction. The readers share an underlying model and
can share errors. These are **agent judgments**.

We took successive disjoint samples, 30 per Tatoeba cell. For those samples the
control was the linked reference with lowest ID. For the extra authored pairs it
was the writer's answer to the **other source with this same prefix**.

| Questions                         | Exact | Natural | Preserved | Control natural | Control preserved |
| --------------------------------- | ----: | ------: | --------: | --------------: | ----------------: |
| Direct, any                       |    23 |      29 |        28 |              30 |                30 |
| Direct, new                       |    15 |      27 |        23 |              30 |                30 |
| Direct, new without apostrophes   |     6 |      16 |        12 |              30 |                26 |
| Indirect, any                     |    13 |      23 |        14 |              30 |                24 |
| Indirect, new                     |     5 |      17 |        14 |              29 |                23 |
| Indirect, new without apostrophes |     1 |      21 |        16 |              30 |                21 |
| Fern, 40 authored                 |     3 |      14 |         7 |              13 |                 0 |
| Grace, 40 authored                |     0 |      12 |         5 |              12 |                 0 |

All 80 authored targets required a new word. Among 160 distinct authored inputs
and targets, two targets coincided with training rows, both by CK
([6262181](https://tatoeba.org/en/sentences/show/6262181) and
[8395959](https://tatoeba.org/en/sentences/show/8395959)). Neither was recovered
exactly. All three exact hits were among the 24 questions with a word unseen in
training in the first utterance. An example of a successful alternative is _I
never eat red meat._ and _I do_, giving _I do not eat red meat._ Both readers
approved this even though the author had chosen other words. Exactness can also
give too much credit. In the first indirect sample both readers endorsed only 10
of the 13 exact answers.

See the [Fern prompts](fern.tsv) and [answers](fern-key.txt), the
[Grace prompts](grace.tsv) and [answers](grace-key.txt), and
[both readings](judgments.tsv). Two other agent sessions wrote these probes. We
recorded the predictions before opening the answers.

## Can we supply more than two words?

The [experiment with longer Collections](../longer/README.md) lifts this limit.
It also stops at the first changed word wherever it falls, and measures what
happens when we supply two more words in their original or reversed order.

## Try it

After [preparation and verification](comparisons.md#reproduce), run from the
repository root. The output includes the words, competing rules and the witness
counts for the chosen exchange.

```sh
python3 -m ai.training.linked.continuation.run "Nelra doesn't have any clean socks left." 'Nelra has'
python3 -m ai.training.linked.continuation.run 'Nelra must leave before the sun rises.' 'Nelra has'
```
