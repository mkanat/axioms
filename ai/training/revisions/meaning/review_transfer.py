"""Verify and score crossed position assignments after all placements are saved."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from itertools import product
from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.meaning.contexts import Panel, Site, Task, ordinary
from ai.training.revisions.meaning.quartets import Assignment, Change, balanced
from ai.training.revisions.meaning.requests import numbers, paths
from ai.training.revisions.meaning.transfer import History

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.revisions.meaning.transfer import Partner


class Key(NamedTuple):
    """The two source page addresses and a single choice of order."""

    label: str
    page: int
    row: int
    at: int
    other: int
    second: int
    there: int
    flip: int


def keys(held: Path) -> Iterator[Key]:
    """Keep all pairing information out of prediction."""
    with (held / "contexts.key").open(encoding="ascii") as f:
        for line in f:
            label, *fields = line.split()
            yield Key._make((label, *map(int, fields)))


def letters(x: str, y: str) -> int:
    """Count equal positions relative to each end, ignoring spaces."""
    a, b = x.replace(" ", ""), y.replace(" ", "")
    size = min(len(a), len(b))
    return sum((a[i] == b[i]) + (a[-i - 1] == b[-i - 1]) for i in range(size))


def spelling_checks(task: Task, names: list[str]) -> Iterator[str]:
    """Disallow relative Mass advantages between donors or the visible words."""
    x, y, u, v = (names[t] for t in task.terms())
    if balanced(Assignment(Change(0, 0, x, u), Change(1, 1, y, v))):
        yield "balanced_donors"
    a, b = task.a, task.b
    outside = a.l2, a.r2, b.l2, b.r2
    runs = {t[i : i + 3] for t in outside for i in range(len(t) - 2)}
    if any(piece in t.replace(" ", "") for t, piece in product((x, y, u, v), runs)):
        return
    yield "separate"

    def fit(s: str, site: Site) -> int:
        return letters(s, site.l2) + letters(s, site.r2)

    if fit(x, a) + fit(y, b) == fit(x, b) + fit(y, a):
        yield "balanced_exteriors"


def scopes(
    task: Task, names: list[str], first: Partner, second: Partner
) -> Iterator[str]:
    """Distinguish a choice among rival donors from a single observed possibility."""
    yield "all"
    if any(" " in names[i] for i in task.terms()):
        yield "collection"
    if first.mutual and second.mutual:
        yield "both_mutual"
    if min(first.options, second.options) > 1:
        yield "both_competing"
    changed = sum(int(p.ordinary != p.y) for p in (first, second))
    if changed:
        yield "other_preferred"
        if Task(task.a, task.b, first.ordinary, second.ordinary).valid(names):
            yield "other_separate"
    if changed == 2:
        yield "both_other"
    if (first.frequent, second.frequent) != (first.y, second.y) and Task(
        task.a, task.b, first.frequent, second.frequent
    ).valid(names):
        yield "prevalent_separate"
    yield from spelling_checks(task, names)


class Audit:
    """Read the original paragraphs again to verify every submitted request."""

    def __init__(self, split: str, held: Path, training: Path) -> None:
        """Limit ordinary text to the sites selected before prediction."""
        wanted = {row for k in keys(held) for row in (k.row, k.second)}
        self.rows = {
            row: (page, text) for page, row, text in ordinary(split) if row in wanted
        }
        self.names = (training / "centers").read_text(encoding="utf-8").splitlines()
        self.ids = numbers(training / "forms")
        self.history = History(training)
        self.seen: dict[tuple[str, str], Panel] = {}

    def site(self, page: int, row: int, start: int, x: int) -> Site:
        """Reconstruct the source and both immediate and outer neighbors."""
        original, text = self.rows[row]
        words = text.split()
        name = self.names[x]
        stop = start + len(name.split())
        if (
            original != page
            or " ".join(words[start:stop]) != name
            or not (2 <= start < stop <= len(words) - 2)
        ):
            raise ValueError("Missing ordinary site")
        return Site(
            page,
            row,
            start,
            x,
            words[start - 2].casefold(),
            words[start - 1],
            words[stop],
            words[stop + 1].casefold(),
        )

    def check(self, key: Key, query: str) -> tuple[str, Task, list[str]]:
        """Enforce spelling restrictions and the fresh condition across both assignments."""
        role, *fields = query.split()
        x, y, *numbers_sent = map(int, fields)
        a = self.site(key.page, key.row, key.at, x)
        b = self.site(key.other, key.second, key.there, y)
        first = self.history.partners[role][x]
        second = self.history.partners[role][y]
        task = Task(a, b, first.y, second.y)
        frame_a, frame_b = a.frame(self.ids), b.frame(self.ids)
        order = (frame_b, frame_a) if key.flip else (frame_a, frame_b)
        control = self.seen.setdefault(
            (role, key.label), Panel(unique=key.label.endswith("_unique"))
        )
        if not task.valid(self.names) or not control.admit(task):
            raise ValueError("Invalid occurrence or repeated article")
        if (a.l1, a.r1, self.names[x].count(" ")) != (
            b.l1,
            b.r1,
            self.names[y].count(" "),
        ):
            raise ValueError("Incompatible near positions")
        if key.flip != task.code("placement")[0] % 2 or numbers_sent != [
            *order[0],
            *order[1],
        ]:
            raise ValueError("Incorrect pairing")
        if key.label.startswith("fresh") and any(
            not self.history.fresh(t, frame_a, frame_b) for t in (x, y)
        ):
            raise ValueError("Known position")
        groups = list(scopes(task, self.names, first, second))
        if all(numbers_sent):
            groups.append("known_words")
        if all(self.history.entirely_new(t, frame_a, frame_b) for t in (x, y)):
            groups.append("new_words")
            if all(numbers_sent):
                groups.append("new_known_words")
        return role, task, groups


@dataclass(slots=True)
class Tally:
    """Report unconditioned wins, ties and the difference from fixed controls."""

    words: set[int] = field(default_factory=set)
    donors: set[int] = field(default_factory=set)
    methods: dict[str, Counter[int]] = field(
        default_factory=lambda: defaultdict(Counter)
    )

    def observe(self, task: Task, votes: dict[str, int]) -> None:
        """Retain distinct term counts as well as independent page counts."""
        self.words.update((task.a.x, task.b.x))
        self.donors.update((task.y, task.z))
        for method, value in votes.items():
            row = self.methods[method]
            row[value] += 1
            row[2] += value > votes["own"]
            row[3] += value < votes["own"]
            row[4] += value > votes["transfer"]
            row[5] += value < votes["transfer"]

    def lines(self) -> Iterator[str]:
        """Award ties half credit, retaining each raw count."""
        for method, c in self.methods.items():
            n = c[-1] + c[0] + c[1]
            pct = 100 * (c[1] + c[0] / 2) / n
            yield f"{method} {n} {len(self.words)} {len(self.donors)} {c[1]} {c[0]} {c[-1]} {pct:.4f} {c[2]} {c[3]} {c[4]} {c[5]}"


def review(split: str, held: Path, training: Path) -> str:
    """Verify all trials before tallying any results."""
    audit = Audit(split, held, training)
    totals: dict[tuple[str, str, str], Tally] = defaultdict(Tally)
    with (
        (held / "contexts").open(encoding="ascii") as q,
        (held / "placements").open(encoding="ascii") as out,
    ):
        methods = next(out, "").split()
        for key, query, reply in zip(keys(held), q, out, strict=True):
            role, task, groups = audit.check(key, query)
            orientation = 1 - 2 * key.flip
            votes = {
                k: orientation * ((v > 0) - (v < 0))
                for k, v in zip(methods, map(int, reply.split()), strict=True)
            }
            if key.label.startswith("fresh") and (votes["own"] or votes["edits"]):
                raise ValueError("Question retained prior evidence")
            for group in groups:
                totals[(role, key.label, group)].observe(task, votes)
    report = [
        "role panel group method n words preferred_donors wins ties losses pct up_vs_own down_vs_own up_vs_transfer down_vs_transfer"
    ]
    for parts, tally in sorted(totals.items()):
        report.extend(" ".join((*parts, line)) for line in tally.lines())
    return "\n".join(report) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("pilot", "dev", "test"))
    split = parser.parse_args().split
    held, training = paths(split)
    (held / "transfer.txt").write_text(review(split, held, training), encoding="ascii")
