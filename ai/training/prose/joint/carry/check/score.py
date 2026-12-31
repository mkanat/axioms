"""Verify every score with issued ballots, then inspect proposed further marks."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from itertools import chain
from typing import TYPE_CHECKING, NamedTuple

from .election import METHODS, Reply
from .sites import BALLOT, REPLY, TRANSFER, Corpus, table, through_end

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from .sites import Words

type Key = tuple[str, ...]
type Values = dict[Key, list[int]]
type Votes = dict[str, Reply]

DIRECT_CONTROLS = (
    "free",
    "unlinked",
    "strict",
    "incidental",
    "other",
    "exact",
    "donor",
    "donor_replace",
)
MARKED = ("donor_replace", "after_vote", "always", "supported")
COMPARISONS = (
    *((base, "designated") for base in DIRECT_CONTROLS),
    ("incidental", "strict"),
    ("donor", "donor_replace"),
    *(("designated", x) for x in MARKED[1:]),
    *((x, "supported") for x in MARKED[:-1]),
)


@dataclass
class Pair:
    """Accumulate the author's two matches with a separate net per article."""

    n: int = 0
    pages: int = 0
    previous: int = -1
    changed: int = 0
    before: int = 0
    after: int = 0
    gain: int = 0
    loss: int = 0
    net: Counter[int] = field(default_factory=Counter)

    def add(self, article: int, *, old: bool, new: bool, changed: bool) -> None:
        """Count all opened pairs, including those with zero change."""
        self.n += 1
        self.pages += self.previous != article
        self.previous = article
        self.changed += changed
        self.before += old
        self.after += new
        self.gain += new and not old
        self.loss += old and not new
        if new != old:
            self.net[article] += int(new) - int(old)

    def counts(self) -> list[int]:
        """Distinguish the number of changes from the net gain."""
        signed = [0, *self.net.values()]
        if (
            self.before + self.gain != self.after + self.loss
            or sum(signed) != self.after - self.before
        ):
            raise ValueError("Pair accounting disagrees")
        return [
            self.n,
            self.pages,
            self.changed,
            self.before,
            self.after,
            self.gain,
            self.loss,
            sum(x > 0 for x in signed),
            sum(x < 0 for x in signed),
            max(signed),
            min(signed),
        ]


class Reading(NamedTuple):
    """Issued proposal paired with the author's following positions."""

    i: int
    p: int
    page: int
    groups: tuple[str, ...]
    extra: int
    d: int
    x: int
    left: int
    same: bool
    votes: Votes
    truth: Words


