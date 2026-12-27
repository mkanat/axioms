"""Compile trained comparison networks and verify every in-domain answer."""

from __future__ import annotations

import argparse
import csv
import sys
from itertools import combinations
from pathlib import Path
from statistics import median
from struct import Struct
from time import perf_counter
from typing import TYPE_CHECKING, override
from zlib import compress

import torch
from ai.inference.compression.semantic.catalog import (
    Choices,
    Scores,
    compile_choices,
    compile_scores,
)
from ai.inference.validation.sushi import orders
from torch import nn

if TYPE_CHECKING:
    from collections.abc import Callable

    from ai.inference.compression.semantic.catalog import Compiled
    from torch import Tensor

WIDTH = 16
STEPS = 1000
BATCH = 512
_FLOAT = Struct("<f")


class Ranker(nn.Module):
    """Learn a hidden representation of each user and item together."""

    def __init__(self, users: int, items: int, *, pairwise: bool):
        """Keep the same parameter count with or without a pair interaction."""
        super().__init__()
        self.users = nn.Embedding(users, WIDTH)
        self.items = nn.Embedding(items, WIDTH)
        self.layer = nn.Linear(2 * WIDTH, WIDTH)
        self.head = nn.Linear(WIDTH, 1, bias=False)
        self.pairwise = pairwise

    def _features(self, user: Tensor, item: Tensor) -> Tensor:
        x = torch.cat((self.users(user), self.items(item)), dim=-1)
        features: Tensor = self.layer(x).tanh()
        return features

    def _logit(self, left: Tensor, right: Tensor) -> Tensor:
        if self.pairwise:
            result: Tensor = self.head((left - right).tanh())
        else:
            result = self.head(left) - self.head(right)
        return result.squeeze(-1)

    def batch(self, user: Tensor, left: Tensor, right: Tensor) -> Tensor:
        """Compute a training minibatch."""
        return self._logit(self._features(user, left), self._features(user, right))

    @override
    def forward(self) -> tuple[Tensor, Tensor | None]:
        """Frozen API. Compute all canonical logits and any latent scalar scores."""
        m, n = self.users.num_embeddings, self.items.num_embeddings
        u, i = torch.meshgrid(torch.arange(m), torch.arange(n), indexing="ij")
        features = self._features(u, i)
        left, right = torch.triu_indices(n, n, 1)
        if not self.pairwise:
            scores: Tensor = self.head(features).squeeze(-1)
            return scores[:, left] - scores[:, right], scores
        # Limit intermediate activations to roughly 100,000 pairs per call.
        block = max(1, 100_000 // left.numel())
        chunks: list[Tensor] = []
        for start in range(0, m, block):
            x = features[start : start + block]
            chunks.append(self._logit(x[:, left], x[:, right]))
        return torch.cat(chunks), None


def data(n: int, seed: int, sushi: Path | None) -> tuple[Tensor, Tensor]:
    """Return all reference labels and a mask of observations used for training."""
    rng = torch.Generator().manual_seed(1000 + seed)
    if sushi:
        scores = -torch.tensor(
            [[order.index(str(item)) for item in range(10)] for order in orders(sushi)]
        )
        n = 10
        fraction = 0.8
    else:
        scores = torch.randn((n, 4), generator=rng) @ torch.randn((4, n), generator=rng)
        fraction = 0.5
    left, right = torch.triu_indices(n, n, 1)
    labels = scores[:, left] > scores[:, right]
    seen = torch.rand(labels.shape, generator=rng).argsort(1) < int(
        fraction * len(left)
    )
    return labels, seen


def train(labels: Tensor, seen: Tensor, n: int, seed: int, *, pairwise: bool) -> Ranker:
    """Fit both architectures with the same initialization and example indices."""
    torch.default_generator.manual_seed(seed)
    model = Ranker(len(labels), n, pairwise=pairwise)
    optimizer = torch.optim.Adam(model.parameters(), lr=0.01)
    loss = nn.BCEWithLogitsLoss()
    left, right = torch.triu_indices(n, n, 1)
    users, pairs = seen.nonzero(as_tuple=True)
    for _ in range(STEPS):
        idx = torch.randint(len(users), (BATCH,))
        u, p = users[idx], pairs[idx]
        logits = model.batch(u, left[p], right[p])
        optimizer.zero_grad()
        loss(logits, labels[(u, p)].float()).backward()
        optimizer.step()  # pyrefly: ignore[partially-unknown-type]
    return model.eval().requires_grad_(requires_grad=False)


def _seconds(run: Callable[[], object], trials: int) -> float:
    samples = []
    for _ in range(trials):
        start = perf_counter()
        run()
        samples.append(perf_counter() - start)
    return median(samples)


def _verify(size: int, logits: Tensor, table: Choices, scores: Scores | None) -> None:
    """Exhaustively compare decisions in both orders and every canonical logit."""
    for user, row in enumerate(logits):
        for (i, j), val in zip(combinations(range(size), 2), _values(row), strict=True):
            winner = i if val >= 0 else j
            if table.pick(user, i, j) != winner or table.pick(user, j, i) != winner:
                raise ValueError(f"Choice mismatch at {(user, i, j)}")
            if scores and _FLOAT.pack(scores.logit(user, i, j)) != _FLOAT.pack(val):
                raise ValueError(f"Logit mismatch at {(user, i, j)}")


def _values(row: Tensor) -> list[float]:
    return row.tolist()  # pyrefly: ignore[partially-unknown-type]


def _answers(row: Tensor) -> list[bool]:
    return (row >= 0).tolist()  # pyrefly: ignore[partially-unknown-type]


def compile_outputs(
    n: int, logits: Tensor, scores: Tensor | None = None
) -> tuple[Compiled, bytes | None, float]:
    """Return verified choices, optional score file and choice encoding time."""
    if logits.ndim != 2 or logits.dtype != torch.float32 or not logits.isfinite().all():
        raise ValueError("Expected a finite binary32 matrix of all canonical logits")
    if scores is not None and (
        scores.shape != (len(logits), n) or scores.dtype != torch.float32
    ):
        raise ValueError("Expected one binary32 score per user and item")
    start = perf_counter()
    result = compile_choices(n, (_answers(row) for row in logits))
    elapsed = perf_counter() - start
    table = Choices(result.blob)
    raw = (
        compile_scores(n, (_values(row) for row in scores))
        if scores is not None
        else None
    )
    exact = Scores(raw) if raw else None
    _verify(n, logits, table, exact)
    return result, raw, elapsed


@torch.inference_mode()
def measure(
    model: Ranker, labels: Tensor, seen: Tensor, prefix: Path | None = None
) -> dict[str, int | float | str]:
    """Compile from a frozen model alone. Only test accuracy needs reference labels."""
    logits, scores = model.forward()
    n = model.items.num_embeddings
    result, raw, elapsed = compile_outputs(n, logits, scores)
    if prefix is not None:
        for extension, blob in ((".choices", result.blob), (".scores", raw)):
            if blob:
                with prefix.with_suffix(extension).open("xb") as target:
                    target.write(blob)
    table = Choices(result.blob)
    exact = Scores(raw) if raw else None
    queries = [
        (u, i, j)
        for u in range(min(len(logits), 256))
        for i, j in combinations(range(min(n, 10)), 2)
    ]

    def latency(query: Callable[[int, int, int], object]) -> float:
        def run() -> None:
            for u, i, j in queries:
                query(u, i, j)

        return round(_seconds(run, 7) * 1e6 / len(queries), 3)

    correct = (logits >= 0) == labels
    return {
        "mode": "pair" if model.pairwise else "score",
        "users": len(labels),
        "items": n,
        "heldout_accuracy": round(float(correct[~seen].float().mean()), 5),
        "decisions": labels.numel(),
        "transitive": result.transitive,
        "exceptions": result.exceptions,
        "weights": sum(p.nbytes for p in model.parameters()),
        "packed": len(result.packed),
        "zlib_packed": len(compress(result.packed, 9)),
        "order": len(result.ordered),
        "choices": len(result.blob),
        "decoded": table.buffer_bytes(),
        "scores": len(raw) if raw else "",
        "forward_ms": round(_seconds(model.forward, 3) * 1e3, 3),
        "encode_ms": round(elapsed * 1e3, 3),
        "decode_ms": round(_seconds(lambda: Choices(result.blob), 5) * 1e3, 3),
        "pick_us": latency(table.pick),
        "packed_us": latency(Choices(result.packed).pick),
        "logit_us": latency(exact.logit) if exact else "",
    }


def main() -> None:
    """Run the scaling experiment, optionally including real human preferences."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sushi", type=Path, help="path to the original SUSHI archive")
    parser.add_argument(
        "--sizes", type=int, nargs="*", default=[8, 16, 32, 64, 128, 256]
    )
    parser.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2])
    parser.add_argument(
        "--export", type=Path, help="new directory for verified catalogs"
    )
    args = parser.parse_args()
    if not args.sizes and not args.sushi:
        parser.error("Specify --sushi or synthetic sizes")
    if any(n < 3 for n in args.sizes):
        parser.error("Need at least 3 items to withhold test pairs")
    if args.export is not None:
        args.export.mkdir(parents=True)
    torch.set_num_threads(1)
    writer = csv.writer(sys.stdout, lineterminator="\n")
    header = True
    for seed in args.seeds:
        tasks = [(size, None) for size in args.sizes]
        if args.sushi:
            tasks.append((10, args.sushi))
        for n, archive in tasks:
            labels, seen = data(n, seed, archive)
            for pairwise in (False, True):
                model = train(labels, seen, n, seed, pairwise=pairwise)
                dataset = "sushi" if archive else "synthetic"
                mode = "pair" if pairwise else "score"
                prefix = (
                    args.export / f"{dataset}-{n}-{seed}-{mode}"
                    if args.export
                    else None
                )
                row = measure(model, labels, seen, prefix)
                if header:
                    writer.writerow(("dataset", "seed", *row))
                    header = False
                writer.writerow((dataset, seed, *row.values()))
                sys.stdout.flush()


if __name__ == "__main__":
    main()
