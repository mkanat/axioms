"""After scoring, retally paired gains and article changes on every saved tie."""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from struct import Struct
from typing import TYPE_CHECKING

from ai.training.prose.joint.shapes.check.cells import METHODS
from ai.training.prose.joint.shapes.check.origins import Positions
from ai.training.prose.joint.shapes.check.replay import (
    BASE,
    CHOICES,
    FRAME,
    OPTION,
    Comparison,
    check,
)

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.joint.shapes.check.openings import Words

PREFIX_AND_ANSWER = Struct("<6I")
type Results = dict[tuple[str, str], Comparison]


def decisions(work: Path) -> Iterator[tuple[int, Words, Words, Words]]:
    """Stream the final choices without consulting training evidence."""
    with (
        (work / "frames").open("rb") as frames,
        (work / "options").open("rb") as options,
        (work / "choices").open("rb") as choices,
    ):
        cursor = 0
        previous = -1
        while buf := frames.read(FRAME.size):
            request, start, n, *visible = FRAME.unpack(buf)
            if start != cursor or request <= previous or not 2 <= n <= 256:
                raise ValueError("Unexpected decision order")
            previous = request
            cursor += n
            masses = tuple(
                int(y) for y, _ in OPTION.iter_unpack(options.read(OPTION.size * n))
            )
            picks = CHOICES.unpack(choices.read(CHOICES.size))
            if picks[0] != 0 or len(set(masses)) != n:
                raise ValueError("Inconsistent choices")
            yield request, tuple(visible), masses, tuple(masses[int(i)] for i in picks)
        if options.read(1) or choices.read(1):
            raise ValueError("Unexpected decisions")


def tally(positions: Positions, work: Path, overlap: Path) -> Results:
    """Recover the next Mass and seven sets of paired outcomes for each method."""
    letters = positions.text.with_name("letters").read_bytes()
    flags = memoryview(overlap.read_bytes()).cast("I")
    if len(flags) != 2 * len(positions.pages):
        raise ValueError("Unexpected number of overlap flags")
    results: Results = defaultdict(Comparison)
    seen: set[int] = set()
    singles = METHODS.index("singles")
    with positions.text.open("rb") as f:
        for request, visible, masses, answers in decisions(work):
            row = positions.row(request)
            article = positions.pages[row]
            start = request + row + 3 - 5
            if not positions.includes(article) or start < positions.starts[row]:
                raise ValueError("Invalid opening")
            f.seek(start * 4)
            *prefix, truth = PREFIX_AND_ANSWER.unpack(f.read(PREFIX_AND_ANSWER.size))
            check(tuple(prefix), visible, "reported opening", request)
            available = truth in masses
            groups = ["ties", "ties_vs_singles"]
            if article not in seen:
                seen.add(article)
                groups.append("first_on_page")
            if not flags[2 * row] and not flags[2 * row + 1]:
                groups.append("clear")
            if all(letters[i] for i in visible + masses):
                groups.append("lexical")
            if len(masses) == 2:
                groups.append("two")
            if available:
                groups.append("answer_among_ties")
            for group in groups:
                base = answers[singles if group == "ties_vs_singles" else 0]
                for method, y in zip(METHODS, answers, strict=True):
                    results[(group, method)].add(
                        article, truth, base, y, available=available
                    )
    return results


def totals(positions: Positions) -> tuple[int, int]:
    """Recompute denominators regardless of which openings produced ties."""
    pages: set[int] = set()
    n = 0
    for i, article in enumerate(positions.pages):
        if positions.includes(article):
            n += positions.starts[i + 1] - positions.starts[i] - 1
            pages.add(article)
    return len(pages), n


def verify(path: Path, results: Results, size: tuple[int, int]) -> None:
    """Check tie scores and every all-opening change relative to its saved base."""
    report: dict[tuple[str, str], Words] = {}
    with path.open(encoding="utf-8") as f:
        rows = csv.reader(f, delimiter="\t")
        next(rows)
        for group, method, *values in rows:
            if (group, method) in report:
                raise ValueError("Duplicate score")
            report[(group, method)] = tuple(map(int, values))
    for key, pair in results.items():
        check(pair.row(), report[key], "/".join(key), -1)
    fallback = report[("all", "first")][3] - results[("ties", "first")].before
    for method in METHODS:
        t = results[("ties", method)].row()
        expected = (*size, t[2] + fallback, t[3] + fallback, t[4] + fallback, *t[5:])
        check(expected, report[("all", method)], f"all/{method}", -1)
    print(*size, "pages and openings", results[("ties", "first")].n, "ties")
    print(len(results), "paired rows", len(METHODS), "all-opening changes verified")


def main() -> None:
    """Run only after the production report is complete."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", choices=("pilot", "dev", "test"))
    args = parser.parse_args()
    pilot = args.data == "pilot"
    split = "dev" if pilot else args.data
    work = BASE / "joint" / "shapes" / args.data
    base = BASE / "pilot" / "prose" if pilot else BASE
    positions = Positions(base / split, pilot=pilot)
    results = tally(positions, work, base / "overlap" / f"{split}.rows")
    verify(work / "report", results, totals(positions))


if __name__ == "__main__":
    main()
