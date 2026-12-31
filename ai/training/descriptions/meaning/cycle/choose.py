"""Read two complete issued replies back into their own input paragraph."""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from contextlib import ExitStack
from fractions import Fraction
from itertools import zip_longest
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.meaning.intervals.choose import (
    POLICIES,
    Library,
    Roles,
    Shape,
    libraries,
)
from ai.training.descriptions.meaning.intervals.learn import ROLE, Arrangement, folder
from ai.training.descriptions.meaning.intervals.phrase import starts
from ai.training.descriptions.meaning.prepare import DATA, WORK
from ai.training.descriptions.meaning.replay import stream
from ai.training.descriptions.meaning.reserve import strict_pair
from ai.training.descriptions.meaning.write.input import output, source

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.descriptions.meaning.write.score import Words

REPLIES = {
    "partner": "answers/main",
    "raw": "answers/raw",
    "source": "admit/source",
    "source_raw": "admit/source_raw",
}
CONTESTS = {
    "selection": ("source", "partner"),
    "movement": ("raw", "partner"),
    "source_moves": ("source_raw", "source"),
}
CHECKS = (
    "pair",
    "shared",
    "prose",
    "reply",
    "flip_x",
    "flip_y",
    "flip_both",
    "position",
    "gap",
    "filled",
    "strict",
)
RULES = (*CHECKS, "count", "fraction", "position_fraction", "keep", "replace")


def root(split: str, ratio: int, *, pilot: bool) -> Path:
    """Locate whole-description candidates and restrict rehearsal to development."""
    if pilot and split != "dev":
        raise ValueError("Rehearse only in development")
    return output(pilot=pilot) / (split + ".blank") / str(ratio)


def directory(base: Path) -> Path:
    """Separate decisions from the competing writers."""
    return WORK / "cycle" / base.parent.parent.name / base.parent.name / base.name


def lookup(*, pilot: bool) -> Library:
    """Include all eligible displacements, even if no intervening words fit."""
    result = Library(gaps=libraries(folder(pilot=pilot))["main"].gaps)
    book = {}
    for row in stream(output(pilot=pilot) / "entries", ROLE):
        if row[6] & 4:
            book[Arrangement.parse(row)] = Fraction(row[12], row[13] + row[14])
    needed = {i for r in book for i in (*r.x, *r.y)}
    with (source(pilot=pilot) / "words").open(encoding="utf-8") as f:
        names = {i: line.strip() for i, line in enumerate(f) if i in needed}
    for r, rate in book.items():
        x = tuple(names[i] for i in r.x)
        y = tuple(names[i] for i in r.y)
        if rate * 128 < 1:
            raise ValueError("Unexpected discovery threshold")
        result.lookup[y].append((Roles(x, y, r.dx, r.dy), rate))
    return result


def offset(start: int, width: int, k: int) -> int:
    """Signed position of an interval with respect to a separate Mass."""
    if k < start:
        return start - k
    if k >= start + width:
        return start + width - 1 - k
    raise ValueError("Expected two disjoint placements")


class Location(NamedTuple):
    """A pair of unique intervals whose Masses are absent from the other row."""

    role: Roles
    fraction: Fraction
    i: int
    j: int

    def compare(self, book: Library, p: Words, d: Words, anchor: str) -> Iterator[str]:
        """Check each sign and then the words predicted between the two ends."""
        role = self.role
        k = p.index(anchor)
        x = offset(self.i, len(role.x), k)
        y = offset(self.j, len(role.y), d.index(anchor))
        yield "shared"
        if x == role.dx:
            yield "prose"
        if y == role.dy:
            yield "reply"
        if abs(x) != abs(role.dx) or abs(y) != abs(role.dy):
            return
        if (x, y) != (role.dx, role.dy):
            yield (
                "flip_both"
                if x != role.dx and y != role.dy
                else ("flip_x" if x != role.dx else "flip_y")
            )
            return
        yield "position"
        if strict_pair("".join(role.x), "".join(role.y)):
            yield "strict"
        if abs(x) == 1:
            return
        yield "gap"
        gap = p[k + 1 : self.i] if x > 0 else p[self.i + len(role.x) : k]
        proposed = book.choose(
            Shape(role, self.j, anchor, self.fraction), POLICIES["varied"]
        )
        if proposed and proposed.words.gap == gap:
            yield "filled"


def locations(book: Library, p: Words, d: Words) -> Iterator[Location]:
    """Look up a possible partner without knowing the role that generated the reply."""
    spots: dict[Words, list[int]] = defaultdict(list)
    for j in range(len(d)):
        for end in range(j + 1, min(j + 3, len(d)) + 1):
            spots[d[j:end]].append(j)
    for y, sites in spots.items():
        if len(sites) != 1 or any(w in p for w in y):
            continue
        for role, rate in book.lookup.get(y, ()):
            if any(w in d for w in role.x):
                continue
            places = starts(p, role.x)
            if len(places) == 1:
                yield Location(role, rate, places[0], sites[0])


