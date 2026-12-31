# How much do exposure and repeated passages matter?

We added these checks after seeing the [planned comparison](../plan.md). They
keep the original offers, rankings and pairings. Each row below changes one
condition. A decision tied between pairings gets their mean score.

## Who gets the most chances?

Each pairing gives the same donor the same number of offers. But if one donor
has five offers and another has one, changing the pairing can give a particular
recipient five chances instead of one. To balance both sides, give each donor as
many offers as the least productive donor in its set. Keep their original order.
This leaves 294 of the 410 main sets. The other 116 each have at least one word
with no eligible follower.

A different concern is that a frequent recipient has more chances to turn up in
C. For each donor we can restrict the comparison to cases where the most
frequent of the three possible recipients appears at most twice as often in B as
the least frequent. The donor's own frequency plays no part in this screen.

We also let a rule choose the most frequent available recipient in B for each
donor separately. It can send three donors' offers to a single word. This
relaxes the pairing requirement, including in the equal-quota row. The last
column shows how many hits this buys. Ties again receive their mean.

### Main panel, followers in at least two later books

| Condition                     | Sets | Offers | Narrow | Crossed |     Raw | Neighbors A | Neighbors B | Most frequent |
| ----------------------------- | ---: | -----: | -----: | ------: | ------: | ----------: | ----------: | ------------: |
| Original                      |  410 |  6,801 |  3,173 |   2,124 | 3,179.5 |       3,108 |       3,092 |         3,520 |
| Equal quotas                  |  294 |  4,224 |  2,020 |   1,404 |   2,026 |       1,967 |       1,964 |       2,152.5 |
| Similar recipient frequencies |   78 |    494 |    246 |     164 |     246 |         237 |         235 |           196 |

Narrow beats the mean of the two crossed pairings under both restrictions.
Simply counting narrow exchanges (Raw) does at least as well. The rules rarely
disagree on these selected sets. Raw chooses exactly the same pairing in 402
sets, includes it in a tie in seven and excludes it in one. We also examined
[the 3,570 clear disagreements before selection](disagreement.md).

The signed neighbor comparisons also recover most of the gain. Against Neighbors
A, Narrow gets more hits in 62 sets, the same number in 305 and fewer in 43.
Against Neighbors B the counts are 67, 293 and 50. The most frequent recipient
wins outright on the full panel when we allow reuse. On the 494 offers with
similar recipient frequencies that advantage disappears.

The frequency screen leaves only 75 offers from 11 resolved mixed sets. On
those, Narrow gets 39 hits, Crossed 40.5 and the most frequent recipient 41. The
result on the selected main panel may depend on how we chose the sets.

## What counts as later evidence?

The two orientations need not have equally novel positions. Require all three
potential recipients to have no witness in A or B in **either** direction. For
the 5,189 remaining offers, Narrow and Crossed get 2,194 and 1,413 hits in the
offered direction. Looking for the reversed adjacencies on those same offers
gives 785 and 565.5.

Two book IDs can also carry the same passage. We used the position index to
locate every proposed adjacency again and checked its occurrence and book counts
against the original scan. On all 6,801 offers we tried two separate
requirements for confirmation.

- Require two different books with different text windows. Each window includes
  the adjacency and up to four tokens on either side, stopping at paragraph
  boundaries. Narrow gets 3,138 hits and Crossed 2,095.
- Require at least one witness in each half of C in prepared order, 13,691 books
  per half. Narrow gets 2,788 hits and Crossed 1,787.5.

A change in punctuation can distinguish two windows. A work can appear in
different editions in both halves. Neither check establishes independent
authorship or shared Meaning.

## Reproduction

After preparing the original panels, position tables and all three probes, run
the following from the repository root. The report includes both directions and
both panels. The unit tests use a small temporary corpus.

```bash
python3 -m ai.training.bridges.checks.controls
python3 -m unittest ai.training.bridges.checks.test_controls
```
