# Can a relationship serve as an origin?

In [Tatoeba](../../corpus/tatoeba.md) training utterances, **3.09 billion**
pairs of frames with disjoint endpoint vocabularies share a middle word.
Transferring another word between such frames produced **1,959** new triples
confirmed in held-out text. The same search using just the adjacent word counts
found **1,996**. Matching a dictionary relationship by the shared middles also
proved sensitive to which examples we compared.

## From observations to proposals

Take every consecutive triple of alphabetic Masses `A x B` with distinct
endpoints. Case-fold and leave punctuation in place. Assign spellings by the low
bit of the first SHA-256 byte. Keep every ordered frame `A _ B` whose endpoints
fall in the same half, 652,182 frames. Use the opposite half to supply examples
`C _ D`. The endpoint spellings are disjoint across halves. Middles may recur
anywhere.

The outer index identifies an ordered pair. Its inner matrix records which third
Masses occurred jointly at +1 from A and −1 from B. Here there is only one
position column. Construct it by scanning actual windows. We keep its set of
Masses and the total number of windows, losing row identities and which Mass was
repeated. Intersecting separate neighbor lists would admit triples that nobody
wrote.

Align two frames if their inner sets intersect. Then use a shared occupant `x`
as a new origin. Among donor frames admitting `y`, what fraction also admit `x`?
Each donor contributes at most once. For example, `A x B`, `C x D` and `C y D`
suggest trying `A y B`. We accumulate the votes by traversing the middles of
each donor, without storing billions of edges. Proposals stay separate from
evidence. This tests one transfer step of the
[paper's alignment idea](../../../symbols.md), with an experimental scoring rule
and finite window.

## No supplied questions

Use the 128 most frequent training middles across all qualifying triples. For
347,553 frames the entire observed set is a single listed Mass. Try every other
listed middle y ever seen after A and before B separately. This gives 3,951,375
options at 315,477 frames, including 289,753 with multiple choices. Each rule
proposes one previously unseen triple per frame. Break ties by direct score then
spelling.

Direct score is the count of `A y` times that of `y B` divided by token
frequency of y. Joint is the fraction above, zero without support. For reverse
count `D y C` with `C x D`. For separate average the fractions over individual
donor left and right endpoints instead of pairs. Breadth uses the share of all
donor frames admitting y.

| Rule              | Confirmed | Gains / losses vs direct | Frame seen once | Repeated |
| ----------------- | --------: | -----------------------: | --------------: | -------: |
| Direct            |     1,996 |                          |           1,442 |      554 |
| Joint             |       803 |              351 / 1,544 |             542 |      261 |
| Direct × joint    |     1,959 |                350 / 387 |           1,376 |      583 |
| Direct × reverse  |     1,496 |                225 / 725 |           1,064 |      432 |
| Direct × separate |     1,986 |                151 / 161 |           1,424 |      562 |
| Direct × breadth  |     1,914 |                313 / 395 |           1,378 |      536 |

Only 25,852 proposed frames occur in test, 7,638 with any new middle, and
**4,597** with at least one eligible answer (3,251 single observation, 1,346
repeated). Each confirmed triple counts once. Missing triples could be valid.
Repetition changes the comparison, with 128 gains and 99 losses on repeated
frames versus 222 gains and 288 losses on single observations.

**Supply two answers instead.** Of 4,466 frames with one eligible test answer,
greedily pair disjoint frames in hash order without reuse. Require distinct
answers, both eligible at both frames. Prefer the assignment with larger product
of scores. On 2,207 pairs direct won 2,015. Direct × joint won 2,021, tied once
and lost 185 (38 improved, 32 worsened). Joint alone won 1,639 and tied 96
times. The answers and constraints make this much easier than unprompted
generation.

## Do the endpoints bear the same kind of relationship?

Count every cross-half edge once by taking a union of frame postings for all the
middles of each frame. Compare the frozen sets to the independent
[English entry index](../../corpus/entries/README.md). Use case-folded, unmarked
sense and entry links for synonyms, antonyms, coordinate terms, hypernyms and
hyponyms, mirroring with the inverse kind. Only 1,186 frames have a unique kind,
55 several and 650,941 none. A label can refer to another sense of either
endpoint.

| Checkable edges                       | Same kind |   Total | Same kind expected |
| ------------------------------------- | --------: | ------: | -----------------: |
| All cross-half comparisons            |   139,071 | 351,288 |            139,071 |
| Shared middle                         |    31,879 |  83,662 |           31,022.4 |
| Shared after reversing second frame   |    10,932 |  31,030 |           10,639.4 |
| One observation each, all comparisons |    45,681 | 114,880 |             45,681 |
| One observation each, shared middle   |    10,948 |  26,285 |           10,694.3 |

Just 83,662 of the **3,092,698,974** automatic matches can be checked on both
sides. Same-kind agreement falls from 39.6% overall to 38.1% on matches.
Permuting second labels among matched edges preserves both label histograms and
gives an expectation of 37.1%. That small excess also occurs after reversing one
side, with different coverage. Three of five kinds are symmetric. The edges
share frames extensively.

**Supply four frames instead.** Take one example per half for each of two kinds.
Require eight distinct endpoint spellings. Compare summed Jaccard overlap
(intersection divided by union) between corresponding and swapped middle sets.
Over all ten contrasts in the [plan](plan.md), the matching kinds won 115, tied
221 and lost 60. With half credit for ties that gives 225.5/396 versus 223 for
adding separate left and right neighbor overlaps, 215.5 for reversing one side
and 198.5 for comparing count ratios.

On synonyms versus antonyms alone, 47 wins, 78 ties and 16 losses gave 61.0%
against 51.8% with separate neighbors. **The pairing mattered.** An
[exploratory repeat](sensitivity.py) with 100 other hash orders of the same
frames gave 44.6–60.1% for joint sets, pooling to 51.9% versus 50.3% for
separate neighbors. Restricting every frame to one observation gave 51.4% versus
51.3%. Removing the most widespread middle (`and`, 409 of 954 frames) from the
unrestricted comparison gave 52.4% and raised ties from 7,951 to 11,477 in
14,059 reused trials. These repetitions check sensitivity, with no new
independent labels. The supplied contrasts give little basis for naming the
relationship of an arbitrary discovered pair.

## Reproduce

Use the shared prepared Tatoeba and dictionary files linked above. Earlier
studies used both sources. [Hashes](before.sha256) cover the plan, main code and
training artifacts before scoring. The final command is exploratory.
[Counts](counts.txt) include every contrast and control. Python 3.14 took about
one minute, with peak resident memory about 1.1 GiB and 44 MiB of scratch.

```sh
python3 -m unittest ai.training.allpairs.relations.test_relations
python3 -m ai.training.allpairs.relations.discover
sha256sum -c ai/training/allpairs/relations/before.sha256
python3 -m ai.training.allpairs.relations.score
python3 -m ai.training.allpairs.relations.sensitivity
```