class Reading(NamedTuple):
    """Retain every binary witness and both literal overlap counts."""

    checks: set[str]
    shared: int
    length: int

    @classmethod
    def inspect(cls, book: Library, p: Words, d: Words) -> Reading:
        """Read each issued reply independently of any competitor."""
        distinct = {w for w in d if len(w) >= 2 and w.isalpha()}
        shared = {w for w in distinct if w in p}
        unique = {w for w in shared if p.count(w) == d.count(w) == 1}
        tests: set[str] = set()
        for place in locations(book, p, d):
            tests.add("pair")
            for k in unique:
                tests.update(place.compare(book, p, d, k))
        return cls(tests, len(shared), len(distinct))

    def compare(self, replacement: Reading) -> dict[str, str]:
        """Only an R in a decision column changes the issued answer."""

        def relation(a: int, b: int) -> str:
            if a != b:
                return "R" if b > a else "I"
            return "B" if a else "N"

        choices = {
            k: relation(k in self.checks, k in replacement.checks) for k in CHECKS
        }
        choices["count"] = relation(self.shared, replacement.shared)
        choices["fraction"] = relation(
            self.shared * max(1, replacement.length),
            replacement.shared * max(1, self.length),
        )
        a = choices["position"]
        choices["position_fraction"] = a if a in {"I", "R"} else choices["fraction"]
        return choices | {"keep": "I", "replace": "R"}


def request_rows(split: str, *, pilot: bool) -> Iterator[tuple[int, Words]]:
    """Allow only the same blank prompts as the earlier writers."""
    path = DATA / "checks" / (split + ".blank.tsv")
    with path.open(encoding="utf-8") as f:
        for i, line in enumerate(f):
            page, cut, paragraph, prefix = line.removesuffix("\n").split("\t")
            if (page, cut, prefix) != (str(i), "0", ""):
                raise ValueError("Unexpected prompt")
            if not pilot or i % 10 == 9:
                yield i, tuple(paragraph.casefold().split())


def response(line: str, page: int) -> Words:
    """Read a single issued blank response, including abstention."""
    ordinal, cut, status, reply = line.removesuffix("\n").split("\t")
    if ordinal != str(page) or cut != "0":
        raise ValueError("Wrong response order")
    if status == "pass" and not reply:
        return ()
    if status == "end" and reply:
        return tuple(reply.casefold().split())
    raise ValueError("Expected a complete reply or a pass")


def questions(
    base: Path, split: str, *, pilot: bool
) -> Iterator[tuple[int, Words, dict[str, Words]]]:
    """Match the four proposals on every supplied article, checking coverage."""
    with ExitStack() as stack:
        outputs = [
            stack.enter_context((base / (name + ".tsv")).open(encoding="utf-8"))
            for name in REPLIES.values()
        ]
        requests = request_rows(split, pilot=pilot)
        for req, replies in zip_longest(requests, zip(*outputs, strict=True)):
            if req is None or replies is None:
                raise ValueError("Missing question or reply")
            page, p = req
            records = {
                k: response(line, page)
                for k, line in zip(REPLIES, replies, strict=True)
            }
            if any(records.values()) and not all(records.values()):
                raise ValueError(f"Coverage changed at {page}")
            yield page, p, records


def issue(split: str, ratio: int, *, pilot: bool) -> None:
    """Record every comparison without opening a target description."""
    base = root(split, ratio, pilot=pilot)
    book = lookup(pilot=pilot)
    destination = directory(base)
    destination.mkdir(exist_ok=True, parents=True)
    n = m = 0
    with (destination / "choices.tsv").open("w", encoding="utf-8", newline="") as f:
        sheet = csv.writer(f, delimiter="\t", lineterminator="\n")
        sheet.writerow(["page", "contest", "status", *RULES])
        for page, p, proposed in questions(base, split, pilot=pilot):
            n += 1
            if not proposed["partner"]:
                for contest in CONTESTS:
                    sheet.writerow([page, contest, "pass", *([""] * len(RULES))])
                continue
            m += 1
            seen = {name: Reading.inspect(book, p, d) for name, d in proposed.items()}
            for contest, (u, v) in CONTESTS.items():
                values = seen[u].compare(seen[v])
                sheet.writerow([page, contest, "end", *(values[k] for k in RULES)])
    print(n, "prompts and", m, "common replies in each comparison")


def main() -> None:
    """Decide all cases using only initial proposals and the visible paragraph."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--ratio", type=int, required=True)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    issue(args.split, args.ratio, pilot=args.pilot)


if __name__ == "__main__":
    main()
