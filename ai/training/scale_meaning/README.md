# What carries over to a different article?

The same two words can occur throughout an article because they belong to one
topic. Can they occupy the same position in _different_ articles? Those two
questions give sharply different answers on
[the fixed Meaning comparisons](../meaning/README.md). For example, a question
such as whether `doctor` is closer to `lawyer` or `patient` includes a strong
associate as a foil. Across 128 such choices, article overlap picked the
intended role 50 times. Matching the two positions around a hole across
different articles picked it 100 times. Those comparisons also help assign two
words when both have only been seen on the same side of two holes. **Independent
position counts win when both sides already have evidence.**

[The PG-19 replication](books.md) repeats the comparison at increasing scales
using whole books for the source split. [The equal-use check](equal.md) gives
the four words the same number of observations and tests whether all eight
directions agree on one pairing.

## What counts as evidence?

[Similarity from Symbols](../../symbols.md) describes observed positions,
changing origins, and comparing several origins at once. Here the unit is a
WikiText paragraph. Each occurrence of a case-folded Mass contributes its
observed neighboring Masses, punctuation included. Positions never cross a
paragraph break. A missing origin at an edge contributes nothing.

My extension separates whole training articles into two halves by the low bit of
the SHA-256 digest of the article ID. For a given pattern, let $A_0$ and $A_1$
be the distinct observations for $A$ in those halves. Compare $A$ and $B$ by

$$
\frac{|A_0\cap B_1| + |A_1\cap B_0|}
     {|A_0\cup B_1| + |A_1\cup B_0|}.
$$

An empty denominator scores zero. An alignment needs a witness on the other side
of the split. Two articles may still discuss the same topic. These comparisons
use only the _names_ of the probe words to decide which rows to retain. The pair
labels enter only when scoring. No dictionary or grammatical labels enter the
inventories.

For example, in the **Both** comparison the observation at a word is the ordered
pair $(L,R)$ around the hole in the very same occurrence. Here are the results
across 128 quartets, eight directed comparisons per quartet. The four main
groups have 256 decisions each. **Associated** isolates 128 choices inside
**Linked** where the foil and the reference have a close topical link. A tie
receives half credit. These are repeated judgments on the same words, so 1,024
decisions do not represent 1,024 independent trials.

| Evidence | Right / wrong / tied | All   | Kind  | Near  | Linked | Associated | Opposite |
| -------- | -------------------- | ----- | ----- | ----- | ------ | ---------- | -------- |
| Article  | 675 / 349 / 0        | 65.9% | 85.9% | 75.4% | 51.2%  | 39.1%      | 51.2%    |
| Single   | 767 / 257 / 0        | 74.9% | 88.7% | 79.7% | 77.7%  | 78.1%      | 53.5%    |
| Both     | 782 / 242 / 0        | 76.4% | 88.3% | 82.8% | 80.1%  | 78.1%      | 54.3%    |
| Pooled   | 795 / 229 / 0        | 77.6% | 88.7% | 84.4% | 80.9%  | 79.7%      | 56.6%    |
| SameSide | 785 / 239 / 0        | 76.7% | 89.5% | 83.6% | 79.7%  | 80.5%      | 53.9%    |
| Gap      | 768 / 256 / 0        | 75.0% | 87.9% | 82.8% | 76.6%  | 75.0%      | 52.7%    |
| Four     | 733 / 235 / 56       | 74.3% | 84.2% | 85.4% | 71.7%  | 71.9%      | 56.1%    |
| Mirror   | 593 / 426 / 5        | 58.2% | 65.2% | 54.7% | 58.6%  | 57.8%      | 54.1%    |
| Rotate   | 749 / 275 / 0        | 73.1% | 84.4% | 79.3% | 76.6%  | 76.6%      | 52.3%    |
| Narrow   | 722 / 172 / 130      | 76.9% | 92.4% | 85.9% | 65.4%  | 62.5%      | 63.7%    |
| Wide     | 768 / 256 / 0        | 75.0% | 85.9% | 81.2% | 79.7%  | 78.9%      | 53.1%    |

- **Article** compares the sets of articles mentioning each Mass, by shared
  fraction of their union. **Pooled** applies the same comparison to both
  neighbors around a hole, allowing the witnesses to come from one article.
