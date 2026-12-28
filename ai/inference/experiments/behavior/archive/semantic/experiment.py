"""Remove exactly the judgments forced by fixed-anchor Transitivity on SUSHI."""

from __future__ import annotations

import argparse
from itertools import combinations, pairwise
from pathlib import Path
from typing import TYPE_CHECKING, override

import torch
from ai.inference.experiments.behavior.archive.semantic.catalog import (
    CycleError,
    proof,
    retain,
)
from ai.inference.experiments.validation.sushi import orders
from torch import nn

if TYPE_CHECKING:
    from torch import Tensor

ITEMS = 10
PAIRS = list(combinations(range(ITEMS), 2))


class Ranker(nn.Module):
    """Fit a preference per item or allow a nonlinear pair interaction."""

    def __init__(self, users: int, *, pairwise: bool):
        """Use identical dimensions in the two models."""
        super().__init__()
        self.users = nn.Embedding(users, 16)
        self.items = nn.Embedding(ITEMS, 16)
        self.layer = nn.Linear(32, 16)
        self.head = nn.Linear(16, 1, bias=False)
        self.pairwise = pairwise

    def _features(self, user: Tensor, item: Tensor) -> Tensor:
        x = torch.cat((self.users(user), self.items(item)), dim=-1)
        features: Tensor = self.layer(x).tanh()
        return features

    @override
    def forward(self, user: Tensor, left: Tensor, right: Tensor) -> Tensor:
        """Compare two items for a fixed user."""
        a, b = self._features(user, left), self._features(user, right)
        if self.pairwise:
            result: Tensor = self.head((a - b).tanh())
        else:
            result = self.head(a) - self.head(b)
        return result.squeeze(-1)


def _fit(labels: Tensor, seen: Tensor, seed: int, *, pairwise: bool) -> Tensor:
    """Train on observed pairs, then return the frozen model's complete answers."""
    torch.default_generator.manual_seed(seed)
    model = Ranker(len(labels), pairwise=pairwise)
    optimizer = torch.optim.Adam(model.parameters(), lr=0.01)
    loss = nn.BCEWithLogitsLoss()
    left, right = torch.triu_indices(ITEMS, ITEMS, 1)
    users, pairs = seen.nonzero(as_tuple=True)
    for _ in range(1000):
        idx = torch.randint(len(users), (512,))
        u, p = users[idx], pairs[idx]
        logits = model(u, left[p], right[p])
        optimizer.zero_grad()
        loss(logits, labels[(u, p)].float()).backward()
        optimizer.step()  # pyrefly: ignore[partially-unknown-type]

    with torch.inference_mode():
        u, p = torch.meshgrid(
            torch.arange(len(labels)), torch.arange(len(PAIRS)), indexing="ij"
        )
        output: Tensor = model.eval()(u, left[p], right[p])
        if not output.isfinite().all():
            raise ValueError("Nonfinite comparison")
        return output >= 0  # Canonical lower item ID wins an exact tie.


def reduce_answers(answers: list[list[bool]]) -> bytes | None:
    """Withhold the whole replacement on any cycle. Otherwise check every proof."""
    if not answers:
        raise ValueError("Expected at least one user's judgments")
    chains = bytearray()
    failures = 0
    for user, row in enumerate(answers):
        try:
            chains.extend(retain(ITEMS, row))
        except CycleError as cycle:
            if not failures:
                print(f"  User {user} contradicts transitivity with {cycle}")
            failures += 1
    if failures:
        print(f"  Rejected the model because {failures} users have cycles.")
        return None

    retained = bytes(chains)
    for user, row in enumerate(answers):
        chain = retained[user * ITEMS : (user + 1) * ITEMS]
        observed = {
            (a, b) if first else (b, a)
            for (a, b), first in zip(PAIRS, row, strict=True)
        }
        for a, b in PAIRS:
            path = proof(chain, a, b)
            if (
                {path[0], path[-1]} != {a, b}
                or (path[0], path[-1]) not in observed
                or proof(chain, b, a) != path
                or any(edge not in observed for edge in pairwise(path))
            ):
                raise ValueError(f"Invalid deduction for user {user}, items {a}, {b}")
    premises = len(answers) * (ITEMS - 1)
    inferred = len(answers) * len(PAIRS) - premises
    print(
        f"  Verified {premises} premises and {inferred} deductions from {len(retained)} bytes."
    )
    print("  User 0 retained judgments", " > ".join(map(str, retained[:ITEMS])))
    return retained


def main() -> None:
    """Compare the two models using the same training examples and initialization."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sushi", type=Path, required=True)
    args = parser.parse_args()
    torch.set_num_threads(1)
    ranks = torch.tensor([[int(x) for x in row] for row in orders(args.sushi)]).argsort(
        1
    )
    left, right = torch.triu_indices(ITEMS, ITEMS, 1)
    labels = ranks[:, left] < ranks[:, right]
    for seed in range(3):
        rng = torch.Generator().manual_seed(1000 + seed)
        seen = torch.rand(labels.shape, generator=rng).argsort(1) < 36
        for interaction in (False, True):
            answers = _fit(labels, seen, seed, pairwise=interaction)
            accuracy = float((answers[~seen] == labels[~seen]).float().mean())
            mode = "pair" if interaction else "score"
            print(f"Seed {seed}, {mode}, held-out accuracy {accuracy:.2%}")
            reduce_answers(answers.tolist())  # pyrefly: ignore[partially-unknown-type]


if __name__ == "__main__":
    main()
