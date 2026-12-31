"""Compare signed correspondences without replacing any of the original spellings."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.simple.align import compare, exchange
from ai.training.simple.align.prepare import PARTS, WORK, compile_program

if TYPE_CHECKING:
    from pathlib import Path

RULES = {
    "original": "original",
    "local": "direct",
    "extended": "twice",
    "paired": "supplied",
    "rotation": "rotate",
    "opposite_side": "direct",
    "any": "direct",
    "attested": "direct",
    "expands": "direct",
    "permuted": "rotate",
}


def translate(folder: Path, training: Path, source: Path) -> None:
    """Represent witnesses by spelling and signed displacement only."""
    original = exchange.words(training)
    words = {w: i for i, w in enumerate(exchange.words(folder))}
    support: set[tuple[int, int, int]] = set()
    with source.open(encoding="ascii") as stream:
        for line in stream:
            x, _, _, a, b, d = map(int, line.split())
            if a != b or not 1 <= abs(d) <= 3:
                raise ValueError("Expected literal training origin")
            i = words[original[x]]
            j = words[original[a]]
            support.add((i, j, d))
    path = folder / "maps"
    (path / "vocabulary").write_text(f"{len(words)}\n", encoding="ascii")
    with (path / "support").open("w", encoding="ascii") as f:
        for item in sorted(support):
            print(*item, file=f)


def run(part: str, work: Path = WORK) -> None:
    """Use the same exchanges and the same unpaired inputs as the replacement study."""
    folder = work / part
    translate(folder, work / "train", work / "lexicon" / "direct.support")
    program = compile_program("addition", work)
    exchange.issue(folder, [folder / "maps"], program, "addition")
    compare.run(part, work, "addition", RULES)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=PARTS[1:])
    run(parser.parse_args().part)
