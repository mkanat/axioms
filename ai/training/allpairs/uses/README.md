# Does the same spelling have distinct uses?

Take the first `python` on every training page that contains it. Group the
surrounding words by how often they share **that particular occurrence**,
adjusting for how often each word appears. The largest group by the best-links
rule below has 92 words, led by `monty`, `comedy` and `sketch`. Another has 72,
led by `programming`, `language` and `languages`. The next has 68, including
`library` and `api`. The algorithm received no descriptions or number of
readings. Yet it finds 291 groups with at least two words around this one
spelling. A group might describe a use, a narrower topic, or just some recurring
wording. Two groups can describe the same use.

## Which two uses are more alike?

We used the [existing panels](../../homographs/README.md) of up to 32 held-out
articles per spelling. Two AI readers using the same underlying model had
independently judged each excerpt against two supplied readings. Retain their
agreements on either named reading. In test this gives 448 of 739. These
judgments select and score questions only. Unlike the earlier study, we supply
no articles as definitions and use the full visible excerpt, including +1. The
24 spellings were chosen in that earlier study and both panels had been scored
there. We [reserved test](plan.md) for the present comparisons.

Enumerate ordered triples of pages A, B and C with the same spelling. A and B
express the same agreed reading and C the other. Does the method put A closer to
B? Give one point for yes and half for a tie. Average within each focal reading
and spelling, then equally over readings and spellings represented in both
directions. Pooling all uses of the spelling into one representation always
ties.

For the **strict** comparison require all three original spellings to have
identical case. Fold case everywhere and remove every retained word shared by
any two excerpts from all three. The remaining cues are disjoint. This controls
direct echoes while allowing topic, related word forms, and recurring templates
to matter. The other comparisons relax the case restriction and then also allow
shared words. All methods see the same cues within each comparison.

## Which evidence helped?

| Comparison       |       All | Shared words removed |    Strict | Strict ties |
| ---------------- | --------: | -------------------: | --------: | ----------: |
| Literal          |     57.77 |                50.00 |     50.00 |      100.00 |
| Offsets          |     50.12 |                49.24 |     49.62 |        0.06 |
| Global sets      |     65.61 |                64.86 |     62.82 |        0.04 |
| Global counts    |     76.31 |                73.58 |     72.44 |        0.04 |
| **Witness**      | **78.90** |            **76.92** | **75.78** |        0.08 |
| Witness sizes    |     55.69 |                55.00 |     57.22 |        0.06 |
| Shuffled witness |     58.16 |                52.84 |     53.61 |        0.06 |
| Third            |     68.57 |                66.70 |     62.86 |        0.06 |
| Best links       |     59.20 |                54.66 |     55.98 |       60.47 |
| All links        |     50.00 |                49.41 |     49.36 |        8.72 |

Percentages on test. The first two columns cover 22,698 comparisons across 13
spellings. Strict covers 13,956 across 11 spellings but reuses just 197
occurrences. The change in sample prevents attributing column differences to
case alone.

**Knowing which cues occurred together around this spelling helped modestly over
simply knowing how often those cues occurred near each other anywhere.** Witness
improved on global counts in 1,719 strict comparisons and lost in 1,155,
counting moves to or from a tie. These are raw counts before balancing. For
13,803 comparisons both methods gave positive evidence for both pairs. Scores
there were 75.55% versus 72.39%. The third-word comparison had even wider
coverage on this check, 13,946 comparisons, yet scored 62.91% versus 72.48% for
global counts.

The primary gain occurred on six of eleven spellings. On `jupiter` the score
rose from 66.98% to 80.60%. On `python` it fell from 99.65% to 93.75%. Dropping
each spelling in turn left about 2.3 to 4.3 points of average gain. On the
earlier dev panel, where readers saw different instructions, the same strict
comparison was only 68.38% versus 67.86% over 7,234 triples of 149 uses across
ten spellings. See the [counts by spelling and controls](results.txt). These are
small selected panels. Topic alone could explain some distinctions.

