"""Find every possible supporting route, with the original row classes fixed."""

from __future__ import annotations

from itertools import product, starmap
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.mobility.check.observe import ALL, CLASSES, line
from ai.training.simple.mobility.check.replay import training

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from sqlite3 import Connection

    from ai.training.simple.mobility.check.observe import Pair, Tokens
    from ai.training.simple.mobility.check.replay import ReadRows

type Exchange = tuple[str, str]


class Lesson(NamedTuple):
    """Require an exchange on a particular subset of the three row classes."""

    pair: Exchange
    classes: int


class Placement(NamedTuple):
    """Keep both physical locations and both immediate contexts."""

    page: int
    p: int
    q: int
    ordinary: str
    simple: str
    stage: int


class Support(NamedTuple):
    """Record every way of obtaining this placement in this subset."""

    place: Placement
    via: tuple[Lesson, ...]


type Graph = dict[Lesson, tuple[Support, ...]]


def targets(db: Connection) -> list[Lesson]:
    """Restrict to published exchanges never observed in the first two rounds."""
    return [
        Lesson((x, y), ALL)
        for x, y in db.execute("""
        SELECT p.x,p.y FROM published p JOIN evidence e USING(x,y)
        WHERE p.stage=3 GROUP BY p.x,p.y
        HAVING min(e.stage)=3 ORDER BY p.x,p.y
    """)
    ]


def sites(db: Connection, lesson: Lesson) -> tuple[Placement, ...]:
    """Retrieve even the rarely observed teachers that never reached publication."""
    return tuple(
        starmap(
            Placement,
            db.execute(
                """SELECT page,p,q,ordinary,simple,stage FROM evidence
                   WHERE x=? AND y=? AND available & ? ORDER BY page""",
                (*lesson.pair, 1 << lesson.classes),
            ),
        )
    )


def reaches(support: Iterable[Placement], required: int) -> bool:
    """Check both context conditions independently at every depth."""
    first = None
    left = right = False
    for n, placement in enumerate(support, 1):
        if first is None:
            first = placement
        left |= placement.ordinary != first.ordinary
        right |= placement.simple != first.simple
        if n >= required and left and right:
            return True
    return False


def words(row: Tokens, phrase: str, p: int, frame: str) -> Tokens:
    """Recover a complete intervening phrase and verify its recorded neighbors."""
    terms = tuple(phrase.split(" "))
    i = p + 1
    if row[i : i + len(terms)] != terms or (row[p], row[i + len(terms)]) != tuple(
        frame.split(" ")
    ):
        raise ValueError(("Unexpected source placement", phrase, p, frame))
    return terms


def origins(lesson: Lesson, place: Placement, rows: Pair) -> Iterator[Lesson]:
    """Work backwards from the nonliteral edge, trying every possible width."""
    a, b = rows
    x = words(a, lesson.pair[0], place.p, place.ordinary)
    y = words(b, lesson.pair[1], place.q, place.simple)
    after_a = place.p + 1 + len(x)
    after_b = place.q + 1 + len(y)
    same_before = a[place.p] == b[place.q]
    same_after = a[after_a] == b[after_b]
    if same_before == same_after:
        raise ValueError(("Need exactly one literal edge", place))
    teacher = lesson.classes ^ CLASSES[place.page % len(CLASSES)]
    if not teacher or teacher >= lesson.classes:
        raise ValueError(("Teacher is not independent of the row", lesson, place))
    reserved = set(x + y)
    for w, v in product(range(1, 4), repeat=2):
        if same_before:
            if after_a + w >= len(a) or after_b + v >= len(b):
                continue
            u, z = a[after_a : after_a + w], b[after_b : after_b + v]
        else:
            if place.p < w or place.q < v:
                continue
            u, z = a[place.p - w + 1 : place.p + 1], b[place.q - v + 1 : place.q + 1]
        if (
            reserved.isdisjoint(u + z)
            and set(u).isdisjoint(z)
            and all(t.isalpha() for t in u + z)
        ):
            yield Lesson((" ".join(u), " ".join(z)), teacher)


def links_for(
    db: Connection,
    n: Lesson,
    s: Placement,
    rows: Pair,
    candidates: dict[Lesson, tuple[Placement, ...]],
) -> tuple[Lesson, ...]:
    """Check support for every compatible segment on the teacher side."""
    via = []
    for prior in origins(n, s, rows):
        if prior not in candidates:
            candidates[prior] = sites(db, prior)
        if reaches(candidates[prior], 2):
            via.append(prior)
    if not via:
        raise ValueError(("No route", n, s))
    return tuple(sorted(via))


def collect(
    db: Connection, goals: Iterable[Lesson], source: ReadRows = training
) -> Graph:
    """Reconstruct predecessors in order from the third round back to the first."""
    graph: Graph = {}
    wanted = set(goals)
    candidates: dict[Lesson, tuple[Placement, ...]] = {}
    while wanted:
        for n in wanted:
            if n not in candidates:
                candidates[n] = sites(db, n)
        needed = {s.page for n in wanted for s in candidates[n] if s.stage > 1}
        rows = (
            {p: (line(a), line(b)) for p, (a, b) in enumerate(source()) if p in needed}
            if needed
            else {}
        )
        earlier: set[Lesson] = set()
        for n in sorted(wanted):
            if not reaches(candidates[n], 3 if n.classes == ALL else 2):
                raise ValueError(("Insufficient evidence", n))
            values = []
            for s in candidates[n]:
                via = (
                    links_for(db, n, s, rows[s.page], candidates) if s.stage > 1 else ()
                )
                earlier.update(via)
                values.append(Support(s, via))
            graph[n] = tuple(values)
        wanted = earlier
    return graph


def required(graph: Graph, goal: Lesson) -> set[Lesson]:
    """Find the entire dependency set for one final exchange."""
    used: set[Lesson] = set()
    stack = [goal]
    while stack:
        current = stack.pop()
        if current not in used:
            used.add(current)
            for e in graph[current]:
                stack.extend(e.via)
    return used
