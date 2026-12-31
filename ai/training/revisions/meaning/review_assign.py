"""Score fixed pairings and check eligibility, spacing and lack of reused articles."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.meaning.positions import DISTINCT, spelling, windows
from ai.training.revisions.meaning.quartets import shape
from ai.training.revisions.meaning.requests import paths
from ai.training.revisions.meaning.review import Context

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.revisions.meaning.positions import Window


class Audit:
    """Make ineligible or repeated data fatal."""

    def __init__(self, folder: Path) -> None:
        """Reopen ground truth only after prediction."""
        self.rows = [r for r in windows(folder) if r.flags]
        self.pages: dict[str, set[int]] = defaultdict(set)
        self.used: dict[str, set[str]] = defaultdict(set)

    def check(self, key: Solution, query: str) -> None:
        """Validate every quartet, including the unchosen alternative."""
        group, i, j, flip = key
        a, b = self.rows[i], self.rows[j]
        pages = {a.page, b.page}
        if len(pages) != 2 or not self.pages[group].isdisjoint(pages):
            raise ValueError("Repeated article")
        self.pages[group].update(pages)
        _eligible(group, a, b)
        x, y, u, v = query.rstrip("\n").split("\t")
        if flip:
            u, v = v, u
        expected = tuple(t.casefold() for t in (a.x, b.x, a.y, b.y))
        if (x, y, u, v) != expected or len(set(expected)) != 4:
            raise ValueError("Invalid assigned terms")
        if group.endswith("_unique"):
            if not self.used[group].isdisjoint(expected):
                raise ValueError("Spelling already used")
            self.used[group].update(expected)


def _eligible(group: str, a: Window, b: Window) -> None:
    if (a.l1, a.r1) != (b.l1, b.r1) or ("_four" in group and a.frames != b.frames):
        raise ValueError("Origins differ")
    if (shape(a.x), shape(a.y)) != (shape(b.x), shape(b.y)):
        raise ValueError("Changed case or length")
    flag = DISTINCT if group.startswith("strict") else 1
    for x in (a.x, b.x):
        for y in (a.y, b.y):
            if not spelling(x, y) & flag:
                raise ValueError("Ineligible change")


class Solution(NamedTuple):
    """A pair of independent article changes and the observed arrangement."""

    group: str
    old: int
    other: int
    flip: int

    @classmethod
    def parse(cls, line: str) -> Solution:
        """Require a binary truth key."""
        group, i, j, flip = line.split()
        if flip not in {"0", "1"}:
            raise ValueError("Missing solution")
        return cls(group, int(i), int(j), int(flip))


def report(folder: Path, context: Context | None = None) -> str:
    """Use half credit on ties, preserving a disjoint matched comparison."""
    verdicts: dict[tuple[str, str, str], Counter[int]] = defaultdict(Counter)
    audit = Audit(folder)
    with (
        (folder / "assignments").open(encoding="utf-8") as requests,
        (folder / "predictions").open(encoding="ascii") as predictions,
        (folder / "solutions").open(encoding="ascii") as solutions,
    ):
        labels = next(predictions).split()[1:]
        for query, answer, key in zip(requests, predictions, solutions, strict=True):
            solution = Solution.parse(key)
            audit.check(solution, query)
            tag, *votes = answer.split()
            signed = {
                k: (int(v) > 0) - (int(v) < 0)
                for k, v in zip(labels, votes, strict=True)
            }
            if "balanced" in solution.group and (signed["letters"] or signed["length"]):
                raise ValueError("Spelling balance failed")
            direction = 1 - 2 * solution.flip
            categories = ["all", tag]
            if context is not None and all(
                context.clear(audit.rows[i]) for i in (solution.old, solution.other)
            ):
                categories.append("later_clear")
            for k, raw in signed.items():
                for category in categories:
                    c = verdicts[(solution.group, category, k)]
                    c[direction * raw] += 1
                    diff = direction * (raw - signed["signed"])
                    c[2] += diff > 0
                    c[3] += diff < 0
    lines = [
        "panel category method n wins ties losses pct better_than_signed worse_than_signed"
    ]
    for (panel, tag, method), v in sorted(verdicts.items()):
        n = v[1] + v[0] + v[-1]
        pct = 100 * (v[1] + v[0] / 2) / n
        lines.append(
            f"{panel} {tag} {method} {n} {v[1]} {v[0]} {v[-1]} {pct:.4f} {v[2]} {v[3]}"
        )
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("pilot", "dev", "test"))
    split = parser.parse_args().split
    folder, _ = paths(split)
    (folder / "assignment.txt").write_text(
        report(folder, Context(split)), encoding="ascii"
    )
