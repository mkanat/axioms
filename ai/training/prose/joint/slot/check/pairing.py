"""Recount every donor-excluded two-position observation in the rehearsal."""

from __future__ import annotations

from collections import defaultdict
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.joint.slot.check.pilot import WORK, WRITER
from ai.training.prose.joint.slot.check.scores import (
    Counts,
    Report,
    clear,
    records,
    seen,
)

if TYPE_CHECKING:
    from ai.training.prose.joint.slot.check.replay import (
        Book,
        Opening,
        Result,
        Sequence,
    )

PAIR = Struct("<17I")


def articles(book: Book, o: Opening, x: int, f: int, *, forward: bool) -> int:
    """Collect article identities for one displaced pair in its specified order."""
    excluded = book.article[o.donor]
    q = book.text[o.donor + 2 - o.d : o.donor + 1]
    pages: set[int] = set()
    for t in book.posts[x]:
        page = book.article[t]
        other = t + o.d if forward else t - o.d
        if page == excluded or not 0 <= other < len(book.text) or book.text[other] != f:
            continue
        inside = book.text[min(t, other) + 1 : max(t, other)]
        if 0 not in inside and inside != q:
            pages.add(page)
    return len(pages)


def four(book: Book, o: Opening, f: int, *, forward: bool) -> Sequence:
    """Keep XF, YZ, XZ and YF separate for one endpoint F."""
    pairs = (o.x, f), (o.y, o.z), (o.x, o.z), (o.y, f)
    return tuple(articles(book, o, a, b, forward=forward) for a, b in pairs)


def source(book: Book) -> bytes:
    """Compare all 16 article counts per original offer with the saved evidence."""
    rebuilt = bytearray()
    for r in records().values():
        if r.votes["exact"].origin:
            counts = (
                count
                for name in ("exact", "every")
                for sense in (True, False)
                for count in four(book, r.query, r.votes[name].mass, forward=sense)
            )
            rebuilt.extend(PAIR.pack(r.query.number, *counts))
    (WORK / "pairing").write_bytes(rebuilt)
    if rebuilt != (WRITER / "pairing").read_bytes():
        raise ValueError("Different paired article counts")
    print("pairing matched", len(rebuilt) // PAIR.size, "records")
    return bytes(rebuilt)


def rules(fields: Sequence) -> set[str]:
    """Return every nonexclusive group supported by the measurements."""
    keys = {"all"}
    for stem, data in (("", fields[:4]), ("reversed_", fields[4:])):
        xf, yz, xz, yf = data
        repeated = min(xf, yz) > 1
        unique = xz + yf == 0
        if repeated:
            keys.add(stem + "repeated")
        if unique:
            keys.add(stem + "uncrossed")
        if repeated and unique:
            keys.add(stem + "specific")
        if xf >= 2 and not xz:
            keys.add(stem + "x_only")
        if yz >= 2 and not yf:
            keys.add(stem + "y_only")
        if xf > xz and yz > yf:
            keys.add(stem + "larger")
    return keys


type Groups = dict[tuple[str, ...], Counts]


class Point(NamedTuple):
    """A previously filed offer and its evaluation-only observations."""

    entry: Result
    page: int
    actual: Sequence
    unshared: bool
    unknown: bool
    alphabet: frozenset[int]
    joint: Sequence

    def add(self, support: Sequence, panels: Groups) -> None:
        """Add all methods on a common opening."""
        q = self.entry.query
        controls = {"combined": self.joint, "donor": (q.z,)}
        first, second = rules(support[:8]), rules(support[8:])
        exact, every = self.entry.votes["exact"].mass, self.entry.votes["every"].mass
        for method, f, active, rivals in (
            ("exact", exact, first, controls),
            ("every", every, second, controls),
            ("both", exact, first & second, {"every": (every,)}),
        ):
            groups = ["all", "first"]
            if self.unshared:
                groups.append("clear")
            if {q.x, q.y, q.z, f} <= self.alphabet:
                groups.append("letters")
            if self.unknown:
                groups.append("new_xq")
            for condition in active:
                for scope in groups:
                    for name, old in rivals.items():
                        cell = panels[(method, condition, scope, name)]
                        if scope != "first" or self.page not in cell.signs:
                            cell.add(self.page, self.actual, (f,), old)


def check(corpus: Report, data: bytes) -> None:
    """Recompute all subsets after the source check has finished."""
    panels: Groups = defaultdict(Counts)
    requested = records()
    pairs = {a[0]: a[1:] for a in PAIR.iter_unpack(data)}
    i = -1
    for page, row in corpus.dev:
        unshared = clear(corpus.book, row)
        for end in range(1, len(row) + 1):
            i += 1
            if i not in pairs:
                continue
            actual = row[end : end + 1] or (0,)
            unknown = not seen(corpus.book, row[end - requested[i].query.d : end])
            point = Point(
                requested[i],
                page,
                actual,
                unshared,
                unknown,
                corpus.letters,
                corpus.baseline(i, actual)["combined"],
            )
            point.add(pairs[i], panels)
    lines = (WRITER / "pairing.tsv").read_text(encoding="ascii").splitlines()
    for line in lines[1:]:
        row = line.split("\t")
        old = tuple(map(int, row[4:]))
        new = panels.pop(tuple(row[:4])).record()[:-2]
        if old != new:
            raise ValueError((row[:4], old, new))
    if panels:
        raise ValueError(list(panels))
    print("pairing matched", len(lines) - 1, "rows of outcomes")


if __name__ == "__main__":
    report = Report()
    check(report, source(report.book))
