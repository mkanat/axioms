"""Attribute paired differences to the published writer and the confirmation decision."""

from __future__ import annotations

import argparse
import mmap
from collections import defaultdict
from dataclasses import dataclass, field
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.joint.check.confirm_report import Pair
from ai.training.prose.joint.check.replay import BASE, HERE, SCRATCH
from ai.training.prose.joint.check.secondary import GROUP, read

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path

    from ai.training.prose.joint.check.secondary import Results

FIRST = Struct("<2I20x")
METHODS = {"cells": 32, "nearest": 64}
SCOPES = {
    "changes": 0,
    "clear_changes": 1,
    "clear_absent": 3,
    "outside_clear_absent": 7,
}


def selected(path: Path, wanted: set[int]) -> dict[int, int]:
    """Keep just the requested first words while checking strict request order."""
    kept = {}
    if path.stat().st_size:
        with (
            path.open("rb") as stream,
            mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ) as data,
        ):
            previous = -1
            for n, y in FIRST.iter_unpack(data):
                if n <= previous:
                    raise ValueError("Unordered or repeated request")
                if n in wanted:
                    kept[n] = y
                previous = n
    return kept


class Replies(NamedTuple):
    """Retain availability separately even for two identical replies."""

    literal: dict[int, int]
    earlier: dict[int, int]
    gap: dict[int, int]
    combined: dict[int, int]

    def outcome(self, n: int, old: int) -> tuple[int, int, tuple[str, ...]]:
        """Check that the selected combination respects the recorded precedence."""
        literal = self.literal.get(n, old)
        if n in self.gap:
            source = ("gap",)
            choice = self.gap[n]
        elif n in self.earlier:
            source = ("silent", "earlier")
            choice = self.earlier[n]
        else:
            source = ("silent", "neither")
            choice = literal
        if (n in self.combined) != (n in self.gap or n in self.earlier):
            raise ValueError("Incorrect presence in the combined file")
        if self.combined.get(n, literal) != choice:
            raise ValueError("Different combined word")
        return literal, choice, source


@dataclass
class Totals:
    """Keep article direction separately inside each subset."""

    n: int = 0
    pages: int = 0
    previous: int = -1
    different: int = 0
    left: int = 0
    right: int = 0
    paired: Pair = field(default_factory=Pair)

    def add(self, page: int, author: int, answer: int, merged: int) -> None:
        """Measure the confirmation and combination at one opening."""
        if page < self.previous:
            raise ValueError("Unordered articles")
        first = page != self.previous
        self.n += 1
        self.pages += first
        self.previous = page
        self.different += answer != merged
        self.left += answer == author
        self.right += merged == author
        self.paired.add(answer == author, merged == author, first=first)

    def values(self) -> tuple[int, ...]:
        """Match the fields supplied by the earlier paired scorer."""
        return (
            self.n,
            self.pages,
            self.different,
            self.left,
            self.right,
            *self.paired.values(),
        )


type Panel = dict[tuple[str, str, str, str], Totals]


def openings(mask: int, page: int, previous: dict[str, int]) -> list[str]:
    """Identify the first primary change per article before classifying the reply."""
    result = []
    for name, flags in SCOPES.items():
        if mask & flags == flags:
            result.append(name)
            if previous.get(name) != page:
                result.append("first_" + name)
                previous[name] = page
    return result


def measure(prose: Path, work: Path, name: str) -> Panel:
    """Recount the branches from the already issued ledgers and scoring labels."""
    data = (work / "strong_groups").read_bytes()
    wanted = {n for n, *_ in GROUP.iter_unpack(data)}
    if len(wanted) * GROUP.size != len(data):
        raise ValueError("Repeated original change")
    replies = Replies(
        selected(prose / "literal" / f"{name}.strong_next", wanted),
        *(
            selected(prose / "joint" / f"{name}.{key}", wanted)
            for key in ("rare_next", "gap_next", "next")
        ),
    )
    previous = {}
    totals: Panel = defaultdict(Totals)
    for n, page, author, one, primary, mask in GROUP.iter_unpack(data):
        scopes = openings(mask, page, previous)
        literal, combined, parts = replies.outcome(n, one)
        for method, bit in METHODS.items():
            answer = primary if mask & bit else literal
            status = "kept" if mask & bit else "withheld"
            for group in scopes:
                for source in ("all", *parts):
                    for kind in ("all", status):
                        totals[(group, method, source, kind)].add(
                            page, author, answer, combined
                        )
    return totals


def partition(full: Totals, pieces: Iterable[Totals]) -> None:
    """Article signs can overlap between groups, but individual word counts must add."""
    parts = [p.values() for p in pieces]
    for i in (0, 2, 3, 4, 5, 6):
        if full.values()[i] != sum(row[i] for row in parts):
            raise ValueError("Missing part of a comparison")


def verify(groups: Panel, earlier: Results) -> None:
    """Check every total against the earlier independently scored groups."""
    for scope in SCOPES:
        for prefix in ("", "first_"):
            for method in METHODS:
                if (prefix + scope, method, "all", "all") not in groups:
                    raise ValueError(f"Missing decisions at {prefix}{scope}")
    for (group, method, source, kind), total in groups.items():
        if kind == "all":
            partition(
                total,
                (
                    groups.get((group, method, source, k), Totals())
                    for k in ("kept", "withheld")
                ),
            )
        if source in {"all", "silent"}:
            parts = ("gap", "silent") if source == "all" else ("earlier", "neither")
            partition(
                total, (groups.get((group, method, k, kind), Totals()) for k in parts)
            )
        if source == "neither" and kind == "withheld" and total.different:
            raise ValueError("Different literal fallbacks")
        if source == "all" and kind == "all":
            row = earlier[(group, method, "next")]
            columns = (
                "n",
                "pages",
                "different",
                "confirmed",
                "rival",
                "gain",
                "loss",
                "up",
                "down",
            )
            if total.values() != tuple(row[k] for k in columns):
                raise ValueError(f"Different paired comparison at {group} {method}")


def report(name: str) -> None:
    """Start from the existing records and require the same combined totals."""
    groups = measure(BASE, SCRATCH / name, name)
    path = HERE / "results" / f"{name}_secondary.txt"
    verify(groups, read(path.read_text(encoding="utf-8")))
    print(
        "scope method source decision n pages different confirmed combined gain loss up down"
    )
    for key, total in sorted(groups.items()):
        print(*key, *total.values())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", choices=("dev", "test"))
    report(parser.parse_args().dataset)