class Author:
    """Open target metadata after the decisions have been filed."""

    def __init__(self, c: Corpus) -> None:
        """Keep occurrences of each unknown spelling distinct from other spellings."""
        self.c = c
        self.pages = table(c.dir / "pages")
        self.letters = (c.dir / "letters").read_bytes()
        self.overlap = table(c.base / "prose" / "overlap" / f"{c.split}.rows")

    def clear(self, row: int) -> bool:
        """Require no overlapping full paragraph or 32-position training run."""
        return not any(self.overlap[2 * row : 2 * row + 2])

    def alnum(self, requested: set[int]) -> set[int]:
        """Only decode relevant spellings. Include new spellings in the same ordering."""
        words = self.c.base / "links" / "index" / "words"
        remaining = requested - {0}
        result: set[int] = set()
        if not remaining:
            return result
        with words.open("rb") as first, (self.c.dir / "new").open("rb") as second:
            for i, raw in enumerate(chain(first, second)):
                if i not in remaining:
                    continue
                remaining.remove(i)
                word = raw.decode("utf-8").rstrip("\n")
                if bool(self.letters[i]) != word.isalpha():
                    raise ValueError("Unexpected spelling order")
                if any(char.isalnum() for char in word):
                    result.add(i)
                if not remaining:
                    break
        if remaining:
            raise ValueError("Missing spelling")
        return result

    def decisions(self) -> Iterator[tuple[Words, Words, Words]]:
        """Join transfers, original replies and new ballots by independent order."""
        c = self.c
        with (
            (c.source / "whole").open("rb") as old,
            (c.source / "whole.replies").open("rb") as answers,
            (c.output / "rows").open("rb") as rows,
        ):
            while data := old.read(TRANSFER.size):
                a: Words = TRANSFER.unpack(data)
                if a[15] != 3:
                    continue
                issued: Words = BALLOT.unpack(rows.read(BALLOT.size))
                orig: Words = REPLY.unpack(answers.read(REPLY.size))
                if (
                    issued[0] != orig[0]
                    or issued[0] != a[0]
                    or issued[2] != a[6]
                    or orig[issued[1]] != issued[2]
                ):
                    raise ValueError("Wrong transfer")
                yield a, orig, issued
            if rows.read(1) or answers.read(1):
                raise ValueError("Extra decisions")

    def read(self) -> Iterator[Reading]:
        """Preserve the first proposal on an article regardless of availability."""
        c = self.c
        previous = -1
        for a, orig, issued in self.decisions():
            i, extra, x = issued[:3]
            votes = decode(issued)
            o = c.opening(i)
            page = self.pages[o.row]
            p = o.p + 1 + extra
            left = c.starts[o.row + 1] - 1 - p
            same = left >= 0 and tuple(c.text[o.p + 1 : p]) == orig[1 : extra + 1]
            truth = through_end(c.text, p, 12) if left >= 0 else ()
            flags = {
                "all": True,
                "alphabetic": bool(self.letters[x]),
                "clear": self.clear(o.row),
                "known": bool(a[10]),
                "unknown": not a[10],
                "correct_prompt": same,
                "changed_prompt": left >= 0 and not same,
                "first": page != previous,
                "fixed_x": bool(issued[3]),
                "fixed_y": bool(issued[4]),
                "no_fixed_x": not issued[3],
                "no_fixed_y": not issued[4],
                "unlinked": bool(votes["unlinked"].initial),
                "both_kinds": bool(
                    votes["strict"].initial and votes["incidental"].initial
                ),
                "one_site": votes["designated"].initial == 1,
                "multiple": votes["designated"].initial > 1,
                "full_confirmation": a[17] == 3,
            }
            previous = page
            yield Reading(
                i,
                p,
                page,
                tuple(key for key in flags if flags[key]),
                extra,
                a[4],
                x,
                left,
                same,
                votes,
                truth,
            )


def decode(issued: Words) -> Votes:
    """Read the complete reply from the exact seventeen-integer record."""
    return {
        method: Reply(
            issued[k],
            issued[k + 1],
            issued[k + 2],
            issued[k + 3],
            issued[k + 4],
            issued[k + 5 : k + 17],
        )
        for method, k in zip(METHODS, range(6, len(issued), 17), strict=True)
    }


class Event(NamedTuple):
    """First additional mark of a particular writer."""

    method: str
    period: str
    page: int
    x: int
    y: int
    target: int
    enough: bool


def events(r: Reading, c: Corpus) -> Iterator[tuple[Event, list[int]]]:
    """Recount the original mark and both adjacent authored positions."""
    for name in MARKED:
        v = r.votes[name]
        if not v.marks:
            continue
        k = next(j for j in range(12) if v.marks & (1 << j))
        real = k < r.left
        enough = k <= r.left
        target = r.truth[k] if real else 0
        prior = real and r.same and r.truth[:k] == v.words[:k]
        nearby = k + 1 < r.left
        p = r.p + k
        area = "within" if k + r.extra < 6 else "beyond"
        point = Event(name, area, r.page, r.x, v.y, target, enough)
        yield (
            point,
            [
                1,
                int(enough),
                int(real),
                int(target == r.x),
                int(target == v.y),
                int(nearby),
                *(int(nearby and c.text[pos] == r.x) for pos in (p - 1, p, p + 1)),
                int(prior),
                int(prior and target == r.x),
                int(prior and target == v.y),
            ],
        )


def accumulate(counts: Values, key: Key, values: list[int]) -> None:
    """Add a single recorded observation to a count vector."""
    total = counts.setdefault(key, [0] * len(values))
    for i, n in enumerate(values):
        total[i] += n


