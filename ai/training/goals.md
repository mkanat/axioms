# What should we be able to learn from text?

Start with a supplied token set and the relationships in
[Similarity from Symbols](../symbols.md). The unit under study might be a
phrase, sentence, exchange or whole document. Say which boundaries matter and
what counts as one occurrence. **Mass discovery is deferred.** Preserve the
identity of each supplied token. Discovering which collections of symbols should
themselves count as units remains a future question.

## Questions for experimenters

- **Mobility.** Where can a token occur grammatically, given the other
  relationships? **Grammatical correctness is the sole success criterion.**
  Separate positions witnessed together in one occurrence from combinations we
  infer are possible. Test the latter on new documents or by judging the
  constructions they allow. Count valid positions excluded as well as invalid
  ones admitted. Absence from the corpus alone establishes neither.
- **Meaning.** The eventual construction goal is logical coherence. Which
  occurrences express the same concept? Which uses of the same token differ?
  Test both directions with independently checked examples, especially where two
  readings fit the same position. An acceptable substitution can change the
  concept.
- **Reciprocity.** Can known relationships of one kind reveal unknown
  relationships of another? For example, use shared positions to propose a
  common Meaning, then ask whether the proposed Meaning predicts further
  positions. Hide the target relationship throughout and compare each direction
  with the same evidence before the transfer.
- **Recursion (deferred).** Does another application produce additional correct
  knowledge? Track newly answered questions, revisions, errors introduced and
  previously correct answers lost at each depth. Compare on the same questions
  with the same fallback. Count a repeated inference only once.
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
State what text is visible and which question the experiment tests.

- **Mobility.** Is the construction grammatical as written? Count every
  grammatical result as a success, even if it makes no sense. For example, “The
  theorem drank the window” passes. “The theorem drink the window” fails because
  the subject and verb disagree.
- **Meaning.** Does the result make sense in context? A coherent alternative can
  say something different from the original. If the task requires preserving a
  specific concept, test that separately.

Accept an exact reproduction automatically when there is a known original. Have
a model judge every other distinct output in context, including all outputs when
there is no original. Hide the method and source answer. Keep the judge outside
training and generation. Save the rubric and decisions. Resolve disagreements on
the criterion under study. Two readers can both reject a sentence as illogical
and still disagree about its grammar.

Report successes out of all attempts, with separate counts for exact matches,
accepted alternatives, failures, uncertain cases and abstentions. If measuring
both grammar and coherence, report them separately. A coherence judgment never
changes the Mobility score.

The
[grammar follow-up to Experiment 1](allpairs/condition/logical/README.md#follow-up-on-grammar)
shows how to score Mobility from saved judgments. Older exact-match tables
measure recovery of the recorded wording and leave alternatives unassessed.
