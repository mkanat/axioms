"""Exhaust the binary linear family and both ways of recovering its answers."""

from __future__ import annotations

from itertools import combinations
from typing import TYPE_CHECKING

import torch
from torch.linalg import cholesky
from torch.nn.functional import linear

if TYPE_CHECKING:
    from torch import Tensor


def _certificate(scores: Tensor) -> Tensor:
    """Recover local ranks using only the ordered IDs and adjacent comparisons."""
    models, n, _ = scores.shape
    # Exclude the diagonal by placing it last. Each other entry lies in [-1, 1].
    order = (scores + 2 * torch.eye(n)).argsort(dim=2)[:, :, :-1]
    ordered = scores.gather(2, order)
    steps = ordered.diff(dim=2).sign().long()
    if steps.shape != (models, n, n - 2) or (steps < 0).any():
        raise ValueError("Invalid adjacent comparisons")
    # A tie keeps the rank. Each strict step increments it by one.
    start = torch.zeros((models, n, 1), dtype=torch.long)
    ranks = torch.cat((start, steps.cumsum(dim=2)), dim=2)
    return torch.zeros_like(scores, dtype=torch.long).scatter_(2, order, ranks)


@torch.inference_mode()
def verify(n: int = 7) -> tuple[int, int, int]:
    """Check every question in every model for a small number of entities."""
    if not 3 <= n <= 7:
        raise ValueError("Exhaustion is limited to 3 through 7 entities")
    reference = n - 1
    pairs = list(combinations(range(reference), 2))
    m = len(pairs)
    labels = torch.arange(1 << m)
    weights = (2 * ((labels[:, None] >> torch.arange(m)) & 1) - 1).float()
    # A single call evaluates all bias-free linear models, one per weight row.
    inputs = torch.zeros((n, n, m))
    for i, (a, b) in enumerate(pairs):
        inputs[(a, b, i)] = inputs[(b, a, i)] = 1
    scores = linear(inputs, weights).permute(2, 0, 1)

    # Numerical cross-check of the proof, using the Gram matrix scaled by 2n.
    if not torch.equal(scores, scores.transpose(1, 2)):
        raise ValueError("Asymmetric scores")
    cholesky(n * torch.eye(n - 1) + n - scores[:, :-1, :-1])

    questions = [
        (a, b, c)
        for a in range(n)
        for b, c in combinations(range(n), 2)
        if a not in {b, c}
    ]
    anchor, left, right = torch.tensor(questions).T

    def answers(values: Tensor) -> Tensor:
        return (
            (values[:, anchor, left] - values[:, anchor, right]).sign().to(torch.int8)
        )

    truth = answers(scores)
    observed = truth[:, [questions.index((a, b, reference)) for a, b in pairs]]
    recovered = ((observed > 0).long() << torch.arange(m)).sum(dim=1)
    if not torch.equal(observed.float(), weights) or not torch.equal(recovered, labels):
        raise ValueError("The reference failed to distinguish models")
    decoded = torch.zeros_like(scores, dtype=torch.int8)
    for i, (a, b) in enumerate(pairs):
        decoded[:, a, b] = decoded[:, b, a] = observed[:, i]
    if not torch.equal(answers(decoded), truth):
        raise ValueError("Reference decoder lost an answer")
    if not torch.equal(answers(_certificate(scores)), truth):
        raise ValueError("The adjacent comparisons lost an answer")
    return len(labels), m, len(questions)


if __name__ == "__main__":
    torch.set_num_threads(1)
    models, bits, total = verify()
    print(f"{models:,} distinct models, {bits} binary weights per model")
    print(f"{bits} reference queries recover all {total} answers")
    print(f"Both decoders matched {models * total:,} answers each")
