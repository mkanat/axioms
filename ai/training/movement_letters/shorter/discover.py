"""Find a shorter Mass for a mover by keeping the rest of the letters fixed."""

from __future__ import annotations

from collections import Counter, defaultdict
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.movement_letters.cuts import units
from ai.training.movement_letters.motions import (
    MAX_HEAD,
    MIN_TAIL,
    Inventory,
    sources,
    unique,
)
from ai.training.movement_letters.motions import WORK as MAIN

if TYPE_CHECKING:
    from collections.abc import Iterator

WORK = MAIN / "shorter"
HERE = Path(__file__).parent
MIN_SHARED = 100
MIN_FORM = 3
type Index = dict[str, str]


class Pair(NamedTuple):
    """One AX T . opposite A H T . or H A T ? with X a proper suffix of H."""

    a: str
    h: str
    x: str
    tail: str
    mark: str
    short_id: str
    full_id: str

    @property
    def form(self) -> str:
        """A possible first Mass in the unexpanded spelling."""
        return self.a + self.x


def roles() -> Inventory:
    """Use the original raw exchanges, before any word divisions."""
    return Inventory.shared(Counter((r.opening, r.head) for r in unique()))


def shorter(
    statements: Index, opening: tuple[str, str], tail: str, mark: str, uid: str
) -> Iterator[Pair]:
    """Try every nonempty proper ending while retaining all the other letters."""
    a, h = opening
    for j in range(1, len(h)):
        x = h[j:]
        if original := statements.get(a + x + tail):
            yield Pair(a, h, x, tail, mark, original, uid)


def direct(statements: Index, questions: Index, known: Inventory) -> Iterator[Pair]:
    """Search both End marks for each allowed A and H from the rotations."""
    for rows, mark in ((statements, "."), (questions, "?")):
        starts: dict[str, list[tuple[str, str]]] = defaultdict(list)
        for a in sorted(known.openings):
            for h in sorted(known.heads):
                starts[a + h if mark == "." else h + a].append((a, h))
        limit = max(map(len, starts))
        for body, uid in rows.items():
            for i in range(2, min(len(body) - MIN_TAIL, limit) + 1):
                for a, h in starts.get(body[:i], ()):
                    yield from shorter(statements, (a, h), body[i:], mark, uid)


def frequent(pairs: list[Pair]) -> list[Pair]:
    """Pool over openings, tails and final marks, holding X and H fixed."""
    evidence = Counter((p.x, p.h) for p in pairs)
    return [p for p in pairs if evidence[(p.x, p.h)] >= MIN_SHARED]


def additional(
    statements: Index,
    questions: Index,
    known: Inventory,
    endings: set[str],
    counts: Counter[str],
) -> list[Pair]:
    """Realign at X, searching for H that never made an exact initial exchange."""
    possible: list[Pair] = []
    starts: dict[str, list[str]] = defaultdict(list)
    for a in sorted(known.openings):
        starts[a[0]].append(a)
    for body, uid in statements.items():
        for a in starts.get(body[0], ()):
            if not body.startswith(a):
                continue
            limit = min(len(body) - MIN_TAIL, len(a) + MAX_HEAD)
            for i in range(len(a) + 2, limit + 1):
                h = body[len(a) : i]
                if h in known.heads or counts[h] < MIN_FORM:
                    continue
                possible.extend(
                    p
                    for p in shorter(statements, (a, h), body[i:], ".", uid)
                    if p.x in endings
                )
    return place(frequent(possible), questions, starts)


def place(
    recurrent: list[Pair], questions: Index, starts: dict[str, list[str]]
) -> list[Pair]:
    """Require the expansion itself to occupy Start."""
    # As well as A H in statements, require H A with two A in questions.
    places: dict[str, set[str]] = defaultdict(set)
    for h in sorted({p.h for p in recurrent}):
        for q in questions:
            if q.startswith(h):
                for a in starts.get(q[len(h) : len(h) + 1], ()):
                    if q.startswith(h + a) and len(q) >= len(h + a) + MIN_TAIL:
                        places[h].add(a)
        print("Additional", h, "question positions", sorted(places[h]))
    return [p for p in recurrent if len(places[p.h]) >= 2]


def read() -> list[Pair]:
    """Read the saved raw IDs and alignments."""
    with (WORK / "pairs.tsv").open(encoding="ascii") as data:
        return [Pair(*row.split()) for row in data]


def prepare() -> None:
    """Save the witnessed contrasts and their sources without old word divisions."""
    WORK.mkdir(parents=True, exist_ok=True)
    statements, questions = sources()
    known = roles()
    records = list(direct(statements, questions, known))
    print("Raw contrast counts", Counter(p.mark for p in records))
    selected = frequent(records)
    counts = Counter(w for row in units("train") for w in row)
    extra = additional(statements, questions, known, {p.x for p in selected}, counts)
    with (WORK / "pairs.tsv").open("w", encoding="ascii") as out:
        for p in sorted(selected + extra):
            print(*p, sep="\t", file=out)
    print("Eligible", Counter((p.h, p.x) for p in read()).most_common())


if __name__ == "__main__":
    prepare()
