"""Check structural rewrites on the trained sign scorer and Transformer."""

from __future__ import annotations

import csv
import sys
from copy import deepcopy
from statistics import median
from time import perf_counter
from typing import TYPE_CHECKING

import torch
from ai.inference.compression.finite.examples import trained_scorer
from ai.inference.compression.structural import binary32
from ai.inference.compression.structural.attention import omit_key_bias
from ai.inference.compression.structural.core import LayerNorm, MatrixBlock, simplify
from ai.inference.compression.structural.square import (
    pad_square,
    replay_square,
    simplify_square,
)
from ai.inference.neural.experiment import counts
from ai.inference.transformer import comparisons
from torch import nn

if TYPE_CHECKING:
    from torch import Tensor


def _size(model: nn.Module) -> int:
    return sum(p.numel() for p in model.parameters())


def _timing(model: nn.Module, inputs: Tensor) -> float:
    sample = inputs[:128]
    model(sample)
    times = []
    for _ in range(5):
        start = perf_counter()
        for _ in range(25):
            model(sample)
        times.append((perf_counter() - start) * 1e6 / 25)
    return round(median(times), 1)


def _measure(
    name: str, seed: int, baseline: nn.Module, reduced: nn.Module, inputs: Tensor
) -> None:
    expected: Tensor = baseline(inputs)
    actual: Tensor = reduced(inputs)
    if not expected.isfinite().all() or not actual.isfinite().all():
        raise ValueError("Non-finite model output")
    distinct = int((expected.view(torch.int32) != actual.view(torch.int32)).sum())
    changes = int(((expected > 0) != (actual > 0)).sum())
    worst = float((expected - actual).abs().max())
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(
        (
            name,
            seed,
            _size(baseline),
            _size(reduced),
            len(inputs),
            distinct,
            worst,
            changes,
        )
    )
    if len(inputs) >= 128:
        print(
            name,
            seed,
            "microseconds per 128",
            _timing(baseline, inputs),
            _timing(reduced, inputs),
            file=sys.stderr,
        )


def _scorer(seed: int) -> None:
    model = trained_scorer(seed)
    compact, proof = simplify_square(model)
    verified = replay_square(model, proof)
    if any(
        not torch.equal(a, b)
        for a, b in zip(compact.parameters(), verified.parameters(), strict=True)
    ):
        raise ValueError("Certificate does not reconstruct compact parameters")
    if simplify_square(compact)[1]:
        raise ValueError("Reduction should have reached a fixed point")
    padded = pad_square(compact, proof)
    payload = binary32.pack(model)
    certified = binary32.restore(payload)
    print("Certified bytes", seed, len(payload), file=sys.stderr)
    if seed == 4:
        # A consistent answer set with a small margin found by searching for
        # cancellation among the nine histogram coefficients.
        rows = [[-1, -1]] * 7 + [[-1, 0]] * 2 + [[0, -1]] + [[0, 1]] * 6 + [[1, -1]]
        hist, _ = counts(torch.tensor([rows]))
        signs = torch.cartesian_prod(*[torch.linspace(-1, 1, 3)] * 2)
        print(
            "Aggregate probe, original / compact / padded",
            *(float(hist @ m(signs).flatten()) for m in (model, compact, padded)),
            file=sys.stderr,
        )
    for n in (3, 129):
        axis = torch.linspace(-1, 1, n)
        points = torch.cartesian_prod(axis, axis)
        _measure("square", seed, model, compact, points)
        _measure("padded", seed, model, padded, points)
        _measure("certified", seed, model, certified, points)
        if not torch.equal(
            binary32.reference(model, points).view(torch.int32),
            binary32.reference(certified, points).view(torch.int32),
        ):
            raise ValueError("Certified output mismatch")


def _layers(model: comparisons.Comparisons) -> list[nn.TransformerEncoderLayer]:
    return [
        layer for layer in model.blocks if isinstance(layer, nn.TransformerEncoderLayer)
    ]


def _sparse(seed: int) -> comparisons.Comparisons:
    # Same inputs as comparisons.train(mixed=False). Apply a group shrinkage
    # step to each outgoing FFN column after every AdamW update.
    torch.default_generator.manual_seed(seed)
    model = comparisons.Comparisons()
    optimizer = torch.optim.AdamW(model.parameters(), lr=0.002)
    loss = nn.BCEWithLogitsLoss()
    for _ in range(comparisons.STEPS):
        ids, wins, _, target = comparisons.sample(
            comparisons.BATCH, comparisons.TRAIN_K
        )
        logits = model(comparisons.encode(ids, wins))
        optimizer.zero_grad()
        loss(logits, target.float()).backward()
        optimizer.step()  # pyrefly: ignore[partially-unknown-type]
        with torch.no_grad():
            for layer in _layers(model):
                weights = layer.linear2.weight
                length: Tensor = weights.norm(dim=0, keepdim=True)  # pyrefly: ignore[partially-unknown-type]
                weights.mul_((1 - 0.00125 / length.clamp_min(0.00125)).clamp_min(0))
    return model.eval().requires_grad_(requires_grad=False)


def _narrow(model: comparisons.Comparisons) -> comparisons.Comparisons:
    compact = deepcopy(model)
    for layer in _layers(compact):
        w1, w2 = layer.linear1, layer.linear2
        if not layer.norm_first or layer.activation is not nn.functional.relu:
            raise ValueError("Expected pre-normalized ReLU blocks")
        bound = LayerNorm.from_tensors(layer.norm2.weight, layer.norm2.bias)
        block = MatrixBlock(w1.weight, w2.weight, "relu", w1.bias, w2.bias)
        reduced, proof = simplify(block, bound)
        if proof:
            if reduced.bias is None:
                raise ValueError("Expected a bias in this Transformer")
            w1.weight = nn.Parameter(reduced.input, requires_grad=False)
            w1.bias = nn.Parameter(reduced.bias, requires_grad=False)
            w2.weight = nn.Parameter(reduced.output, requires_grad=False)
            w1.out_features = w2.in_features = reduced.hidden
    return compact


def _transformer(name: str, model: comparisons.Comparisons, seed: int) -> None:
    torch.default_generator.manual_seed(8000 + seed)
    ids, wins, _, _ = comparisons.sample(2048, 8)
    positive, negative = comparisons.matched(1024, 8)
    inputs = torch.cat((comparisons.encode(ids, wins), positive, negative))
    _measure(name + "-ffn", seed, model, _narrow(model), inputs)
    compact = deepcopy(model)
    for layer in _layers(compact):
        omit_key_bias(layer.self_attn)
    _measure(name + "-attention", seed, model, compact, inputs)


def main() -> None:
    """Print raw counts on stdout and indicative CPU timings on stderr."""
    torch.set_num_threads(1)
    print(
        "model,seed,parameters_before,parameters_after,cases,bit_changes,max_abs,sign_changes"
    )
    for seed in range(5):
        _scorer(seed)
    for seed in (12, 13, 14):
        _transformer("ordinary", comparisons.train(seed, mixed=False), seed)
        _transformer("mixed", comparisons.train(seed, mixed=True), seed)
        _transformer("shrinkage", _sparse(seed), seed)


if __name__ == "__main__":
    main()