- **Single** matches the left and right neighbors separately, retaining
  direction. The offsets here give the origin relative to the hole. **SameSide**
  matches the two preceding or the two following positions as ordered pairs.
  **Gap** matches $(-2,+1)$ or $(-1,+2)$. Distinct offset patterns remain
  separate. **Four** requires all four positions from $-2$ to $+2$ excluding
  zero.
- **Mirror** switches left and right in one article half. **Rotate** shifts the
  right neighbors cyclically by half the list length, rounded down, within each
  Mass and half. It keeps the counts on both sides of every Mass but breaks
  individual pairings, except for coincidences and singletons.
- **Narrow** counts only the shared pairs $(L,R)$ where at most 32 distinct
  Masses ever filled the gap in all training text. **Wide** counts the rest.
  Both use the full denominator so their scores add to **Both**. The cutoff
  follows the [smaller experiment](../meaning/README.md) and is a choice here.

An exact paragraph can recur under two article IDs. As a check, retain only its
first occurrence in training order after case folding. This removes 25,103
paragraphs and 1,260,326 tokens. **Both** then answers 784 of 1,024 correctly
and **Article** still gets 675. For the 128 associated foils those figures are
101 and 49. Near-duplicates may remain.

The directional control matters much more than the exact pairing control.
Matching the correct sides separately already retains most of the signal on
these probes. On the first list, more specific witnesses helped on the contrasts
with opposites but cost evidence on roles. On those 256 opposite comparisons,
**Narrow** yielded 146 correct, 76 wrong and 34 ties. The probe author chose one
ordinary sense of each word. A result here measures agreement with those
choices.

On the [balanced replication](../meaning/replication.txt) of 64 additional
quartets, **Both** got 381/512 (74.4%) and **Single** 358/512 (69.9%).
**Mirror** got 253/512 (49.4%). Against strong associates, **Both** got 43/64
(67.2%) and **Article** 18/64 (28.1%).

**The apparent advantage of narrow holes for opposites did not replicate.**
Using the same rule on [64 additional quartets](../opposition/replication.txt)
gave 257 correct, 151 wrong and 104 ties (60.4%). **Both** gave 321 correct, 190
wrong and one tie (62.8%). These extra 512 decisions are separate from the first
table. Fourteen of their 256 words also occur in the original probes.

## Which holes carry the decision?

- `dog` and `cat` share nine distinct narrow holes including `pet ___ named`,
  `stray ___ named` and `popular ___ breed`. The sole narrow match between `dog`
  and `car` is `the ___ chasing`. Counting _all_ distinct matches without the
  union denominator gives 155 with `cat` against 264 with `car`, reversing the
  decision. A common word gets many opportunities to match.
- `doctor` and `lawyer` share seven narrow holes, including `his ___ advised`
  and `a ___ specializing`. The two shared with `patient` are `after ___ who`
  and `the ___ wakes`. **Both** gives a slight advantage to `patient`.
  **Narrow** prefers `lawyer`.
- **Both** and **Narrow** each rank `hot` closer to `cold` than to `warm`. All
  three can fill `during ___ weather`. Sharing a position need not imply
  agreement in direction along a scale of Meaning.

These distinct counts describe examples. The comparison formula counts a match
twice if it has witnesses in both cross-article directions.

### The paper's examples on the larger corpus

**Both** puts `dog` closer to `truck` than to `ran`, `low` closer to `cold` than
to `wall`, and `wall` closer to `water` than to `wooden`. It puts `fence` closer
to `wall` than to `water`. The tie in the paper held relative to `jumped` in six
sentences. Here every paragraph and local pair of origins counts.

On the paper's two Meaning examples, **Both** favors `dog` over `kitten` for
`cat`, and `cat` over `kitten` for `young`. There are 95 observed uses of
`kitten`, against 2,203 of `cat`, 4,527 of `dog` and 21,009 of `young`. One way
to test the effect of that imbalance is to compare
[equal numbers of observed uses](../meaning/README.md). Pool the articles,
consider every pair of subsets of $k$ uses, sum the intersection sizes of their
two-sided frames and divide by the sum of their union sizes. Exact counting
avoids a sampling seed. The command uses the smallest number of uses among the
three Masses, capped at 100 for computation.

