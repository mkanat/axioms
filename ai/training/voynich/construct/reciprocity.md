# Does a proposed Similarity teach us another one?

**One Voynich pair made a second pair clear our confidence threshold. The second
pair then predicted two contacts on withheld folios. No further pairs
qualified.** Across five English samples the same procedure did not improve our
ability to recognize related noun Meanings.

This is evidence for borrowing some positions from another symbol. A shared
grammatical role, a variant spelling and a shared Meaning can all produce that
result. We keep the proposed relationships separate from observed text.

[Previous alignment](similarity.md) · [Plan and follow-ups](reciprocity_plan.md)
· [Cycle](reciprocity.py) · [Checks](reciprocity_score.py) ·
[Second-round example](promotion.py)

## One complete cycle

The [earlier search](similarity.md) gave each word a set of positions relative
to its immediate neighbors. Two words could compete if they fit a common learned
rule. Compare the number of shared positions with the size of their union. In
the main Voynich reading **`chedy` and `shedy` were the only pair to get
unanimous support in each of the five folds**. Each was the other's unique first
choice, including after removing each of four training groups in turn.

Here is what happened when the held group was `s0`.

1. **Similarity suggests Mobility.** We observed `air shedy` on f26v.1 and
   f34v.5. The pair above suggests trying `air chedy`. Keep this as a
   hypothesis. It does not occur in the training or held text of this fold.
2. **Mobility changes the Similarity comparison.** The training text already had
   `ain chedy` and `ain shedy`. Now `ain` and `air` share one more position.
   Their overlap rises from 22/173 to 23/173. They were already each other's
   first choice on the full training text, but only two of four reduced texts
   agreed. Replay the accepted transfer on each reduced text using its own
   evidence. Now all four agree.
3. **The second pair suggests new positions.** Training supplied `air am`
   (f48v.3) and `ain y` (f79v.42). Exchange `ain` and `air`. The withheld folios
   contain both **`ain am`** (f67v2.3) and **`air y`** (f85r1.31). They are the
   only two confirmations among 90 fresh proposals. One of the pair's 91
   proposals had already been made in round one.
4. Rounds three through five gave no further contacts. Joining ambiguous spaces
   did not reproduce the second pair's promotion.

The intermediate placement could be valid but absent, or simply wrong. Also, the
four replays inherit the same starting relationship. Agreement after a transfer
is weaker evidence than agreement before it.

### Would ordinary substitutes do as well?

For the first pair, compare borrowing from `shedy` for `chedy` and vice versa
against every other eligible alternative within a factor of two of the donor's
training count. For each recipient divide confirmations by new proposals, then
average the alternatives' fractions. Across five folds and two directions, the
pair scored **5.66% against 3.79%** and beat the alternative mean nine times out
of ten. These ten checks concern just one pair.
[Counts by recipient](results/reciprocity-rivals.tsv)

We inspected the second round after seeing the result. In `s0`, we substituted
each of 212 other pairs with a shared slot and comparable counts for both
members. **Five** also brought `ain / air` to unanimous agreement. The
alternatives need not have passed the confidence test themselves. This is a
check on how easily that one decision can change, with no correction for
searching across many decisions. [All starting pairs](results/promotion.tsv)

For `ain`, borrowing from `air` gave 1/37 confirmations against a mean of 0.89%
for 69 other donors. For `air`, borrowing from `ain` gave 1/53 against 1.72% for
52 others. The second comparison is particularly close. Neither single hit
warrants accepting an inferred Meaning as fact.
[Other second-round donors](results/promotion-donors.tsv)

## What did confidence buy us?

Only the training text determines which pairs can be used. Start with the
[same grammar and initial alignment](similarity.md). Keep the grammar,
competitors, excluded columns and the original questions fixed throughout. Each
candidate has at least two other positions and each selected pair has at least
two shared positions. For stability checks remove each remaining group in turn
and recompute the outward alignments and position rows. The four checks overlap
and share the outer training grammar.

The first conservative trial required at least three checks out of four. We then
required all four. The strictest version uses only votes from observed text. In
the **replay** version each reduced text also applies previously accepted
substitutions before voting. In both cases full training and every required
check must have a unique mutual first choice. The unrestricted comparison uses
all mutual choices, settling ties alphabetically as in the earlier study. It
measures the cost of lowering confidence.

