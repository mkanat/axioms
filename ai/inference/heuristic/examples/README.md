# Example implementations

Start with [Choosing Which Similarity Questions to Ask](../README.md) for the
algorithms and the [supporting papers](../support/README.md) for the
experiments.

From the repository root, enumerate the 3,147 possible answer sheets for four
Entities and see how many questions Closest Rank asks for each.

```sh
python3 ai/inference/heuristic/examples/heuristic.py 4
```

## Choosing an implementation

- [Closest Rank](heuristic.py) uses the
  [shared Similarity definitions](similarity.py). Compare it with the
  [incremental](incremental.py) and [compact](compact.py) versions or
  [sort each list separately](local_sort.py).
- [Benchmark the strategies](benchmark.py) on the same input and check their
  answers. The [experiment notes](../support/experiments.md) include commands
  for C++ and PyTorch.
- [Batch independent questions](batch_closest.py),
  [adapt the batch](adaptive_batch.py) or [switch to partitioning](handoff.py).
- [Rank in batches with PyTorch](batched_rank.py) or compare the
  [native CPU](cpu.cpp) and [GPU](gpu.py) implementations using the
  [hardware instructions](../support/hardware.md).
