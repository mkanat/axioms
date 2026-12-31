# Freeze before scoring

Follow-up to [questions](../questions/README.md). Direct and Flanks and the
existence of conflicts were chosen with its results known. Reuse its
[Tatoeba](../../corpus/tatoeba.md) groups, vocabulary, training observations
(160 uses each in halves A and B), frequency pairing, and all 16 questions. Use
no saved choice of comparison. Give even-index pairs' endpoints to
demonstrations and odd-index pairs' endpoints to evaluation. In each pool
compare every origin in that pool to every pair in that pool excluding itself.
Check groups and endpoint disjointness. Neighbor words and B sentences can
overlap. No semantic labels. Use full 32-use test samples for evaluation only.

## What information to request

For each demonstration triple make the 16 strict signs or ties from B. Choose
the same demonstration triples for every possible request, before looking at A
answers.

1. Split. Take triples with largest smaller strict side among all 16 (most
   questions on each side). No named question enters.
2. Conflict. Sample triples where B Direct and Flanks strictly oppose. This
   deliberately supplies prior knowledge of the two possibilities.
3. Uniform. Sample all triples without preference.

Use 32 independent seeded permutations (seeds 0 through 31) without replacement
within each, same random order to resolve split ties and sample controls. At
prefixes 1, 4, 16, 64, ask each of the 16 questions in A in turn. That vector of
answers to the prefix is the only demonstration. Do not reveal its name. Score
each B question on those triples by agreements minus disagreements, ties on
either side contributing zero. Use the unique positive leader. Otherwise
abstain. Record how often the question is recovered at each budget, including
strict answer availability. At 64 also omit the intended question, reverse all
demonstration answers, flip every fourth card or rotate answers by one within
the deck. Report even if demonstrations are sparse.

## Check the resulting choices

Freeze routes first. Check new triples against strict test decisions, counting
wins, abstentions and losses. Check Direct (at +1), Flanks (shared −1,+1), and
two other requests outside the earlier three targets (at −2 and shared −2,+2).
Also check Direct and Flanks on identical triples where both decide in B and
test and oppose in B. Show the further subset opposed in test. Compare the named
B question, vote of all B questions, always picking the more frequent candidate,
and repeating the majority direction of the A examples. Count paired changes
against vote. Alternate order of presentation by enumeration index in each pool
to weaken frequency as a side cue. Report aggregates across decks explicitly as
repeated predictions on fixed cases. No tuning on these scores. Trials are
dependent. This tests a stable requested operation supplied through examples,
including requests outside a restricted menu, and cannot by itself establish
purpose from unlabeled sentences.
