# Supporting papers

These papers expand on
[Choosing Which Similarity Questions to Ask](../README.md). The
[examples](../examples/README.md) contain the implementations and benchmarks.
Run commands that use a bare filename from the examples directory.

## Comparing strategies

- [Testing algorithms for Similarity questions](experiments.md)
- [How close is Closest Rank to optimal?](bounds.md)
- [When is an answer most valuable?](gains.md)
- [Breaking ties in Closest Rank](tiebreak.md)
- [How much knowledge do we need to store?](memory.md)

## Deciding when to ask

- [How much does it help to choose the next question?](adaptivity.md)
- [When does prior knowledge make adaptivity useful?](prior_knowledge.md)
- [How does the number of rounds affect the number of questions?](rounds.md)
- [Is one opportunity to change our questions enough?](two_rounds.md)
- [What does it cost to ask questions in fewer rounds?](tradeoff.md)
- [How many rounds does an optimal strategy need?](frontier.md)
- [Should the answers change how many rounds we budget?](cost_policy.md)

## Batching questions and changing strategies

- [How many Closest Rank questions can we ask at once?](batch_closest.md)
- [When should Closest Rank wait for an answer?](adaptive_batch.md)
- [When should we ask everything that's left?](last_round.md)
- [Should we try matching before choosing a pivot?](handoff.md)
- [When should we stop matching and send larger batches?](switching.md)
- [When should we switch strategies?](switch_bounds.md)
- [When should we add a second pivot?](multipivot.md)
- [How much should we spend to save a round of quicksort?](pivot_policy.md)

## CPU and GPU measurements

- [Choosing a ranking algorithm on a Ryzen CPU and a Radeon GPU](hardware.md)
- [Which algorithm works best on a CPU?](cpu.md)
- [Which Similarity algorithms run fastest on the integrated GPU?](gpu.md)
- [How fast can we rank Entities from numerical features?](bf16.md)
