# Can a Collection stand in for a word?

The [one-word experiment](README.md) requires each proposed replacement to have
occupied the exact local position before. Here we change the width of the
interval and ask for a position never observed with the original word or either
proposed replacement.

## Align the edges

For a single word `x` in `L x R` store the ordered pair `(L,R)`. For two
adjacent words `u v` in `L u v R` also store `(L,R)`. We have superimposed the
two left edges and the two right edges separately. The original right origin is
one position from `x`, and now one position from `v`. This develops
[Alignment of Collections](../../symbols.md) by comparing the observed occupants
of intervals of different lengths.

Use the same 13,712 single Masses as before. A Collection here consists of two
adjacent lowercase alphabetic words seen together at least 200 times in Wiki
training. This gives 27,907 candidates. An original word cannot occur inside its
own proposed substitute. Keep all punctuation and case in the surrounding
Masses.

## Try the substitution in both directions

1. For each single word, find Collections seen between at least two distinct
   pairs of origins that also surround the word. Use Brown and Books training
   rows for the word, Wiki training paragraphs for the Collection. Require at
   least two candidate Collections.
2. For the word and each candidate, now compare their Wiki position sets. The
   preferred Collection has the largest fraction of their union in common. Keep
   a unique first choice and record its lead over the runner-up.
3. For a control, take the Collection sharing the largest number of positions
   from step 1. Break ties by the fraction from step 2, then alphabetically.
4. Turn the question around. Compare the preferred Collection to **every**
   eligible single word other than its own members, using step 2's criterion.
   Call the choice reciprocal if the original word is the unique winner.
   Otherwise call it one-way. This tests a proposed Meaning relationship through
   two directions of Mobility comparison. The same Wiki positions inform both
   comparisons, so they are dependent.

## Transfer to new surroundings

The [shared](../corpus/README.md) Brown and Books test sentences supply 19–30
token rows, disjoint by length from the first experiment. Both adjacent origins
must be known individually in Wiki. Reject a position if the old word, preferred
Collection or control has occupied that exact interval in **any** training
corpus.

Visit words in descending order of the lead from step 2, breaking ties
alphabetically. Take at most 24 words in each direction group. Choose one unused
full sentence per word, minimizing the SHA-256 of the marked sentence for
reproducibility. This selects opportunities with the clearest preference among
available alternatives. The comparison between direction groups is descriptive,
since the words, sentences and leads can differ.

### Results in new surroundings

Training produced one preferred Collection for 9,725 words. Of these, 3,664 had
an eligible new position. Among the first 48 chosen words, the two methods gave
the same answer 24 times. Two new AI agents independently judged the 72 distinct
changes, mixed together and identified by hash. They followed the
[rubric](rubric.md) with the full two-word replacement, agreed on 67 of 72
four-way [ratings](expand_ratings.tsv) and saw no method names. Both must credit
a property for the table to count it.

| Preferred choice | Method            | Cases | Grammatical | Coherent | Gist preserved |
| ---------------- | ----------------- | ----: | ----------: | -------: | -------------: |
| Reciprocal       | Raw support       |    24 |          16 |       11 |              7 |
| Reciprocal       | Fraction of union |    24 |          19 |       15 |             12 |
| One-way          | Raw support       |    24 |          18 |        6 |              2 |
| One-way          | Fraction of union |    24 |          21 |        6 |              2 |

Every time the control preserved the gist, so did the preferred choice. The
latter added five cases, all reciprocal. The raw support count had a tie for
first in 6 reciprocal and 17 one-way cases. The tie rule favors the preferred
choice. Restricting the comparison to the 18 reciprocal cases with untied
controls gives 9 gist successes for the preferred choice and 5 for the control.
Neither preserved the gist in the 7 untied one-way cases.

The columns measure ordinary readings in context. The judges accepted `cannot` →
`could not` in `we likely cannot expect`, for example. Exact logical equivalence
would be a stronger demand.

- Neither `there occurred another` nor `there took place another` occurred in
  training. Sixteen other pairs of origins supported the substitution, and
  `there took place another incident` worked. The control proposed `to be`.
- In `clambered aboard only`, `on board` worked on just three pairs of origins,
  including `come _ ,`. Further successes included `partly` → `in part` and
  `beside` → `next to`.
- Two-way choice can change or reverse a claim. `still remain` became
  `no longer remain` and `twice` became `three times`. Both passed grammar and
  coherence.
- The one-way alignment `conducted` → `carried out` had 19 shared positions,
  including `is _ ,` and `, _ by`. It failed in
  `he has since conducted in Cologne`. A different one-way choice changed
  `stroke of Providence` into `heart attack of Providence`. The proposed
  association can be plausible in another sense and still fail at the point of
  use.

