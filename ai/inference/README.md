# Inference from Similarity

If Alice is more like Bob than Carol, and more like Carol than David, we already
know whether she's more like Bob or David. How many questions can we answer this
way?

- [Inference from Similarity](../inference.md) introduces the rules and shows
  how they work with three Entities.
- [Choosing Which Similarity Questions to Ask](heuristic/) compares three
  strategies for larger groups.
- [Research notes on four Entities](notes/notes.md) count the possible answers
  and explore how many questions it takes to settle them all.

## Tools for working with comparisons

- [Audit a benchmark](audit/) to find test answers that already follow from the
  training set, see the proof for each and compare scores on open questions.
- [Collect judgments](labeler/) to finish a ranking from a partial CSV file. The
  assistant asks one question at a time and saves progress.
- [Validation on 5,000 human rankings](validation/) measures how much the audit
  changes a model comparison and how many questions the assistant saves.

## Neural experiments

- [What do model comparisons mean?](behavior/) tests whether Similarity
  judgments predict word senses and next-token choices.
- [Can Similarity inference eliminate neural network weights?](compression/)
  tests which token judgments can be inferred, when the original weights can be
  recovered and what a language model still needs to answer.
- [A network with grouped observations](neural/) learns to use common
  intermediaries. A control can also improve just by counting wins.
- [A Transformer with individual comparison tokens](transformer/) tests the
  effect of changing the training examples while holding model size fixed.