| Reference | Alternatives in order | Pooled           | Equal uses, $k=95$ | Exact centers, $k=67$ |
| --------- | --------------------- | ---------------- | ------------------ | --------------------- |
| cat       | kitten, dog           | 1.6640%, 6.1999% | 4.9244%, 4.8978%   | 4.6118%, 4.5075%      |
| young     | kitten, cat           | 0.1611%, 1.2978% | 0.7032%, 0.9262%   | 0.8171%, 0.7483%      |

The last column requires the exact lowercase spelling of each central word and
still folds the neighboring origins. Only 67 uses of `kitten` remain. Both the
subset size and the eligible occurrences change. This is an exploratory
sensitivity check. The tiny reversals show how fragile these two particular
decisions are. [A separate test](age.md) uses `young` as an origin in PG-19.
`young` immediately precedes a larger fraction of uses of `kitten` than of
`cat`. This comparison succeeds in 30 of 32 related cases, including both
singular and plural variants.

## How much text does it take?

Using the next bits of the article key modulo 100 gives nested samples at
approximately 1%, 10% and 100%. A missing Mass ties all eight decisions in its
quartet. The 32-occupant split above uses only the full corpus.

| Articles |     Tokens | Missing quartets | Single |  Both | Both ties | SameSide |  Four | Four ties |
| -------: | ---------: | ---------------: | -----: | ----: | --------: | -------: | ----: | --------: |
|      320 |  1,147,150 |                8 |  63.8% | 60.2% |       327 |    60.5% | 53.9% |       913 |
|    2,801 |  9,962,723 |                1 |  70.6% | 67.6% |        27 |    72.0% | 64.2% |       484 |
|   28,472 | 99,203,929 |                0 |  74.9% | 76.4% |         0 |    76.7% | 74.3% |        56 |

More origins require more evidence. At the smallest scale, **Four** made only
111 strict decisions and got 95 of them right. At the largest, it made 968 and
got 733 right. Coverage rose while accuracy among strict decisions fell.

## Use the comparisons to recover missing words

Can inferred substitutions guide Mobility in the other direction? I supplied two
holes from different held-out WikiText articles and the two answers in
alphabetical order. The task is to assign each answer once. The prediction rule
receives the two answers and the two immediate origins surrounding each hole.
Article IDs are withheld from the rule. This is a restricted test of
recombination. It offers no open-vocabulary completion rate.

The inventory is the 461 distinct Masses named in the original probes. Their
pair labels play no role. In the development or test split, keep the first
occurrence of each distinct triple with an inventory word in the middle. Require
different articles, holes and answers. Neither answer may be a visible origin.
**None of the four possible placements between the two origins may have occurred
in training.**

Two designs isolate different kinds of missing evidence.

1. **Both origins separately.** In all four placements each answer occurred at
   the required position from each origin individually. These are legal under
   the two separate $M$ constraints. Count the ordered pairs of witnesses, one
   from each column. For instance, three observations after the left Mass and
   four before the right give twelve pairs. Compare the number of complete
   witness choices for the two assignments. This **Columns** comparison counts
   possible combinations, which need not describe a valid joint use.
2. **One common origin.** The two holes share an identical origin on one side.
   Both answers previously appeared there. Neither answer ever appeared in the
   required position from either of the two different origins on the other side.
   Even counting observations at the common origin cannot distinguish the
   assignments. Require that each hole has at least one _other_ known occupant
   from the inventory.

Keep eligible triples in source order and number them. For the first design use
one group. For the second, group them by the common origin and its side. Within
each group shuffle the list of all unordered index pairs and flip a coin for the
order of each pair. Both choices use a fixed random stream (seed 0) independent
of the words in each pair. In this order, accept a pair if neither index has
been used and all four placements meet the requirements. The
[sampling audit](sampling.md) explains the correction to an earlier method and
repeats the test without reusing any rejected indices.

Take a known occupant $p$ of the first hole and a known occupant $q$ of the
second. Each Mass enters a given hole's inventory once, even if it appears
repeatedly. Let the candidates be $x,y$.

- **Occupants choose** asks whether $p$ is more similar to $x$ or $y$, and
  whether $q$ prefers $y$ or $x$.
- **Candidates choose** instead asks whether $x$ is more similar to $p$ or $q$,
  and whether $y$ prefers $q$ or $p$.
