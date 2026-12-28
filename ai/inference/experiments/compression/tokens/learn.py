"""Fit a new token embedding using only the paper's retained judgments."""

from __future__ import annotations

import argparse
from itertools import combinations
from pathlib import Path
from typing import TYPE_CHECKING

import torch
from ai.inference.experiments.behavior.failed.judgments.words import WORDS
from ai.inference.experiments.compression.tokens.basis import incident
from ai.inference.experiments.compression.tokens.premises import (
    INDEX,
    PAIRS,
    read_premises,
)
from ai.inference.experiments.compression.tokens.reduce import distances, satisfies

if TYPE_CHECKING:
    from ai.inference.experiments.compression.tokens.basis import Basis
    from torch import Tensor


def rows(table: Tensor) -> list[list[float]]:
    """Read a floating-point tensor without losing any of its bits of precision."""
    result: list[list[float]] = table.detach().cpu().double().numpy().tolist()
    return result


def _fit(basis: Basis, width: int, seed: int) -> Tensor:
    """Penalize each violated premise, with a unit margin for strict choices."""
    pairs = torch.triu_indices(basis.n, basis.n, offset=1)
    first, second, tie = [torch.tensor(a) for a in zip(*basis.facts, strict=True)]
    x = torch.randn(
        (basis.n, width),
        dtype=torch.float64,
        generator=torch.Generator().manual_seed(seed),
        requires_grad=True,
    )
    optimizer = torch.optim.LBFGS(
        [x], max_iter=250, history_size=50, line_search_fn="strong_wolfe"
    )

    def loss() -> Tensor:
        optimizer.zero_grad()
        values = (x[pairs[0]] - x[pairs[1]]).square().sum(dim=1)
        gap = values[second] - values[first]
        penalty = torch.where(tie, gap, (1 - gap).relu()).square().sum()
        penalty.backward()  # pyrefly: ignore[partially-unknown-type]
        return penalty

    optimizer.step(loss)  # pyrefly: ignore[partially-unknown-type]
    return x.detach().half()


def learn(basis: Basis, width: int, *, trials: int = 5) -> Tensor:
    """Return a binary16 table only if its exact distances satisfy every premise."""
    if any(
        basis.compare(i, j) is None
        for edges in incident(basis.n)
        for i, j in combinations(edges, 2)
    ):
        raise ValueError("Some token questions remain open")
    for trial in range(trials):
        proposal = _fit(basis, width, 100 * width + trial)
        if not proposal.isfinite().all():
            continue
        if satisfies(basis, distances(rows(proposal))):
            return proposal
    raise ValueError(f"No exact realization found at width {width}")


def check_runtime(table: Tensor, reference: list[int]) -> None:
    """Check both orders of every question using the actual CPU embedding layer."""
    n = len(table)
    layer = torch.nn.Embedding.from_pretrained(table)  # pyrefly: ignore[partially-unknown-type]
    points = layer(torch.arange(n)).double()
    # Evaluate in the deployed dtype for the distance computation (binary64).
    scores = (points[:, None] - points[None, :]).square().sum(dim=2)
    for a, edges in enumerate(incident(n)):
        others = [i for i in range(n) if i != a]
        for i, j in combinations(range(n - 1), 2):
            first, second = reference[edges[i]], reference[edges[j]]
            left = float(scores[(a, others[i])])
            right = float(scores[(a, others[j])])
            if (left < right, left > right) != (first < second, first > second):
                raise AssertionError(
                    f"Runtime changed question {(a, others[i], others[j])}"
                )


def fit_from_file(path: Path, widths: list[int]) -> Tensor:
    """Train without access to the original model or any unrecorded answers."""
    evidence = read_premises(path)
    for width in widths:
        try:
            table = learn(evidence, width)
        except ValueError as error:
            print(error)
        else:
            check_runtime(table, evidence.ranks())
            return table
    raise ValueError("No certified replacement found at the requested widths")


def main() -> None:
    """Reproduce a compact table and show a proof using only saved judgments."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", type=Path, nargs="+")
    parser.add_argument("--widths", nargs="+", type=int, default=[7, 8])
    parser.add_argument(
        "--ask",
        nargs=3,
        choices=WORDS,
        default=["cat", "dog", "car"],
        metavar=("ANCHOR", "LEFT", "RIGHT"),
    )
    args = parser.parse_args()
    if len(set(args.ask)) != 3:
        parser.error("A Similarity question needs three distinct tokens")
    if min(args.widths) < 1:
        parser.error("Embedding widths must be positive")
    torch.set_num_threads(1)
    a, b, c = args.ask
    i, j = INDEX[frozenset((a, b))], INDEX[frozenset((a, c))]
    for path in args.files:
        basis = read_premises(path)
        print(path.name, len(basis.facts), "premises")
        if basis.compare(i, j) is None:
            parser.error(f"{path.name} leaves this question open")
        chain = basis.proof(i, j)
        print(
            "Supplied directly"
            if len(chain) == 1
            else f"Inferred from {len(chain)} premises"
        )
        for f in chain:
            print(PAIRS[f.first], "=" if f.equal else "<", PAIRS[f.second])
        table = fit_from_file(path, args.widths)
        d = distances(rows(table))
        answer = b if d[i] < d[j] else c if d[j] < d[i] else "equal"
        print(a, "chooses", answer, "in", table.shape[1], "dimensions")


if __name__ == "__main__":
    main()
