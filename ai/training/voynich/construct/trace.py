"""Trace the held-out lines that satisfy every signed position."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import TYPE_CHECKING

from .data import PANELS, SOURCE, divide, lines, windows
from .matrix import Matrix
from .score import RESULTS, save

if TYPE_CHECKING:
    from collections.abc import Iterator

    from .data import Line
    from .score import Values


def trace(source: Path, panel: str) -> Iterator[Values]:
    """Recover one shortest route through the three recorded layers when possible."""
    train, held = divide(source, panel)
    origins = {r.line: r.name for r in train}
    m = Matrix(lines(train))
    wanted = {
        r.line: r.name for r in held if r.line not in origins and m.accepts(r.line)
    }
    if not wanted:
        return
    previous = [m.original]
    for depth, layer in enumerate(m.layers(3), 1):
        for item in sorted(wanted.keys() & layer.keys()):
            score = layer[item]
            value = (score, " ".join(item))
            rank = 1 + sum((n, " ".join(r)) > value for r, n in layer.items())
            ties = sum(n == score for n in layer.values())
            route: list[Line] = [item]
            for earlier in reversed(previous):
                route.append(min(r for r in m.changes(route[-1]) if r in earlier))
            if not all(m.accepts(r) for r in route):
                raise ValueError("An intermediate construction lost a position")
            internal = any(item in windows(r, len(item)) for r in origins)
            yield (
                panel,
                wanted.pop(item),
                origins[route[-1]],
                depth,
                rank,
                len(layer),
                score,
                ties,
                int(internal),
                " -> ".join(" ".join(r) for r in reversed(route)),
            )
        if not wanted:
            return
        previous.append(set(layer))
    if wanted:
        raise ValueError("Admitted line outside the recorded layers")


def main() -> None:
    """Audit the positions on all panels."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=SOURCE)
    parser.add_argument("--out", type=Path, default=RESULTS)
    args = parser.parse_args()
    save(
        args.out / "trace.tsv",
        "panel held train steps rank size parents ties internal route",
        (r for p in PANELS for r in trace(args.source, p)),
    )


if __name__ == "__main__":
    main()
