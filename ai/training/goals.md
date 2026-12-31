# What should we be able to learn from text?

Start with a supplied token set and the relationships in
[Similarity from Symbols](../symbols.md). The unit under study might be a
phrase, sentence, exchange or whole document. Say which boundaries matter and
what counts as one occurrence. **Mass discovery is deferred.** Preserve the
identity of each supplied token. Discovering which collections of symbols should
themselves count as units remains a future question.

## Questions for experimenters

- **Mobility.** Where can a given token occur, given an arbitrary collection of
  other relationships? Separate positions witnessed together in one occurrence
  from combinations we infer are possible. Test the latter on new documents or
  by judging the constructions they allow. Count valid positions excluded as
  well as invalid ones admitted. Absence from the corpus alone establishes
  neither.
- **Meaning.** Which occurrences express the same concept? Which uses of the
  same token differ? Test both directions with independently checked examples,
  especially where two readings fit the same position. An acceptable
  substitution can change the concept.
- **Reciprocity.** Can known relationships of one kind reveal unknown
  relationships of another? For example, use shared positions to propose a
  common Meaning, then ask whether the proposed Meaning predicts further
  positions. Hide the target relationship throughout and compare each direction
  with the same evidence before the transfer.
- **Recursion.** Does another application produce additional correct knowledge?
  Track newly answered questions, revisions, errors introduced and previously
  correct answers lost at each depth. Compare on the same questions with the
  same fallback. Count a repeated inference only once.
- **Representation.** What does each mathematical construct preserve, lose,
  duplicate or imply? Specify the queries it must answer. Compare its answers
  with direct inspection of the same occurrences. Prove equivalence where
  possible, or exhibit two inputs that collapse together despite requiring
  different answers. Measure space and work separately from accuracy.

Before a run, name the claim, comparator, denominator and what would count as a
win. Size the study for the number of cases where the procedures can actually
differ. Keep related material together when splitting sources. Report coverage,
paired gains and losses, uncertainty across independent sources and the scope of
any conclusion. Distinguish exploratory findings from fresh tests.

## Sentence construction as an independent check

Try continuations from a prefix, rearrangements, new sentences and gap filling.
State what text is visible. For each output, ask **does the result make sense as
written?** A plausible alternative can pass even if it says something else.

1. Accept an exact reproduction automatically when there is a known original.
2. Have a model judge every other distinct output in its context, including all
   outputs when there is no original. Hide the method and source answer. Keep
   the judge outside training and generation. Save the rubric and decisions and
   explain how uncertain judgments and disagreements were handled.
3. Report logical successes out of all attempts, including separate counts for
   exact matches, accepted alternatives and abstentions. If the task also
   requires relevance, factual accuracy or preserving a particular Meaning, test
   those separately.

[Experiment 1](allpairs/condition/logical/README.md) shows how to apply this
criterion to saved predictions. Older exact-match tables measure recovery of the
recorded wording. They leave the quality of alternatives open.