| Main Voynich reading           | First-round pairs across folds | Round one confirmed / proposed | Additional rounds confirmed / proposed |
| ------------------------------ | -----------------------------: | -----------------------------: | -------------------------------------: |
| All four, original votes       |                              5 |                    139 / 2,490 |                                  0 / 0 |
| All four, replay               |                              5 |                    139 / 2,490 |                                 2 / 90 |
| At least three, original votes |                             21 |                    261 / 5,122 |                                 0 / 42 |
| Unrestricted comparison        |                            178 |                   495 / 16,920 |                           326 / 15,689 |

Each pair counts once per fold. Contacts are distinct ordered word pairs per
fold, absent from training and counted only in the round first offered.
Confirmation requires occurrence anywhere in the held group. The unanimous
replay reached **141 of 23,978** distinct held contacts missing from training.
Joining uncertain spaces gave 127 of 23,571, all in the first round. These are
small fractions. Most proposals have no held witness, and an absent witness does
not establish an error.

When a pair A and B qualifies, a word X observed immediately after A may also go
immediately after B. Do the same before each origin and in both directions. Add
the proposed signed position to X's row only. Copying A's whole row into B's
would manufacture agreement. Apply one round's substitutions simultaneously,
keeping the original outward alignment fixed. Proposed positions accumulate.
Each round then recomputes the best choices.

**Did we need to borrow from inferred positions?** The unanimous replay got
exactly the same totals when each transfer was restricted to an observed source.
The second round used a newly admitted relationship on original text. Permitting
longer chains in the unrestricted comparison increased the Voynich count from
781/28,556 to 821/32,609. These runs can choose different pairs. The difference
is a net change, not a list of 40 individual successes attributable to chaining.

## Does Meaning improve on English?

Use the same five document-disjoint [English samples](english/README.md). The
model never receives dictionary entries. WordNet checks whether the preferred
noun shares a sense or an immediate parent with the question word. The
alternatives fit the same rule and are matched by training count group. The
original grouped scores were reproduced in every fold before transfer. The final
column checks for a common new position in other documents.

| English check               | Shared sense or parent | First senses only | New position |
| --------------------------- | ---------------------: | ----------------: | -----------: |
| Starting alignment          |                 56.97% |            57.61% |       53.73% |
| Unanimous after one round   |                 56.96% |            57.09% |       53.83% |
| Unanimous replay after five |                 56.96% |            57.12% |       53.83% |
| At least three after five   |                 57.07% |            56.80% |       53.69% |
| Unrestricted after five     |                 56.97% |            56.89% |       53.41% |

The main English score rose in one sample and fell in four under unanimous
replay. The procedure admitted 39 first-round pairs across the 25 fits,
including repeat selections of `a / the`. One more pair, `for / with`, qualified
in round two. This is a warning about what the confidence test detects.
Agreement about where words can occur is often strongest among grammatical
alternatives.

For fresh shared positions in Voynich, unanimous replay moved the score from
53.07% to 53.09%. With ambiguous spaces joined it moved from 53.66% to 53.57%. A
better placement for a few forms is compatible with essentially unchanged
results across the whole examination.

**Keep `chedy / shedy` as a well-supported Mobility relationship. Treat
`ain / air` as a conditional proposal.** Nothing in this experiment establishes
that either pair represents similar concepts. A later use of the second pair
should retain its dependence on the first.

## Reproduction and records

Prepare the [same texts and independent noun check](similarity.md#reproduction).
Run from the repository root.

```sh
python3 -m unittest ai.training.voynich.construct.test_reciprocity
python3 -m ai.training.voynich.construct.reciprocity_score --jobs 6
python3 -m ai.training.voynich.construct.promotion
```

- [Rounds](results/reciprocity-steps.tsv) records choices before each transfer
  and positions after it. `unanimous` counts original four-vote choices even
  during replay. `changed` compares with the preceding round, `new_pairs` with
  all earlier rounds. The shuffled run rotates partners in paired frequency bins
  or globally if none move. `swapped` records changes. A single pair cannot be
  shuffled, hence the donor comparisons.
- [Pairs](results/reciprocity-pairs.tsv) lists first use in each conservative
  run. Votes are the original count before any transfer. Individual proposal
  lists can overlap. [Donors](results/reciprocity-donors.tsv) compares each
  direction to one other eligible donor of closest training frequency.
- [Questions](results/reciprocity-choices.tsv) gives credit sums and group
  counts. Sum each separately before division. `strict` is the original
  three-of-four run, `unanimous` requires four original votes, `replay` requires
  four current votes, and `all` is the unrestricted comparison. `chain` allows
  inferred sources. `observed` uses original sources only.
