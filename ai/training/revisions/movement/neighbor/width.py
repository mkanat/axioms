"""Check the boundary after moving Y by reusing neighboring positions."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from itertools import pairwise
from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.movement.data import SOURCE
from ai.training.revisions.movement.neighbor.attach import Return
from ai.training.revisions.movement.neighbor.moving import Changes
from ai.training.revisions.movement.neighbor.positions import Positions

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence
    from pathlib import Path

    from ai.training.revisions.movement.data import Words
    from ai.training.revisions.movement.run import Experiment

LIMIT = 5
WIDTHS = (
    "one",
    "learned",
    "capitals",
    "left",
    "right",
    "both",
    "either",
    "reversed",
    "relative",
    "other",
    "expanded",
    "other_expanded",
    "cap_relative",
    "cap_other",
    "opening",
    "framed",
    "related",
    "cap_framed",
    "cap_related",
    "next_pair",
    "next_one",
    "prior_pair",
    "loose_pair",
    "only_witness",
    "relative_pair",
)
DEMO = "Elisa is a former United States champion ."


class Site(NamedTuple):
    """Old location, X, the visible words after X and the chosen neighbor."""

    number: int
    at: int
    x: Words
    tail: Words
    w: int
    letter: int
    last: Words = ()

    @property
    def origin(self) -> int:
        """The first Y position in the supplied paragraph."""
        return self.at + 1 + len(self.x)


def locate(lines: Iterator[str], change: Changes, profile: Positions) -> Iterator[Site]:
    """See only the plain text, first ignoring whether there will be any label."""
    for n, line in enumerate(lines):
        row = tuple(line.split())
        for s in change.ask(row):
            start = s.at + 1 + len(s.x)
            if len(s.y) > LIMIT:
                continue
            yield Site(
                n,
                s.at,
                s.x,
                row[start : start + LIMIT],
                len(s.y),
                profile.ask(s.y[0]).combined,
                row[start + LIMIT : start + LIMIT + 2],
            )


@dataclass(slots=True)
class Cell:
    """Marginal and joint occurrences globally or at fixed distances from an origin."""

    left: Counter[str] = field(default_factory=Counter)
    right: Counter[str] = field(default_factory=Counter)
    pair: Counter[tuple[str, str]] = field(default_factory=Counter)

    def test(self, a: str, b: str) -> tuple[bool, bool]:
        """Require three joint occurrences and a majority on each reported side."""
        n = self.pair[(a, b)]
        return n >= 3 and 2 * n > self.left[a], n >= 3 and 2 * n > self.right[b]


def heads(change: Changes) -> set[str]:
    """Find recurring Masses immediately before the old moving interval."""
    pages: dict[str, set[int]] = {}
    for site_list in change.pattern.values():
        for s in site_list:
            pages.setdefault(s.left[-1], set()).add(s.page)
    return {w for w, ns in pages.items() if len(ns) >= 3}


class Openings:
    """Treat an earlier lead start, together with a repeated right anchor, as a second origin."""

    def __init__(self, sites: Sequence[Site]) -> None:
        """Keep only requested Collections of two or more Masses."""
        self.first = {s.tail[0] for s in sites}
        self.begins: set[Words] = set()
        self.framed: set[Words] = set()
        self.extended: set[Words] = set()
        self.required: dict[Words, set[str]] = {}
        for s in sites:
            for n in range(1, len(s.tail)):
                self.required.setdefault(s.tail[:n], set()).add(s.tail[n])

    def add(self, row: Sequence[str], following: set[str]) -> None:
        """Reuse the Masses observed one place before a movement as right anchors."""
        for at in (0, 1):
            if at >= len(row) or row[at] not in self.first:
                continue
            for stop in range(at + 2, min(len(row), at + LIMIT) + 1):
                prefix = tuple(row[at : stop - 1])
                options = self.required.get(prefix)
                if not options:
                    break
                last = row[stop - 1]
                if last in options:
                    self.begins.add((*prefix, last))
                if stop >= len(row) or row[stop] not in following:
                    continue
                if last in options:
                    self.framed.add((*prefix, last))
                for w in options:
                    grows = w.startswith(last) or last.startswith(w)
                    if w == last or (
                        w.isalpha()
                        and last.isalpha()
                        and min(len(w), len(last)) >= 4
                        and grows
                    ):
                        self.extended.add((*prefix, w))

    def widths(self, tail: Words) -> tuple[int, ...]:
        """Choose the longest suggested reach or the first Mass alone."""
        return tuple(
            next((i for i in range(len(tail), 1, -1) if tail[:i] in seen), 1)
            for seen in (self.begins, self.framed, self.extended)
        )


class Matrix:
    """Project the training counts onto the spelling pairs needed by the queries."""

    def __init__(self, sites: Sequence[Site]) -> None:
        """Every retained column is spelled out by an old query, without its answer."""
        self.meeting = Return(list(sites))
        self.opening = Openings(sites)
        self.wanted = {w for s in sites for w in s.tail + s.last}
        forward = {p for s in sites for p in pairwise(s.tail + s.last)}
        self.relevant = forward | {(b, a) for a, b in forward}
        self.global_ = Cell()
        self.near = [[Cell() for _ in range(LIMIT - 1)] for _ in range(2)]

    def add(self, row: Sequence[str], label: tuple[str, str]) -> None:
        """Include all occurrences. No pair can cross a paragraph boundary."""
        for i, w in enumerate(row):
            if w in self.wanted:
                self.global_.left[w] += 1
                self.global_.right[w] += 1
                if i + 1 < len(row) and (w, row[i + 1]) in self.relevant:
                    self.global_.pair[(w, row[i + 1])] += 1
            if w in label:
                for j, cell in enumerate(self.near[label.index(w)], start=1):
                    if i + j >= len(row):
                        break
                    a = row[i + j]
                    if a in self.wanted:
                        cell.left[a] += 1
                    if i + j + 1 < len(row):
                        b = row[i + j + 1]
                        if b in self.wanted:
                            cell.right[b] += 1
                        if (a, b) in self.relevant:
                            cell.pair[(a, b)] += 1

    def learn(self, file: Path, change: Changes) -> None:
        """Use the same independent older pages used for the nearest word."""
        n = 0
        following = heads(change)
        print("Learned left positions", sorted(following), flush=True)
        with file.open("rb") as f:
            for line in f:
                page, _, _, _, before, _ = line.split(b"\t")
                if int(page) in change.excluded:
                    continue
                row = before.decode().split()
                if not change.task.origins.intersection(row):
                    self.add(row, change.label)
                    self.opening.add(row, following)
                    n += 1
                else:
                    self.meeting.add(row)
        print(n, "independent training rows", len(self.wanted), "requested Masses")

    def lengths(self, site: Site) -> tuple[int, ...]:
        """Extend Y while each internal boundary has the required evidence."""
        result = [1, site.w, *([1] * (len(WIDTHS) - 2))]
        for i, (a, b) in enumerate(pairwise(site.tail)):
            left, right = self.global_.test(a, b)
            direct = any(self.near[site.letter][i].test(a, b))
            opposite = any(self.near[1 - site.letter][i].test(a, b))
            reverse = any(self.global_.test(b, a))
            more = (
                a[0].isupper() and b[0].isupper(),
                left,
                right,
                left and right,
                left or right,
                reverse,
                direct,
                opposite,
                direct or left or right,
                opposite or left or right,
            )
            for j, accept in enumerate(more, start=2):
                if accept and result[j] == i + 1:
                    result[j] += 1
        result[12] = max(result[2], result[8])
        result[13] = max(result[2], result[9])
        result[14:17] = self.opening.widths(site.tail)
        result[17] = max(result[2], result[15])
        result[18] = max(result[2], result[16])
        result[19:] = self.meeting.widths(site, result[18], self.global_)
        return tuple(result)


def forecast(trial: Experiment, *, linked: bool) -> None:
    """Read one corpus at a time. Publish widths before opening the answers."""
    shifts = Changes(trial.movements)
    profile = Positions(trial.directory / "neighbor.tsv")
    sources = (
        {"prose": SOURCE.parent / "links" / f"{trial.split}.txt"}
        if linked
        else {"old": trial.input}
    )
    groups = {"demo": list(locate(iter((DEMO,)), shifts, profile))}
    for name, path in sources.items():
        with path.open(encoding="utf-8") as f:
            groups[name] = list(locate(f, shifts, profile))
    matrix = Matrix([s for group in groups.values() for s in group])
    matrix.learn(trial.paired("train"), shifts)
    for name, group in groups.items():
        target = trial.directory / f"{trial.split}.{name}.widths"
        with target.open("w", encoding="utf-8") as out:
            for s in group:
                print(s.number, s.at, len(s.x), s.letter, *matrix.lengths(s), file=out)
        print(name, len(group), "offers")
    for s in groups["demo"]:
        print("Example", s)
        for i, (a, b) in enumerate(pairwise(s.tail)):
            for label, cell in (
                ("all", matrix.global_),
                ("relative", matrix.near[s.letter][i]),
            ):
                print(label, a, b, cell.pair[(a, b)], cell.left[a], cell.right[b])
