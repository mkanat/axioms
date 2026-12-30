# Experiments on inference from Similarity

- [Which inference algorithm should we use?](algorithms/) compares seven methods
  for finding every possible answer on synthetic and Space AI data.
- [Which algorithms work well together?](algorithms/combinations/) tests
  shortcuts, combinations and cases where the extra work slows inference.
- [When should Similarity rules feed into one another?](algorithms/propagation/)
  compares repeated inference with specialized algorithms and direct solvers.
- [Functional compression](functional/) compares methods for deriving an exact
  function from a fixed list of ranks.
- [What do model comparisons mean?](behavior/) tests whether Similarity
  judgments predict word senses and next-token choices.
- [Can Similarity inference eliminate neural network weights?](compression/)
  tests which token judgments can be inferred, when the original weights can be
  recovered and what a language model still needs to answer.
- [A network with grouped observations](neural/) learns to use common
  intermediaries. A control can also improve just by counting wins.
- [A Transformer with individual comparison tokens](transformer/) tests the
  effect of changing the training examples while holding model size fixed.
- [Validation on 5,000 human rankings](validation/) measures how much the audit
  changes a model comparison and how many questions the assistant saves.
