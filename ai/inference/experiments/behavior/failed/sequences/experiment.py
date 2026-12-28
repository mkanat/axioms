"""Check sequence judgments against four actual causal language models."""

from __future__ import annotations

import argparse
import json
from itertools import combinations
from pathlib import Path
from typing import TYPE_CHECKING

import torch
from ai.inference.experiments.behavior.failed.sequences.gain import Question
from ai.inference.experiments.behavior.failed.sequences.model import Reader
from ai.inference.experiments.behavior.failed.sequences.order import Span

if TYPE_CHECKING:
    from ai.inference.experiments.behavior.failed.sequences.order import Order

from ai.inference.experiments.behavior.failed.sequences.texts import EXAMPLES


def test_case(reader: Reader, text: str, left: int, right: int) -> Order:
    """Start with the direct likelihood definition and check all inferred answers."""
    table = reader.measure(text)
    n = len(table.rows)
    q = Question(table, Span(0, left), Span(n - right, n))
    result = q.verify()
    print(
        "words, asked, retained, checked",
        n,
        result.asked,
        q.middle.size(),
        result.checked,
    )
    if q.middle.size() <= 2:
        for a, b in combinations(range(q.middle.start, q.middle.stop + 1), 2):
            x = Span(a, b)
            lval = table.gain(q.left, x) / table.scale
            rval = table.gain(x, q.right) / table.scale
            print(
                x.text(text.split()),
                "gain",
                round(lval, 6),
                round(rval, 6),
                "winner",
                q.ask(x),
            )
    return result.order


def run(
    directory: Path, dtype: torch.dtype, examples: dict[str, tuple[str, int, int]]
) -> dict[str, tuple[tuple[int, ...], ...]]:
    """Keep only ordinal information for replay."""
    reader = Reader.load(directory, dtype)
    recorded = {}
    for name, (text, left, right) in examples.items():
        print(directory.name, name, flush=True)
        order = test_case(reader, text, left, right)
        recorded[name] = order.groups
    return recorded


def main() -> None:
    """Measure the examples or create a new index for one sentence."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directories", nargs="+", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--text")
    parser.add_argument("--left", type=int, default=1)
    parser.add_argument("--right", type=int, default=1)
    parser.add_argument("--float64", action="store_true")
    args = parser.parse_args()
    torch.set_num_threads(4)
    dtype = torch.float64 if args.float64 else torch.float32
    examples = EXAMPLES
    if args.text is not None:
        if min(args.left, args.right) < 1 or args.left + args.right >= len(
            args.text.split()
        ):
            parser.error(
                "Leave at least one word between the two nonempty alternatives"
            )
        examples = {"custom": (args.text, args.left, args.right)}
    outputs = {d.name: run(d, dtype, examples) for d in args.directories}
    if args.output:
        data = {"texts": {k: v[0] for k, v in examples.items()}, "models": outputs}
        args.output.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
