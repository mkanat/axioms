"""Batch Similarity questions using PyTorch tensors on CPU or GPU.

Only the oracle sees the test data. The solver receives ternary answers.
Run with --device cuda on a GPU with a CUDA build of PyTorch.
"""

from __future__ import annotations

import argparse
from collections.abc import Callable
from time import perf_counter

import torch
from torch import Tensor

from similarity import check_entity_count

type Oracle = Callable[[Tensor, Tensor, Tensor], Tensor]
FEATURES = 128
FEW_LEVELS = 5


def _ask_round(
    ask: Oracle, anchors: Tensor, others: Tensor, group: Tensor, first: Tensor
) -> tuple[Tensor, int]:
    """Ask every active group about one pivot, excluding each pivot itself.

    Return each alternative's answer relative to its pivot, and the number asked.
    The buffer `first` receives the position of each group's pivot.
    """
    positions = torch.arange(group.numel(), device=group.device)
    first.scatter_reduce_(0, group, positions, reduce="amin", include_self=False)
    pivot = first[group]
    asked = torch.nonzero(positions != pivot).flatten()
    sign = torch.zeros_like(group)
    if asked.numel():
        sign[asked] = ask(anchors[asked], others[asked], others[pivot[asked]]).long()
    return sign, asked.numel()


def _split(
    lo: Tensor, hi: Tensor, group: Tensor, sign: Tensor, buffers: tuple[Tensor, Tensor]
) -> tuple[Tensor, Tensor, Tensor]:
    """Compute the new rank intervals and indices of unresolved alternatives."""
    lower, equal = buffers
    lower.scatter_reduce_(0, group, (sign < 0).long(), reduce="sum", include_self=False)
    equal.scatter_reduce_(
        0, group, (sign == 0).long(), reduce="sum", include_self=False
    )
    mid = lo + lower[group]
    end = mid + equal[group]
    next_lo = torch.where(sign < 0, lo, torch.where(sign == 0, mid, end))
    next_hi = torch.where(sign < 0, mid, hi)
    # A tie group has its final rank, as does a singleton on either side.
    keep = torch.nonzero((sign != 0) & (next_hi - next_lo > 1)).flatten()
    return next_lo, next_hi, keep


def _shuffled_pairs(n: int, device: str, seed: int) -> tuple[Tensor, Tensor]:
    """Return every ordered pair of distinct Entities in random order.

    The order fixes the pivot priority in every subproblem.
    """
    width = n - 1
    rng = torch.Generator(device=device).manual_seed(seed)
    ids = torch.randperm(n * width, device=device, generator=rng)
    anchors = ids // width
    others = ids % width
    others += (others >= anchors).long()
    return anchors, others


def infer(n: int, ask: Oracle, device: str, seed: int = 42) -> tuple[Tensor, int, int]:
    """Return local ranks, number of questions and adaptive rounds.

    ask(a,b,c) returns -1 if AB < AC, 0 on equality, +1 if AB > AC.
    The local rank of AB counts strictly closer alternatives at A.
    The diagonal has value -1. Answers must be mutually consistent.
    """
    check_entity_count(n)
    anchors, others = _shuffled_pairs(n, device, seed)
    ranks = torch.full((n, n), -1, dtype=torch.long, device=device)
    lo = torch.zeros_like(anchors)
    hi = torch.full_like(anchors, n - 1)
    count = rounds = 0
    # Each group owns [lo,hi) in its row, so the left endpoint identifies it.
    first = torch.empty_like(anchors)
    buffers = (torch.empty_like(anchors), torch.empty_like(anchors))
    while anchors.numel():
        group = anchors * (n - 1) + lo
        sign, asked = _ask_round(ask, anchors, others, group, first)
        count += asked
        rounds += int(asked > 0)
        lo, hi, keep = _split(lo, hi, group, sign, buffers)
        ranks[(anchors, others)] = lo
        anchors, others = anchors[keep], others[keep]
        lo, hi = lo[keep], hi[keep]
    return ranks, count, rounds


def direct_ranks(distances: Tensor) -> Tensor:
    """Compute reference ranks when pairwise numerical distances are available."""
    values, order = distances.sort(dim=1)
    positions = torch.arange(values.size(1), device=values.device)
    starts = values != values.roll(1, dims=1)
    starts[:, 0] = True
    sorted_ranks = torch.where(starts, positions, 0).cummax(dim=1).values
    result = torch.empty_like(sorted_ranks).scatter_(1, order, sorted_ranks)
    result.fill_diagonal_(-1)
    return result


def sync_time(device: str) -> float:
    """Include all outstanding GPU work in the timed region."""
    if device == "cuda":
        torch.cuda.synchronize()
    return perf_counter()


def feature_distances(n: int, device: str, rng: torch.Generator) -> Tensor:
    """Measure distances between random feature vectors with a BF16 product."""
    # +/-1 coordinates give exactly representable dot products in [-128,128].
    bits = torch.randint(2, (n, FEATURES), device=device, generator=rng)
    features = (2 * bits - 1).to(torch.bfloat16)
    start = sync_time(device)
    gram = features @ features.T
    print(f"BF16 matrix product: {sync_time(device) - start:.6f} s")
    if not torch.equal(gram.float(), features.float() @ features.float().T):
        raise ValueError("BF16 dot products differ from reference")
    return FEATURES - gram.to(torch.int32)


def random_distances(
    n: int, device: str, rng: torch.Generator, *, strict: bool
) -> Tensor:
    """Draw a symmetric matrix of distinct distances, or of only a few levels."""
    size = n * (n - 1) // 2
    labels = (
        torch.randperm(size, device=device, generator=rng)
        if strict
        else torch.randint(FEW_LEVELS, (size,), device=device, generator=rng)
    )
    i, j = torch.triu_indices(n, n, offset=1, device=device)
    distances = torch.empty((n, n), dtype=torch.long, device=device)
    distances[(i, j)] = distances[(j, i)] = labels
    return distances


def benchmark(n: int, device: str, model: str, seed: int) -> None:
    """Run one synthetic problem and validate every rank against direct sorting."""
    rng = torch.Generator(device=device).manual_seed(seed)
    if model == "features":
        distances = feature_distances(n, device, rng)
    else:
        distances = random_distances(n, device, rng, strict=model == "strict")
    distances.fill_diagonal_(torch.iinfo(distances.dtype).max)

    def oracle(a: Tensor, b: Tensor, c: Tensor) -> Tensor:
        """Answer from the distances."""
        return (distances[(a, b)] - distances[(a, c)]).sign()

    start = sync_time(device)
    inferred, count, rounds = infer(n, oracle, device, seed + 1)
    inferred_at = sync_time(device)
    reference = direct_ranks(distances)
    sorted_at = sync_time(device)
    if not torch.equal(inferred, reference):
        raise ValueError("Incorrect inferred ranks")
    print(
        f"{device} {model} n={n}: {count} questions in {rounds} rounds, "
        f"{inferred_at - start:.6f} s. "
        f"Direct numerical sort: {sorted_at - inferred_at:.6f} s"
    )


def main() -> None:
    """Run one benchmark for each size on the command line."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("n", type=int, nargs="+")
    parser.add_argument("--device", choices=["cpu", "cuda"], default="cpu")
    parser.add_argument(
        "--model", choices=["strict", "five", "features"], default="strict"
    )
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--threads", type=int, default=8)
    args = parser.parse_args()
    torch.set_num_threads(args.threads)
    for size in args.n:
        benchmark(size, args.device, args.model, args.seed)


if __name__ == "__main__":
    main()
