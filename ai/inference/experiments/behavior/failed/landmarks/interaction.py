"""Test whether a contextual word behaves like a Collection of two fixed parts."""

from __future__ import annotations

import argparse
from importlib import import_module
from itertools import combinations
from operator import itemgetter
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

import torch
from ai.inference.experiments.behavior.failed.senses.context import cases
from ai.inference.experiments.behavior.failed.witness.verify import verify_files
from ai.inference.experiments.compression.tokens.learn import rows
from ai.inference.experiments.compression.tokens.reduce import integer_rows

if TYPE_CHECKING:
    from collections.abc import Callable

    from torch import Tensor, nn

type Vector = list[int]


def compare(x: Vector, y: Vector, left: Vector, right: Vector) -> int:
    """Ask (X,(L,R)) to choose between (Y,L) and (Y,R), in exact units."""
    a = b = 0
    for u, v, p, q in zip(x, y, left, right, strict=True):
        anchor = 2 * u + p + q
        a += (anchor - 2 * (v + p)) ** 2
        b += (anchor - 2 * (v + q)) ** 2
    return a - b


class Effects(NamedTuple):
    """Measure shift direction and changes in how prefixes rank."""

    increases: int
    decreases: int
    reversals: int
    least: tuple[int, float]
    greatest: tuple[int, float]


def evaluate(data: list[Vector], labels: list[str]) -> Effects:
    """Fix both references before considering either endpoint on the test set."""

    def reference(sense: str) -> Vector:
        group = [r for r, s in zip(data[:8], labels, strict=True) if s == sense]
        if len(group) != 4:
            raise ValueError("Each reference must have four occurrences")
        return [sum(v) for v in zip(*group, strict=True)]

    right, left = (reference(s) for s in dict.fromkeys(labels))
    d = sum((a - b) ** 2 for a, b in zip(left, right, strict=True))
    if not d or len(data) != 40:
        raise ValueError("Expected 8 reference cases and 16 matched pairs")
    x = [[4 * k for k in v] for v in data[8:24]]
    y = [[4 * k for k in v] for v in data[24:]]
    effects = [compare(u, v, left, right) for u, v in zip(x, y, strict=True)]
    reversals = sum(
        compare(x[i], x[j], left, right) * compare(y[i], y[j], left, right) < 0
        for i, j in combinations(range(len(x)), 2)
    )
    changes = [(i + 1, g / (4 * d)) for i, g in enumerate(effects)]
    return Effects(
        sum(g > 0 for g in effects),
        sum(g < 0 for g in effects),
        reversals,
        min(changes, key=itemgetter(1)),
        max(changes, key=itemgetter(1)),
    )


def _represent(
    body: nn.Module,
    encode: Callable[[str], list[int]],
    token: str,
    prefixes: list[str],
) -> dict[str, list[Vector]]:
    """Use identical prefixes, changing only the token in the last input position."""
    raw: list[Tensor] = []
    final: list[Tensor] = []
    means: list[Tensor] = []
    endpoints: list[Tensor] = []

    def capture(_layer: nn.Module, inputs: tuple[Tensor, ...]) -> None:
        raw.append(inputs[0][(0, -1)].clone())

    embeddings = body.get_submodule("embed_in")
    norm = body.get_submodule("final_layer_norm")
    hook = norm.register_forward_pre_hook(capture)
    try:
        for word, texts in ((token, prefixes), ("word", prefixes[8:])):
            (last,) = encode(" " + word)
            for prefix in texts:
                ids = encode(prefix + " " + word)
                if ids != [*encode(prefix), last] or not ids[:-1]:
                    raise ValueError(
                        "Expected a fixed prefix followed by a single token"
                    )
                inputs = torch.tensor([ids])
                embedded: Tensor = embeddings(inputs)[0].double()
                means.append(embedded[:-1].mean(dim=0))
                endpoints.append(embedded[-1])
                state: Tensor = body(inputs, use_cache=False).last_hidden_state
                final.append(state[(0, -1)].clone())
    finally:
        hook.remove()
    if len(raw) != 40 or not torch.equal(
        torch.stack(means[8:24]), torch.stack(means[24:])
    ):
        raise AssertionError("Matched prefixes changed")

    # Keep the sum exact, with a common implicit factor of 1/2.
    units = integer_rows(rows(torch.stack(means + endpoints)))
    linear = [
        [p + q for p, q in zip(u, v, strict=True)]
        for u, v in zip(units[:40], units[40:], strict=True)
    ]
    pooled = ((torch.stack(means) + torch.stack(endpoints)) / 2).to(
        norm.get_parameter("weight").dtype
    )
    return {
        "midpoint": linear,
        "midpoint_norm": integer_rows(rows(norm(pooled))),
        "residual": integer_rows(rows(torch.stack(raw))),
        "final": integer_rows(rows(torch.stack(final))),
    }


@torch.inference_mode()
def experiment(path: Path, dtype: torch.dtype) -> None:
    """Evaluate both the constructed controls and the actual model states."""
    verify_files(path)
    tok = import_module("tokenizers").Tokenizer.from_file(str(path / "tokenizer.json"))
    model = (
        import_module("transformers")
        .AutoModelForCausalLM.from_pretrained(
            path, local_files_only=True, dtype=dtype, attn_implementation="sdpa"
        )
        .eval()
    )
    old, new = cases(), cases("held_out.csv")
    print("word mode", *Effects._fields)
    for word, group in old.items():
        labels = [s for s, _ in group]
        texts = [t for _, t in group + new[word]]
        tables = _represent(model.gpt_neox, lambda s: tok.encode(s).ids, word, texts)
        for mode, data in tables.items():
            result = evaluate(data, labels)
            print(word, mode, *result, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pythia", type=Path)
    parser.add_argument("--float64", action="store_true")
    args = parser.parse_args()
    torch.set_num_threads(4)
    experiment(args.pythia, torch.float64 if args.float64 else torch.float32)
