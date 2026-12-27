"""Study pivot choice and cross-list inference when sorting by Similarity."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING, NamedTuple

import torch

from batched_rank import direct_ranks, random_distances, sync_time
from similarity import check_entity_count

if TYPE_CHECKING:
    from torch import Tensor

    from batched_rank import Oracle


def _reuse(
    ask: Oracle, ranks: Tensor, a: Tensor, b: Tensor, c: Tensor
) -> tuple[Tensor, int]:
    """Use B's and C's partially sorted lists to compare AB and AC via BC."""
    ba, bc = ranks[(b, a)], ranks[(b, c)]
    cb, ca = ranks[(c, b)], ranks[(c, a)]
    left = (ba - bc).sign()
    right = (cb - ca).sign()
    unknown = (
        ((left == 0) & (ba % 2 == 1))
        | ((right == 0) & (ca % 2 == 1))
        | (left * right < 0)
    )
    send = torch.nonzero(unknown).flatten()
    sign = (left + right).sign()
    if send.numel():
        sign[send] = ask(a[send], b[send], c[send]).long()
    return sign, send.numel()


def _choose(group: Tensor, priority: Tensor, work: Tensor) -> Tensor:
    """Choose earliest item among those with the best priority in its group."""
    best = work.scatter_reduce_(0, group, priority, reduce="amin", include_self=False)[
        group
    ]
    pos = torch.arange(group.numel(), device=group.device)
    candidates = torch.where(priority == best, pos, group.numel())
    return work.scatter_reduce_(
        0, group, candidates, reduce="amin", include_self=False
    )[group]


class Policy(NamedTuple):
    """pivots=0 switches to two pivots when a quarter of the items are left."""

    pivots: int
    balanced: bool
    reuse: bool


class _State:
    """Live rank intervals [lo, hi) in random pivot priority order."""

    def __init__(self, n: int, device: str, seed: int):
        self.n: int = n
        width = n - 1
        rng = torch.Generator(device=device).manual_seed(seed)
        ids = torch.randperm(n * width, device=device, generator=rng)
        self.a: Tensor = ids // width
        self.b: Tensor = ids % width
        self.b += self.b >= self.a
        self.lo: Tensor = torch.zeros_like(ids)
        self.hi: Tensor = torch.full_like(ids, width)
        self.work: Tensor = torch.empty_like(ids)
        # Twice the lower endpoint, plus one if still active.
        self.ranks: Tensor = torch.ones((n, n), device=device, dtype=torch.long)
        self.centers: Tensor = torch.full_like(self.ranks, width)

    def select(
        self, group: Tensor, pos: Tensor, policy: Policy, rounds: int
    ) -> list[Tensor]:
        """Choose random references or use the reverse intervals' centers."""
        actual = policy.pivots or (1 if pos.numel() > self.work.numel() // 4 else 2)
        selected: list[Tensor] = []
        for p in range(actual):
            if policy.balanced and rounds:
                target = (
                    self.lo + self.hi
                    if actual == 1
                    else 2 * (self.lo + (p + 1) * (self.hi - self.lo) // 3)
                )
                priority = (self.centers[(self.b, self.a)] - target).abs()
                if p:
                    priority[pos == selected[0]] = 3 * self.n
                pivot = _choose(group, priority, self.work)
            else:
                pivot = self.work.scatter_reduce_(
                    0, group, pos, reduce="amax" if p else "amin", include_self=False
                )[group]
            selected.append(pivot)
        return selected

    def answers(
        self, ask: Oracle, pos: Tensor, selected: list[Tensor], *, reuse: bool
    ) -> tuple[Tensor, int]:
        """Ask the whole round at once, counting the pair of references once."""
        pivots = torch.stack(selected)
        need = pos != pivots
        if len(selected) == 2:
            need[1] &= pos != selected[0]
        rows, items = torch.nonzero(need, as_tuple=True)
        a, b, c = self.a[items], self.b[items], self.b[pivots[(rows, items)]]
        signs = torch.zeros_like(pivots)
        count = items.numel()
        if count:
            if reuse:
                values, count = _reuse(ask, self.ranks, a, b, c)
            else:
                values = ask(a, b, c).long()
            signs[(rows, items)] = values
        if len(selected) == 2:
            signs[1] = torch.where(
                pos == selected[0], -signs[(0, selected[1])], signs[1]
            )
        return signs, count

    def partition(self, group: Tensor, signs: Tensor, *, balanced: bool) -> None:
        """Intersect the rank intervals implied by each reference."""
        lo, hi = self.lo, self.hi
        done = torch.zeros_like(lo, dtype=torch.bool)
        for sign in signs:
            start = (
                self.lo
                + self.work.scatter_reduce_(
                    0, group, (sign < 0).long(), reduce="sum", include_self=False
                )[group]
            )
            end = (
                start
                + self.work.scatter_reduce_(
                    0, group, (sign == 0).long(), reduce="sum", include_self=False
                )[group]
            )
            lo = torch.maximum(
                lo, torch.where(sign < 0, self.lo, torch.where(sign == 0, start, end))
            )
            hi = torch.minimum(
                hi, torch.where(sign > 0, self.hi, torch.where(sign == 0, end, start))
            )
            done |= sign == 0
        active = (~done) & (hi - lo > 1)
        self.ranks[(self.a, self.b)] = 2 * lo + active
        if balanced:
            self.centers[(self.a, self.b)] = lo + hi
        keep = torch.nonzero(active).flatten()
        self.a, self.b, self.lo, self.hi = (
            self.a[keep],
            self.b[keep],
            lo[keep],
            hi[keep],
        )


def infer(
    n: int, ask: Oracle, device: str, seed: int, policy: Policy
) -> tuple[Tensor, int, int]:
    """Recover all local ranks. The oracle returns a vector of -1, 0 or +1."""
    check_entity_count(n)
    if policy.pivots not in {0, 1, 2}:
        raise ValueError("Choose one or two pivots or zero for automatic switching")
    state = _State(n, device, seed)
    rounds = count = 0
    while state.a.numel():
        group = state.a * (n - 1) + state.lo
        pos = torch.arange(group.numel(), device=device)
        selected = state.select(group, pos, policy, rounds)
        signs, asked = state.answers(
            ask, pos, selected, reuse=policy.reuse and rounds > 0
        )
        state.partition(group, signs, balanced=policy.balanced)
        rounds += int(asked > 0)
        count += asked
    state.ranks //= 2
    state.ranks.fill_diagonal_(-1)
    return state.ranks, count, rounds


def benchmark(n: int, samples: int, device: str, *, strict: bool) -> None:
    """Check all ranks against direct sorting for matched seeds."""
    results: dict[tuple[int, bool, bool], list[tuple[int, int, float]]] = {}
    for sample in range(samples):
        seed = 42 + 2 * sample
        rng = torch.Generator(device=device).manual_seed(seed)
        d = random_distances(n, device, rng, strict=strict)
        d.fill_diagonal_(torch.iinfo(d.dtype).max)
        reference = direct_ranks(d)

        def ask(a: Tensor, b: Tensor, c: Tensor, d: Tensor = d) -> Tensor:
            return (d[(a, b)] - d[(a, c)]).sign()

        for pivots in (1, 2, 0):
            for balanced in (False, True):
                for reuse in (False, True):
                    start = sync_time(device)
                    ranks, count, rounds = infer(
                        n,
                        ask,
                        device,
                        seed + 1,
                        Policy(pivots, balanced, reuse),
                    )
                    elapsed = sync_time(device) - start
                    if not torch.equal(ranks, reference):
                        raise ValueError("Rank mismatch")
                    results.setdefault((pivots, balanced, reuse), []).append(
                        (count, rounds, elapsed)
                    )
    for key, values in results.items():
        print(
            n,
            strict,
            *key,
            *[round(sum(column) / samples, 6) for column in zip(*values, strict=True)],
            flush=True,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("n", nargs="+", type=int)
    parser.add_argument("--samples", type=int, default=10)
    parser.add_argument("--device", choices=["cpu", "cuda"], default="cpu")
    parser.add_argument("--threads", type=int, default=8)
    args = parser.parse_args()
    torch.set_num_threads(args.threads)
    for size in args.n:
        for distinct in (True, False):
            benchmark(size, args.samples, args.device, strict=distinct)