def pairs(r: Reading, panels: dict[Key, Pair]) -> None:
    """Recompute every eligible horizon from exact ID comparisons."""
    questions = {"one": 1, "through_end": 12}
    if r.left >= 6:
        questions["six"] = 6
    if r.left >= 12:
        questions["twelve"] = 12
    if r.extra < 6:
        questions["rest"] = 6 - r.extra
    for before, after in COMPARISONS:
        a, b = r.votes[before], r.votes[after]
        if not a.initial or not b.initial:
            continue
        for q, n in questions.items():
            x, y, truth = a.words[:n], b.words[:n], r.truth[:n]
            for group in r.groups:
                panels[(group, before, after, q)].add(
                    r.page, old=x == truth, new=y == truth, changed=x != y
                )


def compare(output: Path, keys: int, rows: Values) -> None:
    """Require an exact match and the absence of omitted groups."""
    n = len(rows)
    with output.open(encoding="utf-8") as f:
        lines = csv.reader(f, delimiter="\t")
        next(lines)
        for row in lines:
            name = tuple(row[:keys])
            values = [int(v) for v in row[keys:]]
            actual = rows.pop(name)
            if values != actual:
                raise ValueError((output, name, values, actual))
    if rows:
        raise ValueError(f"Missing output groups in {output}")
    print(output.name, n, "matched")


def screens(a: Author, alnum: set[int], x: int, y: int, target: int) -> list[str]:
    """Distinguish alphabetic spellings from those containing letters or digits."""
    labels = ["all"]
    if a.letters[target]:
        labels.append("author_letters")
    if a.letters[x] and a.letters[y]:
        labels.append("letters")
        if a.letters[target]:
            labels.append("letters_author")
    if x in alnum and y in alnum:
        labels.append("alnum")
        if target in alnum:
            labels.append("alnum_author")
    return labels


def mark_panels(a: Author, points: list[Event]) -> None:
    """Break out the first mark by spelling and availability to answer."""
    alnum = a.alnum({w for e in points for w in (e.x, e.y, e.target)})
    panels: dict[Key, Pair] = defaultdict(Pair)
    total: Counter[Key] = Counter()
    for e in points:
        for group in screens(a, alnum, e.x, e.y, e.target):
            for interval in ("all", e.period):
                key = e.method, interval, group
                total[key] += 1
                if e.enough:
                    panels[key].add(
                        e.page, old=e.target == e.y, new=e.target == e.x, changed=True
                    )
    output = a.c.work / "marks.tsv"
    with output.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(
            [
                "writer",
                "horizon",
                "group",
                "marks",
                "available",
                "pages",
                "changed",
                "y",
                "x",
                "gain",
                "loss",
                "up",
                "down",
                "max",
                "min",
            ]
        )
        for key in sorted(total):
            writer.writerow([*key, total[key], *panels[key].counts()])


def score(c: Corpus) -> None:
    """Check three separate tables and report additional spelling screens."""
    a = Author(c)
    coverage: Values = {}
    last: dict[str, int] = {}
    panels: dict[Key, Pair] = defaultdict(Pair)
    marks: Values = {}
    extra: list[Event] = []
    for r in a.read():
        for group in r.groups:
            accumulate(
                coverage,
                (group,),
                [
                    1,
                    int(r.page != last.get(group)),
                    int(r.left >= 0),
                    int(r.same),
                    int(r.left >= 1),
                    int(r.left >= 6),
                    int(r.left >= 12),
                    *(int(v.initial > 0) for v in r.votes.values()),
                ],
            )
            last[group] = r.page
        if r.left >= 0:
            pairs(r, panels)
        for point, values in events(r, c):
            extra.append(point)
            if r.left < 0:
                continue
            for group in r.groups:
                for area in (point.period, "all"):
                    accumulate(marks, (group, point.method, area), values)
    compare(c.output / "coverage.tsv", 1, coverage)
    compare(c.output / "pairs.tsv", 4, {key: v.counts() for key, v in panels.items()})
    compare(c.output / "events.tsv", 3, marks)
    mark_panels(a, extra)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", choices=("pilot", "dev", "test"))
    score(Corpus(parser.parse_args().name))