Closing every repeated link merged almost everything. Across 24 training
spellings, the median largest group contained 99.17% of linked cues, compared
with 2.97% when keeping the best links. The latter groups can look coherent but
often give no preference on a new question. Even the two shuffled controls for
grouping scored 50.75% and 49.82% respectively for best and all links on strict
test. The evidence supports **comparing particular uses**. It gives little
reason to interpret connected components as distinct Meanings.

## A matrix inside a cell

Start with [Alignment by Mass](../../../symbols.md#alignment-by-mass). In a
training abstract put the first occurrence of spelling $w$ at zero. Keep signed
positions $d$ from −16 to +16. Fold case. At positions other than zero retain
alphabetic words with 1 to 500,000 training occurrences, excluding $w$ itself.
The radius matches the passages shown to the readers and the frequency cutoff
comes from the [earlier study](../../homographs/README.md). Punctuation takes
space. Repeated mentions of $w$ contribute no extra origin.

In each cell $(x,w)$ keep both the signed positions and the set $R_w(x)$ of
actual training origins where $x$ was present. Within the cell we can now read a
matrix with those origins as rows and signed positions as columns. Project it
onto the set $T_w(x)$ of all other retained word types $z$ in those rows.
Equivalently,

$$
T_w(x) = \{z \ne x : R_w(x) \cap R_w(z) \ne \emptyset\}.
$$

A third word can connect $x$ with $y$ even if $x$ and $y$ never shared a window
around $w$. This second comparison uses two observations. Keep them separate. No
row with all four symbols is implied.

For a new use, take the set of distinct retained cues in the same window.
Compare two uses by the mean over **every** cue pair $x,y$, one from each use.
An empty context scores zero. Pair comparisons use these rules.

- **Literal** asks if the cues are identical. **Offsets** compares the signed
  position sets of $x$ and $y$ relative to $w$.
- **Global sets** counts distinct signed positions of $x$ relative to $y$ up to
  distance 32 in any training abstract. **Global counts** counts all such
  occurrence pairs divided by the geometric mean of the two token frequencies.
  For identical cues use just position zero with one occurrence per token.
  Neither rule requires $w$ nearby.
- **Witness** compares $R_w(x)$ and $R_w(y)$. **Third** compares $T_w(x)$ and
  $T_w(y)$. Set comparisons use intersection size divided by the geometric mean
  of set sizes, zero for empty sets. The **size** controls replace intersection
  size with the smaller size. Normalized scores are truncated to billionths.
- **All links** joins cues sharing at least two training origins. **Best links**
  keeps only links attaining the highest witness score among those candidates
  for at least one endpoint, including ties. Follow undirected links until no
  new cues can be reached. Score one for two observed cues in the same connected
  component. This groups cues without choosing how many groups to find. A use
  can draw cues from multiple groups.
- **Shuffle** permutes retained training words within each signed column
  independently for each spelling, with a fixed seed. This preserves the
  occupied slots and every count by spelling, cue and signed position. It
  changes which cues co-occur and can change distinct witness counts because
  repeats within a row count once. Rebuild all nested comparisons.

These are extensions to the paper's operations. The graph closes over observed
cues under a chosen rule. Similarity in general need not be transitive.

## Reproduction

Prepare [Structured Wikipedia](../../corpus/README.md) and build its training
index with `python3 -m ai.training.completion.build_large structured` (C++20).
The optional first two lines speed up a scan of 596,602,881 training tokens. The
Python implementation also works if you skip the optional lines. The two scans
agreed on counts and signed sets for all 1,760,690 nonempty directed cue pairs
requested by the dev panel. The scan takes about eight minutes in Python or 18
seconds with the helper here. Scoring takes about two more minutes per panel on
one core.

```sh
mkdir -p tmp/symbols/allpairs/uses
g++ -std=c++20 -O3 ai/training/allpairs/uses/scan.cpp -o tmp/symbols/allpairs/uses/scan
python3 -m unittest ai.training.allpairs.uses.test_uses
python3 -m ai.training.allpairs.uses.sample dev
python3 -m ai.training.allpairs.uses.run dev
python3 -m ai.training.allpairs.uses.sample test
python3 -m ai.training.allpairs.uses.run test
```
