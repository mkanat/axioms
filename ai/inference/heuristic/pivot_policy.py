"""Choose one pivot, two pivots or a final batch using the price of a round."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

import torch

from batched_rank import direct_ranks, random_distances
from multipivot import Policy, _State, infer  # ruff: ignore[import-private-name] -- use the same partition engine.
from similarity import check_entity_count

if TYPE_CHECKING:
    from torch import Tensor

    from batched_rank import Oracle


def _finish(state: _State, group: Tensor, ask: Oracle) -> int:
    """Compare each unordered pair within a remaining group exactly once."""
    order = group.argsort()
    labels = group[order]
    starts = torch.ones_like(labels, dtype=torch.bool)
    starts[1:] = labels[1:] != labels[:-1]
    pos = torch.arange(labels.numel())
    first = torch.where(starts, pos, 0).cummax(0).values
    # Pair each entry with all entries to its left in the same group.
    counts = pos - first
    right = torch.repeat_interleave(pos, counts)
    left = (
        torch.arange(right.numel()) - (counts.cumsum(0) - counts)[right] + first[right]
    )
    i, j = order[left], order[right]
    signs = ask(state.a[i], state.b[i], state.b[j])
    ranks = state.lo.scatter_add(0, i, (signs > 0).long())
    ranks.scatter_add_(0, j, (signs < 0).long())
    state.ranks[(state.a, state.b)] = 2 * ranks
    return right.numel()


def adaptive(
    n: int, ask: Oracle, seed: int, price: int, *, allow_second: bool = True
) -> tuple[Tensor, int, int]:
    """Limit extra questions in this round to the cost of one round trip."""
    check_entity_count(n)
    if price < 0:
        raise ValueError("Price must be nonnegative")
    if n == 2:
        return torch.tensor([[-1, 0], [0, -1]]), 0, 0
    state = _State(n, "cpu", seed)
    count = rounds = 0
    while state.a.numel():
        group = state.a * (n - 1) + state.lo
        entries = group.numel()
        groups = int(torch.count_nonzero(torch.bincount(group)))
        one = entries - groups
        all_pairs = int((state.hi - state.lo - 1).sum()) // 2
        rounds += 1
        if all_pairs <= min(one + price, n * (n - 1)):
            count += _finish(state, group, ask)
            break
        pivots = 2 if allow_second and entries - 2 * groups <= price else 1
        pos = torch.arange(entries)
        selected = state.select(
            group, pos, Policy(pivots, balanced=True, reuse=False), rounds - 1
        )
        signs, asked = state.answers(ask, pos, selected, reuse=False)
        state.partition(group, signs, balanced=True)
        count += asked
    state.ranks //= 2
    state.ranks.fill_diagonal_(-1)
    return state.ranks, count, rounds


def benchmark(n: int, samples: int, prices: list[int], *, strict: bool) -> None:
    """Compare costs on symmetric matrices with identical pivot priorities."""
    results: dict[tuple[int, str], list[tuple[int, int]]] = {}
    for sample in range(samples):
        seed = 42 + 2 * sample
        rng = torch.Generator().manual_seed(seed)
        d = random_distances(n, "cpu", rng, strict=strict)
        d.fill_diagonal_(torch.iinfo(d.dtype).max)
        reference = direct_ranks(d)

        def ask(a: Tensor, b: Tensor, c: Tensor, d: Tensor = d) -> Tensor:
            return (d[(a, b)] - d[(a, c)]).sign()

        for pivots, name in enumerate(("switch", "one", "two")):
            ranks, count, rounds = infer(
                n, ask, "cpu", seed + 1, Policy(pivots, balanced=True, reuse=False)
            )
            if not torch.equal(ranks, reference):
                raise ValueError("Baseline rank mismatch")
            for price in prices:
                results.setdefault((price, name), []).append((count, rounds))
        for price in prices:
            for name in ("adaptive", "finish"):
                ranks, count, rounds = adaptive(
                    n, ask, seed + 1, price, allow_second=name == "adaptive"
                )
                if not torch.equal(ranks, reference):
                    raise ValueError("Adaptive rank mismatch")
                results.setdefault((price, name), []).append((count, rounds))
    for (price, name), values in sorted(results.items()):
        q, r = (sum(col) / samples for col in zip(*values, strict=True))
        print(
            n,
            strict,
            price,
            name,
            round(q, 1),
            round(r, 2),
            round(q + price * r, 1),
            flush=True,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("n", nargs="+", type=int)
    parser.add_argument("--samples", type=int, default=10)
    parser.add_argument(
        "--prices", nargs="+", type=int, default=[100, 1000, 10000, 100000]
    )
    args = parser.parse_args()
    torch.set_num_threads(8)
    for size in args.n:
        for distinct in (True, False):
            benchmark(size, args.samples, args.prices, strict=distinct)