- **Strict** asks whether
  [all eight preferences agree](equal.md#require-all-eight-answers-to-agree).
  For example, pairing $x$ with $p$ requires each to prefer the other over both
  $y$ and $q$. The same must hold for $y$ and $q$. A pairing of the two
  candidates with each other casts no vote. This follow-up uses the original
  cross-article scores on the four words.

The first two rules give one vote for each strict preference. The third gives
one vote for a complete pairing. Ties give no vote. Count votes over the
Cartesian product of the occupant sets. An empty product or equal total leaves
the question tied. This changes which Mass serves as the reference in a
Similarity decision. All votes use training positions. The inferred
substitutions never become new observations.

### Assignment results

I tried the two directions of voting and the common-origin restriction on
development paragraphs before the first test. I changed the pairing method after
reviewing the original test. With the corrected sampling, candidate votes from
**Both** on 114 common-origin development assignments gave 61 correct, 29 wrong
and 24 ties (64.0%). With both origins separately attested, Columns recovered
423 of 472 assignments (89.6%).

The test articles yielded 7,684 distinct eligible triples. With both origins
known separately, 1,305 triples passed the individual check. Pairing gave 488
assignments, only 198 of which had inventory occupants for both holes. For the
common-origin test, 392 triples passed the individual check including the
occupancy requirement. Pairing gave 152 assignments. Each triple occurs at most
once. Words and articles recur.

A further **Size** control compares Masses by the smaller occurrence count
divided by the larger, ignoring positions. Each detailed cell gives right /
wrong / tied and the percentage including half credit for ties. The fallback
column counts a transfer vote first, using Columns only when the vote ties.

| Evidence | Reference  | Both separately, 488   | With fallback | One common, 152      |
| -------- | ---------- | ---------------------- | ------------- | -------------------- |
| Columns  | Direct     | 429 / 58 / 1 (88.0%)   | 88.0%         | 0 / 0 / 152 (50.0%)  |
| Size     | Candidates | 70 / 88 / 330 (48.2%)  | 75.3%         | 53 / 48 / 51 (51.6%) |
| Article  | Candidates | 105 / 50 / 333 (55.6%) | 82.9%         | 68 / 41 / 43 (58.9%) |
| Single   | Candidates | 118 / 54 / 316 (56.6%) | 82.9%         | 74 / 44 / 34 (59.9%) |
| Both     | Occupants  | 121 / 53 / 314 (57.0%) | 82.7%         | 84 / 41 / 27 (64.1%) |
| Both     | Candidates | 125 / 43 / 320 (58.4%) | 85.1%         | 76 / 49 / 27 (58.9%) |
| Narrow   | Occupants  | 130 / 47 / 311 (58.5%) | 83.9%         | 85 / 45 / 22 (63.2%) |
| Narrow   | Candidates | 128 / 41 / 319 (58.9%) | 85.1%         | 85 / 40 / 27 (64.8%) |
| Mirror   | Candidates | 87 / 73 / 328 (51.4%)  | 78.0%         | 50 / 60 / 42 (46.7%) |

When both positions have separate witnesses, even the strongest fallback in the
table lowers the recovery rate. When both distinguishing positions lack any
direct witness, other occupants can supply information. In this second design
even an exact count of one-sided witnesses is blind by construction. The task
rewards any usable cue, including differences in grammatical role. Success
cannot by itself establish that the system learned a Meaning.

In test articles 33 and 55 the two holes were `was ___ partially` and
`was ___ republished`. The only known occupants in the inventory were `found`
and `often`, respectively. **Both** and **Narrow** correctly assigned
`discovered` and `quickly`. This is an especially favorable example, since the
inventory includes the author's near-synonym pair `found` and `discovered`. A
failure in articles 36 and 46 used `to ___ deviations` and `to ___ floating`.
The known occupants were `big` for the first and `construct` for the second.
Both methods put `open` before `deviations` and `accept` before `floating`, the
reverse of the original.

### Changing the inventory

After the main test, I repeated the same procedure on the same test articles
with a vocabulary drawn directly from training. This is an exploratory check. I
used the first 1,024 alphabetic Masses in SHA-256 order among those occurring
1,024 to 16,384 times inclusive. This keeps the computation small while
providing repeated evidence for each Mass. The script consults no probe list in
this mode. The sample accounts for 3,493,441 training occurrences.

Of 6,727 distinct test triples, 1,314 passed the individual check for the first
design. Columns recovered 353 of 407 assignments (86.7%). Giving **Both**
priority with Columns as a fallback recovered 328 (80.6%).

The second design left 528 individually eligible triples and 211 paired
assignments. For comparison, here are candidate-reference votes from both
inventories with the common origin held fixed.

| Evidence | Probe vocabulary, 152 | Sampled vocabulary, 211 |
| -------- | --------------------- | ----------------------- |
| Size     | 51.6%                 | 76 / 72 / 63 (50.9%)    |
| Article  | 58.9%                 | 102 / 66 / 43 (58.5%)   |
| Single   | 59.9%                 | 133 / 46 / 32 (70.6%)   |
| Both     | 58.9%                 | 124 / 50 / 37 (67.5%)   |
| Narrow   | 64.8%                 | 120 / 68 / 23 (62.3%)   |
| Mirror   | 46.7%                 | 82 / 75 / 54 (51.7%)    |

Dropping all assignments involving one article at a time leaves the **Narrow**
candidate-reference result between 62.6% and 66.8% for the probe vocabulary (50
articles), and 59.8% to 63.1% for the sample (51 articles). These ranges measure
sensitivity to a single article.

The same broad conclusion survives the change of vocabulary. Shared positions
are useful when direct counts cannot distinguish the assignments. Which
positions work best changes with the inventory and the eligible questions. The
sampled words also vary in how many ordinary senses they have, and include
names, abbreviations and single letters.

The conclusion also holds
[using every compatible pair](sampling.md#score-every-compatible-pair). Giving
equal weight to each participating triple gives Narrow 69.8% on the probe
vocabulary and Single 70.0% on the sample for the common-origin test. These
results reuse the same held-out material.

### Does requiring mutual preference help?

I added the Strict comparison after seeing the test results. Here are the right
/ wrong / tied counts for the same common-origin assignments. A hole can have
more than one known occupant, so even when every individual vote is strict the
final vote can tie.

| Strict evidence | Probe vocabulary, 152 | Sampled vocabulary, 211 |
| --------------- | --------------------- | ----------------------- |
| Size            | 42 / 39 / 71          | 72 / 59 / 80            |
| Article         | 25 / 11 / 116         | 61 / 26 / 124           |
| Single          | 48 / 33 / 71          | 81 / 33 / 97            |
| Both            | 52 / 21 / 79          | 75 / 33 / 103           |
| Narrow          | 62 / 28 / 62          | 72 / 37 / 102           |
| Mirror          | 23 / 28 / 101         | 35 / 23 / 153           |

For Narrow, the fraction correct among answered questions changes from the
candidate-reference rule's 68.0% to 68.9% in the probe vocabulary and from 63.8%
to 66.1% in the sample. Coverage falls from 125 to 90 and from 188 to 109
answers respectively. Counting ties at half credit yields 61.2% and 58.3%. With
separate witnesses on both sides, Strict Narrow followed by Columns gives 85.6%
against 88.0% for Columns alone in the probe vocabulary, and 79.9% against 86.7%
in the sample.

## Reproduce

After the [corpus preparation](../corpus/README.md), run from the repository
root. Only the standard library is needed to read the prepared paragraphs.

```bash
python3 -m ai.training.scale_meaning.run
python3 -m ai.training.scale_meaning.run --deduplicate
python3 -m ai.training.scale_meaning.run --compare dog cat car
python3 -m ai.training.scale_meaning.run --compare cat kitten dog
python3 -m ai.training.scale_meaning.run --compare young kitten cat --exact-centers
python3 -m ai.training.scale_meaning.transfer dev
python3 -m ai.training.scale_meaning.transfer test
python3 -m ai.training.scale_meaning.transfer test --from-counts
python3 -m unittest ai.training.scale_meaning.test_run
```

Repeat `--compare` in one invocation to examine several triples in one pass. Add
`--trace` to any transfer command to print the two original triples, their
inventory occupants and four outcomes. In order these use Columns, Both with
occupants choosing, Both with candidates choosing and Narrow with candidates
choosing. The outcome codes are 1 for correct, 0 for a tie and −1 for a wrong
assignment.
