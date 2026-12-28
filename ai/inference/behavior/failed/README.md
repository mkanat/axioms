# Failed hypotheses about model behavior

Each experiment found a counterexample to a proposed general rule. The
individual studies also report where the rule held.

## Do Similarity judgments determine the next token?

- [Witness](witness/) preserved every pairwise token distance in both embedding
  tables. Pythia's greedy answer still changed from dog to car.
- [Sequences](sequences/weights.md) preserved all 375 tested group comparisons
  after removing one weight. A greedy next-token choice still changed.

## Do the model's answers have the proposed meaning?

These tests concern the interpretation of Similarity. They do not measure model
size.

- [Judgments](judgments/) found contradictions among choices that survived
  reversing the options. Stable answers need not share a consistent ordering.
- [Senses](senses/) correctly inferred 333 geometric comparisons. Thirteen
  disagreed with the intended word sense.
- [Landmarks](landmarks/) tested whether a word in context behaves like a
  Collection of two fixed Entities. Six inferred answers disagreed with the
  model. The [geometric results](landmarks/coordinates.md) stand separately.
