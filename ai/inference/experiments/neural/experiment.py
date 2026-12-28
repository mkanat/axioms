"""Train two small networks on one-anchor Similarity questions and test frozen weights."""

from __future__ import annotations

import csv
import sys
from itertools import product
from typing import TYPE_CHECKING

import torch
from torch import nn

if TYPE_CHECKING:
    from torch import Tensor

TRAIN_N = 32
STEPS = 500
BATCH = 256
TRIALS = 10_000
SEEDS = 5


def sample(rng: torch.Generator, n: int, p: float, size: int) -> tuple[Tensor, Tensor]:
    """Draw a fresh random ranking for each example. Hold out AB vs AC."""
    ranks = torch.rand((size, n - 1), dtype=torch.float64, generator=rng)
    # Each intermediary D yields signs of AD - AB and AD - AC.
    signs = (ranks[:, 2:, None] - ranks[:, None, :2]).sign().long()
    if (signs == 0).any() or (ranks[:, 0] == ranks[:, 1]).any():
        raise ValueError("Coincident ranks in strict-order sample")
    known = torch.rand(signs.shape, generator=rng) < p
    return signs * known, (ranks[:, 0] < ranks[:, 1]).float()


def counts(pairs: Tensor) -> tuple[Tensor, Tensor]:
    """Count input rows for sum pooling, retaining or erasing shared identities."""
    # Encode (-1,-1) through (+1,+1) as 0 through 8 in lexicographic order.
    ids = 3 * pairs[:, :, 0] + pairs[:, :, 1] + 4
    hist = torch.zeros((len(pairs), 9)).scatter_add_(
        1, ids, torch.ones_like(ids).float()
    )
    # In the control, split every (x,y) into (x,0) and (0,y).
    split = torch.zeros_like(hist)
    matrix = hist.view(-1, 3, 3)
    split[:, 1::3] = matrix.sum(dim=2)
    split[:, 3:6] += matrix.sum(dim=1)
    # Exclude padding so that absent facts cannot accumulate a learned bias.
    hist[:, 4] = 0
    split[:, 4] = 0
    return hist, split


def network() -> nn.Sequential:
    """Score each possible two-sign input with a shared multilayer perceptron."""
    return nn.Sequential(
        nn.Linear(2, 16), nn.ReLU(), nn.Linear(16, 16), nn.ReLU(), nn.Linear(16, 1)
    )


def fit(seed: int) -> tuple[Tensor, Tensor]:
    """Optimize both networks on the same examples, then freeze the nine scores."""
    torch.default_generator.manual_seed(seed)
    rng = torch.Generator().manual_seed(100 + seed)
    models = nn.ModuleList([network(), network()])
    optimizer = torch.optim.Adam(models.parameters(), lr=0.01)
    inputs = torch.tensor(list(product((-1.0, 0.0, 1.0), repeat=2)))
    loss = nn.BCEWithLogitsLoss()
    for _ in range(STEPS):
        pairs, y = sample(rng, TRAIN_N, 0.5, BATCH)
        hist, split = counts(pairs)
        logits = hist @ models[0](inputs).flatten()
        baseline = split @ models[1](inputs).flatten()
        optimizer.zero_grad()
        (loss(logits, y) + loss(baseline, y)).backward()
        # PyTorch leaves Adam's optional closure untyped.
        optimizer.step()  # pyrefly: ignore[partially-unknown-type]
    models.eval()
    with torch.no_grad():
        return models[0](inputs).flatten(), models[1](inputs).flatten()


def probe(*, misleading: bool) -> tuple[Tensor, Tensor]:
    """Reverse one chain, either balancing counts or adding misleading evidence."""
    pairs = torch.zeros((2, TRAIN_N - 3, 2), dtype=torch.long)
    pairs[0, :3] = torch.tensor([[1, -1], [-1, 0], [0, 1]])
    if misleading:
        pairs[0, 3::2] = torch.tensor([-1, 0])
        pairs[0, 4::2] = torch.tensor([0, 1])
    pairs[1] = pairs[0].flip(1)
    return pairs, torch.tensor([1.0, 0.0])


def measure(scores: tuple[Tensor, Tensor], pairs: Tensor, y: Tensor) -> tuple[int, ...]:
    """Count successes overall and on questions settled by an observed chain."""
    hist, split = counts(pairs)
    forced = hist[:, 2] + hist[:, 6] > 0
    if ((hist[:, 6] > 0) & (y == 0) | (hist[:, 2] > 0) & (y == 1)).any():
        raise ValueError("Chain disagrees with answer")
    correct = ((hist @ scores[0]) > 0) == y
    control = ((split @ scores[1]) > 0) == y
    return (
        int(forced.sum()),
        int(correct.sum()),
        int(control.sum()),
        int(correct[forced].sum()),
        int(control[forced].sum()),
    )


def main() -> None:
    """Print raw test counts for independent training and evaluation seeds."""
    torch.set_num_threads(1)
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(
        (
            "seed",
            "condition",
            "n",
            "trials",
            "forced",
            "paired",
            "split",
            "paired_forced",
            "split_forced",
        )
    )
    for seed in range(SEEDS):
        scores = fit(seed)
        for label, misleading in (("balanced", False), ("misleading", True)):
            pairs, y = probe(misleading=misleading)
            writer.writerow((seed, label, TRAIN_N, 2, *measure(scores, pairs, y)))
        rng = torch.Generator().manual_seed(200 + seed)
        for n in (8, 16, 32, 64, 128, 512):
            for condition, p in (
                ("half", 0.5),
                ("budget", (TRAIN_N - 3) / (2 * (n - 3))),
            ):
                if condition == "budget" and n <= TRAIN_N:
                    continue
                pairs, y = sample(rng, n, p, TRIALS)
                writer.writerow(
                    (seed, condition, n, TRIALS, *measure(scores, pairs, y))
                )


if __name__ == "__main__":
    main()