The median number of supporting pairs was 16 for reciprocal proposals and 2.5
for one-way proposals. These initial selections confound reciprocity with how
much independent evidence was available.

### Holding the number of positions constant

After inspecting those results we designed a follow-up on fresh words and
sentences. Keep reciprocal choices in order of decreasing lead. For each one,
look for a one-way choice with exactly the same number of supporting pairs of
origins. Require the larger lead to be at most 1.25 times the smaller. Take the
closest lead, breaking ties alphabetically, for which both rewrites can be
tested on the same corpus. Use the same hash order as before within each word.
Skip words without a partner. Stop at 24 pairs. Each original Mass and sentence
occurs at most once across both experiments with two-word Collections.

This gave 12 pairs from each corpus. Two fresh AI readers independently judged
both groups mixed in blind order and agreed on 44 of 48
[ratings](matched_ratings.tsv). The median support was 7.5 in both groups. The
median leads were 0.0140 and 0.0135, down from 0.0276 and 0.0343 in the first
panel.

| Preferred choice | Cases | Grammatical | Coherent | Gist preserved |
| ---------------- | ----: | ----------: | -------: | -------------: |
| Reciprocal       |    24 |          15 |        9 |              3 |
| One-way          |    24 |          19 |        6 |              1 |

Only the reciprocal choice kept the gist in three pairs and only the one-way
choice did in one. Neither kept it in the remaining 20 pairs. The large
difference in the first panel did not repeat. Matching also led us to weaker
preferences. This comparison cannot tell us how much to attribute to each
change.

Both readers accepted `doing` → `working on` in a question ending in
`been doing here`. They rejected `the right moment takes place` as unnatural,
despite the success of `occurred` → `took place` with an incident. The
reciprocal choice `remarkably handsome` → `not very handsome` again reversed the
description.

### Can each edge be justified separately?

We also asked a question suggested by the signed positions in the
[first experiment](README.md). When testing `L u v R`, has an internal
occurrence of `u v` in Wiki ever followed `L`? Has one ever preceded `R`? The
observations have to come from different occurrences because the entire position
is new. Rebuilding the sets with literal tokens confirmed this absence for all
96 original positions and 157 proposed changes, including the unjudged controls
in the matched panel.

This exploratory check uses only the preferred choices, pooling directions.

| Panel   | Familiar edges | Cases | Grammatical | Coherent | Gist preserved |
| ------- | -------------: | ----: | ----------: | -------: | -------------: |
| First   |              0 |    12 |           7 |        3 |              1 |
| First   |              1 |    29 |          26 |       13 |              8 |
| First   |              2 |     7 |           7 |        5 |              5 |
| Matched |              0 |    11 |           4 |        2 |              0 |
| Matched |              1 |    32 |          25 |       12 |              4 |
| Matched |              2 |     5 |           5 |        1 |              0 |

Both observed edges gave a useful clue about grammar in both panels. The meaning
could still change. For instance, `laid next to` and `next to the` together
supported a good rewrite of `laid beside the`. The same check also endorsed
changing `be asleep again` to `be in love again`. This is a small sample, and
the number of familiar edges may also reflect how common the proposed Collection
is.

## Use the spelling of one family to repair another

This is an **exploratory** second pass. We noticed the following pattern after
looking at the original alignments. All entries in the two Collection columns
came from the position comparison above.

| Single Mass | Preferred Collection | Single Mass   | Preferred Collection |
| ----------- | -------------------- | ------------- | -------------------- |
| occur       | take place           | participate   | take part            |
| occurred    | took place           | participated  | took part            |
| occurring   | taking place         | participating | taking part          |
| occurs      | takes place          | participates  | previously appeared  |

The first three rows suggest that changing the first word of the Collection may
work in parallel across the two families. In the fourth row `occur` acquires an
`s` and `take` changes to `takes`. Making the same spelling change to
`participate` and substituting the same occupant in `take part` suggests
`participates` → `takes part`.

To see how many other answers this procedure generates, apply it to the entire
table.

1. Hold one of the two Collection positions fixed and allow the other to change.
   Group by the fixed word and the first four letters of the single Mass. This
   is a mechanical test of Mass Similarity.
2. For every two words in a group with different occupants in the variable
   position, align the words at the beginning. Keep their longest common prefix
   and record the change of endings. The ending may be empty.
3. Find a third word from a different prefix and different fixed word whose
   variable occupant matches the first. Apply the ending change. Keep the result
   if it still has the third word's prefix and occurs as a single Mass in the
   table. Predict a Collection for that result by keeping the third word's fixed
   occupant and using the second word's variable occupant.
