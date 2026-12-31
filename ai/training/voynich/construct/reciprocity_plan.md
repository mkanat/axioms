# Does a second use of the relationships help?

Plan before running the cycle. The [first alignment](similarity.md) and its held
results are known. Keep its slots, blocks, folds, eligibility and comparison
questions fixed. Repeat on the five English samples and both readings of
Voynich. The corpus is reused, so this is a follow-up.

Start with its aligned positions (round zero). In each round find mutual first
choices sharing at least two aligned positions among the original alternatives.
If A and B select each other, infer that a word placed next to A can occupy the
same signed position relative to B. Update the row of the word being placed. Do
not automatically make a copy of A's row in B. Apply all substitutions
simultaneously, excluding the blocked columns. Keep the observed and inferred
positions separate. Recompute the original fraction of shared positions
including the hypotheses, with the original outward alignment frozen. Repeat for
five rounds.

Compare three runs.

- Allow earlier inferences to supply further positions.
- Restrict transfers to observed sources. Later similarities can still propose
  previously unused pairs. Retain all proposals in both runs.
- For a control, reshuffle partners before each transfer while keeping the
  participating words and the two counts' power-of-two groups for each pair
  where possible. Allow chaining. Record how many pairs actually changed.

Count only distinct ordered word contacts absent from training when checking
proposals against held documents. Count fresh confirmations each round and the
fraction of the held inventory reached. Compare the first-choice donor with
another eligible donor of nearby training frequency for the same recipient.
Check this comparison on original contacts in each direction. Matching degree
and opportunities matters because common symbols have many chances to reappear.
Report how many words change partners and how much of the output depends on
chaining.

Recheck English noun Similarity using the same withheld-from-learning dictionary
as before. Primary test is a shared sense or immediate parent. Check first
senses and new positions in held text separately. A growing inventory alone does
not count as evidence of better relationships. Check both the first and fifth
rounds against the starting score. Do not choose the stopping round using the
held results.

## Confidence requirement added before scoring

At the user's request make the conservative run primary. Require a unique mutual
first choice also reproduced in at least three of four checks, each omitting one
remaining training group. Keep the outer training grammar, candidate lists and
blocks fixed to isolate sensitivity to evidence for Similarity. Relearn the
outward alignment and rebuild all position rows on each reduced text. No
inferred position can make a pair pass those four checks. Apply this restriction
every round. Record the unanimous subset. Run all three variants also without
this restriction for diagnosis only. When a count-matched shuffle would keep
every link, use a permutation of the same participants and mark the count of
changed links. A single surviving pair cannot be shuffled. Interpret recurrence
as reliability of placement evidence. It cannot certify a shared Meaning.

## Follow-up after the three-of-four run

The conservative run stopped adding contacts by the third round. Check
four-of-four agreement separately. To permit a genuinely new pair to pass
without relaxing the threshold, in a second unanimous run also replay accepted
transfers on each of the four reduced texts. Recheck mutual first choice in each
on the next round. Keep those checks separate from the original votes. Require
unanimity across all four and the main training text. As an extra transfer
control compare an accepted partner to all other eligible donors within a factor
of two of its frequency. Score the same recipient, counting only placements
absent from training.
