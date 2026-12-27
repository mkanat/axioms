"""Reproduce the finite-domain measurements. Optionally retain the reduced artifacts."""

from __future__ import annotations

import argparse
from itertools import product
from pathlib import Path
from statistics import median
from time import perf_counter
from timeit import repeat
from typing import TYPE_CHECKING

import torch
from ai.inference.compression.finite.compiler import (
    Domain,
    FactTable,
    Projected,
    compile_model,
    load,
    save,
    state_bytes,
)
from ai.inference.compression.finite.examples import trained_scorer, trained_small
from ai.inference.neural import experiment
from ai.inference.transformer.comparisons import train

if TYPE_CHECKING:
    from collections.abc import Callable

    from torch import Tensor, nn


def _latency(run: Callable[[], Tensor]) -> float:
    for _ in range(10):
        run()
    return median(repeat(run, number=100, repeat=9)) * 10_000


def _compare(note: str, reference: Tensor, other: Tensor) -> None:
    bits = (reference.view(torch.int32) != other.view(torch.int32)).sum()
    error = (reference - other).abs().max()
    labels = ((reference > 0) != (other > 0)).sum()
    print(
        f"{note}: {bits}/{len(reference)} logits differ, max abs {error:.3g}, {labels} different decisions"
    )


@torch.inference_mode()
def evaluate(
    source: nn.Module,
    domain: Domain | None,
    directory: Path | None,
    *,
    project: bool = False,
) -> None:
    """Compare one fully verified, serialized, reloaded replacement to its source."""
    start = perf_counter()
    blob = compile_model(source, domain, project=project)
    elapsed = perf_counter() - start
    model = load(blob)
    print(f"{domain} {type(model).__name__} compiled and verified in {elapsed:.2f}s")
    if directory:
        path = (
            directory / f"{type(model).__name__}-{domain.opponents if domain else 0}.pt"
        )
        with path.open("xb") as f:
            f.write(blob)
    print(
        f"state bytes {state_bytes(source)} -> {state_bytes(model)}, file {len(save(source))} -> {len(blob)}"
    )
    if domain is None:
        rows = torch.tensor(list(product((-1.0, 0.0, 1.0), repeat=2)))
        scores = source(rows).flatten()
        _compare(
            "Separate calls instead of nine rows",
            scores,
            torch.cat([source(r[None]) for r in rows]).flatten(),
        )
        examples, _ = experiment.sample(
            torch.Generator().manual_seed(2026), 32, 0.5, 10_000
        )
        _compare("Pooled", experiment.counts(examples)[0] @ scores, model(examples))
        item = examples[:1]
        latency = _latency(lambda: experiment.counts(item)[0] @ scores)
    else:
        cases = domain.cases()
        item = cases[:1]
        if isinstance(model, FactTable):
            print(
                f"Stored {model.scores.numel()} entries, folded pairs at {model.pairs}"
            )
            singles = torch.cat([model(case[None]) for case in cases])
            _compare(
                "One large batch instead of singleton calls", singles, source(cases)
            )
        latency = _latency(lambda: source(item))
    reduced = _latency(lambda: model(item))
    print(f"median microseconds per request {latency:.1f} -> {reduced:.1f}")


def main() -> None:
    """Fit original and small-vocabulary networks using the repository recipe."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out", type=Path, help="new directory to hold verified models"
    )
    parser.add_argument(
        "--replicate",
        action="store_true",
        help="also verify the small Transformer on seeds 12 through 15",
    )
    args = parser.parse_args()
    if args.out:
        args.out.mkdir(parents=True)
    torch.set_num_threads(1)
    print("PyTorch", torch.__version__)
    evaluate(trained_scorer(0), None, args.out)
    original = train(11, mixed=True)
    evaluate(original, Domain(64, 1), args.out)
    for seed in range(11, 16 if args.replicate else 12):
        print(f"Small Transformer, seed {seed}")
        directory = args.out if seed == 11 else None
        small = trained_small(seed)
        evaluate(small, Domain(4, 2), directory)
        evaluate(small, Domain(4, 2), directory, project=True)
        with torch.inference_mode():
            short = Domain(4, 1)
            probe = Projected(small, short).eval()
            cases = short.cases()
            _compare(
                "Unchecked projections on shorter inputs",
                torch.cat([small(case[None]) for case in cases]),
                torch.cat([probe(case[None]) for case in cases]),
            )


if __name__ == "__main__":
    main()