4. Count distinct variable occupants shared by the two families. Exclude the
   answer row and the proposed variable occupant from this count. For duplicate
   predictions take the largest count. Try both choices of which position
   changes.

The strongest proposal has three supporting forms, `take`, `took` and `taking`.
The proposed `takes part` occurred only 51 times in Wiki, below the
200-occurrence screen. We can now check this specific Collection with the
original positional comparison. Both it and `previously appeared` qualify in the
same two cross-corpus positions, `he _ in` and `also _ in`. The 210 occurrences
of `participates` give 131 joint positions.

| Candidate           | Wiki occurrences | Joint positions | Positions shared with participates | Fraction of union |
| ------------------- | ---------------: | --------------: | ---------------------------------: | ----------------: |
| previously appeared |              325 |              73 |                                 13 |            13/191 |
| takes part          |               51 |              35 |                                 12 |            12/154 |

The new proposal wins this comparison. It illustrates a loop from Mobility to a
possible Meaning relationship, then a change of written Mass, then back to
Mobility for verification.

Would removing the frequency cutoff alone give the same result? An exhaustive
search for this word found 258 eligible Collections. `takes part` ranked second.
The winner, `was housed`, shared 17 of 202 Wiki positions and matched three
positions across the corpora, including `College _ in`. Simply allowing more
candidates would have exchanged one mistaken association for another.

### How special was this result?

Here a match means the analogy reproduced the hidden direct proposal.
Corroboration among proposals is not a judgment of correct English. The
shared-form count excludes the target row even if it would have agreed.

| Minimum shared forms | Distinct proposals | Same as hidden proposal | Below cutoff with two positions | Also beat previous fraction |
| -------------------: | -----------------: | ----------------------: | ------------------------------: | --------------------------: |
|                    1 |              1,209 |                      25 |                              96 |                           1 |
|                    2 |                 34 |                       4 |                               4 |                           1 |
|                    3 |                  1 |                       0 |                               1 |                           1 |

The 1,209 proposals cover 818 target words. Rechecking every pair using literal
neighboring words reproduced all the original scores to six decimals. The last
two columns ask how often this route uncovers a Collection missed by the
200-occurrence screen that would otherwise qualify on the original criteria. All
four matches with at least two supporting forms come from these same families,
`occurred`, `occurring`, `participated` and `participating`.

Allowing prefixes of two or three letters also yields only one proposal with
three supporting forms. With just one supporting form, the same process proposes
`jumping` → `taking it`. Even with two, it suggests `persistent` →
`loosely present`, a Collection never seen in Wiki training. The strongest
example motivated this investigation. It needs replication on independent
spelling families.

### What happens on the next pass?

Replace just `previously appeared` with `takes part` for `participates`, then
repeat the spelling test. The number of proposals supported by at least three
other forms rises from **one to eight**. They are exactly the eight entries in
the two families shown above. A completed pattern allows each of its entries to
be reconstructed from the others.

The second pass gives 1,214 proposals. All five new combinations use
`take place`, `takes place` or `takes on`, Collections that the original
frequency screen already admitted. Where they had the two required cross-corpus
positions, the direct search already considered them. There is **no second
repair**. Counting all eight reconstructions as independent evidence would
mistake the consequences of the first change for new observations.

## Reproduction

After the [common preparation](../corpus/README.md) for Brown, Books and Wiki,
run these commands from the repository root. On this machine the expansion took
about eight minutes and 3.1 GiB of memory. The analogy check took 30 seconds and
less than half a GiB.

```sh
python3 -m unittest ai.training.substitution.test_run
python3 -m ai.training.substitution.expand
python3 -m ai.training.substitution.edges
python3 -m ai.training.substitution.families
```

To inspect the evidence for a single word, try

```sh
awk -F '\t' 'NR == 1 || $1 == "occurred"' tmp/symbols/substitution/proposals.tsv
```

The commands leave inspection files under `tmp/symbols/substitution/`.

- `proposals.tsv` includes every preferred Collection, the raw-support control,
  scores and two actual pairs of surrounding Masses.
- `expand_blind.tsv` is the anonymous panel. Each marked word changes to exactly
  two words.
- `expand.tsv` shows the reciprocal test result, marked sentence, control,
  proposed replacement, cross-corpus support count, lead and overlap.
- `matched_blind.tsv` and `matched.tsv` give the second panel, with pair numbers
  and method names only in the latter.
- `analogies.tsv` gives all proposals from the four-letter check with counts and
  comparisons against the original choice.
