"""Mask direct first-letter evidence and look for positions left open by other changes."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from hashlib import sha256
from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.spell.initials import reciprocal, relations, strongest
from ai.training.revisions.spell.spelling import form

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

    from ai.training.revisions.spell.initials import Counts, Relation


class Place(NamedTuple):
    """One of at least two changed positions in an ordered pair of expressions."""

    a: str
    b: str
    initial: bool


class Example(NamedTuple):
    """Store a whole older spelling and the character positions to account for."""

    page: int
    old: str
    positions: tuple[Place, ...]


def facts(page: int, x: str, y: str) -> Example | None:
    """Keep aligned equal-length words. Require at least two differing characters."""
    if len(x) != len(y):
        return None
    a, b = x.split(), y.split()
    if len(a) != len(b):
        return None
    changed = []
    for u, v in zip(a, b, strict=True):
        if len(u) != len(v) or u == v or not form(u) or not form(v):
            return None
        changed.extend(
            Place(s, t, j == 0)
            for j, (s, t) in enumerate(zip(u, v, strict=True))
            if s != t
        )
    return Example(page, x, tuple(changed)) if len(changed) >= 2 else None


def cases(folder: Path) -> Iterator[Example]:
    """Use multiple changes in one word or consecutive changes in two to six."""
    for key in ("intervals", "multiple"):
        with (folder / (key + ".tsv")).open(encoding="utf-8") as f:
            for row in f:
                items = row.rstrip("\n").split("\t")
                x, y = items[5:7] if key == "intervals" else items[4:6]
                if entry := facts(int(items[0]), x, y):
                    yield entry


@dataclass
class Pages:
    """Count each page once and check that a second earlier spelling occurs."""

    ids: set[int] = field(default_factory=set)
    seen: str = ""
    varied: bool = False

    def add(self, case: Example) -> None:
        """Ignore duplicate page votes, but retain differences between their Masses."""
        self.ids.add(case.page)
        if self.seen and case.old != self.seen:
            self.varied = True
        else:
            self.seen = case.old

    def count(self) -> int:
        """Apply the same requirements as for the original one-letter changes."""
        return len(self.ids) if self.varied and len(self.ids) >= 3 else 0


type Window = dict[str, Pages]


def winner(rows: Window) -> str:
    """Return the unique eligible winner, or leave the result empty."""
    result = strongest(
        {"": Counter({x: d.count() for x, d in rows.items() if d.count()})}
    )
    return result.get("", "")


def seed(matrix: Counts, remove: set[str]) -> Relation:
    """Delete occurrences of a changed glyph at either end of every direct link."""
    kept = {
        x: Counter({y: n for y, n in neighbors.items() if y not in remove})
        for x, neighbors in matrix.items()
        if x not in remove
    }
    return reciprocal(strongest(kept))


SINGLE = ("bag", "turn", "column", "residual", "inside")


def recover(a: str, examples: list[Example], known: Relation) -> dict[str, str]:
    """Ask for the partner of one hidden glyph, keeping whole spelling pairs apart."""
    votes: dict[str, Window] = {k: defaultdict(Pages) for k in SINGLE}
    for e in examples:
        # Each example was selected because a changed position contains a
        # on the older side. A second unresolved position forbids transfer.
        single = sum(known.get(u) != v for u, v, _ in e.positions) == 1
        for i, (u, v, initial) in enumerate(e.positions):
            if u != a:
                continue
            for q in e.positions:
                if q.b != a:
                    votes["bag"][q.b].add(e)
            other = e.positions[(i + 1) % len(e.positions)].b
            if other != a:
                votes["turn"][other].add(e)
            votes["column"][v].add(e)
            if single:
                votes["residual"][v].add(e)
                if not initial:
                    votes["inside"][v].add(e)
    return {label: winner(records) for label, records in votes.items()}


def expand(examples: list[Example], known: Relation) -> Relation:
    """Propose disjoint mutual links from positions left open on this pass."""
    pairs: dict[tuple[str, str], Pages] = defaultdict(Pages)
    for e in examples:
        missing = None
        for a, b, _ in e.positions:
            if known.get(a) == b:
                continue
            if missing or a in known or b in known:
                break
            missing = (a, b)
        else:
            if missing:
                pairs[missing].add(e)
    matrix: Counts = defaultdict(Counter)
    for (a, b), support in pairs.items():
        if n := support.count():
            matrix[a][b] = n
    return reciprocal(strongest(matrix))


def partition(a: str) -> int:
    """Split glyphs without knowing any intended relationship."""
    return sha256(a.encode()).digest()[0] % 4


def cascade(examples: list[Example], known: Relation) -> Iterator[Relation]:
    """Use new correspondences to expose positions on the next pass."""
    current = dict(known)
    while links := expand(examples, current):
        if links.keys() & current.keys():
            raise ValueError("Conflicting partners")
        yield links
        current.update(links)


def fold(
    folder: Path, matrix: Counts, examples: list[Example], all_letters: set[str]
) -> tuple[dict[str, tuple[str, str]], Relation]:
    """Mask each quarter in turn, before looking for support in other changes."""
    out: dict[str, tuple[str, str]] = {}
    natural = seed(matrix, set())
    with (folder / "rounds.tsv").open("w", encoding="utf-8") as f:
        for h in range(-1, 4):
            hide = {a for a in all_letters if partition(a) == h}
            phases = list(cascade(examples, seed(matrix, hide)))
            for t, relations_added in enumerate(phases, 1):
                if h == -1:
                    natural.update(relations_added)
                for a, b in sorted(relations_added.items()):
                    print(h, t, a, b, int(a in hide), sep="\t", file=f)
                for a in hide & relations_added.keys():
                    y = relations_added[a]
                    out[a] = (y if t == 1 else "", y)
    return out, natural


MASKS = ("initial_map", *SINGLE, "round_one", "closure", "natural")


def learn(folder: Path) -> None:
    """Withhold all first-letter evidence for the requested symbol."""
    matrix = relations(folder)["start"]
    direct = reciprocal(strongest(matrix))
    examples = list(cases(folder))
    membership: dict[str, list[Example]] = defaultdict(list)
    all_letters = set(matrix)
    for group in matrix.values():
        all_letters.update(group)
    for e in examples:
        for a in {p.a for p in e.positions}:
            membership[a].append(e)
        all_letters.update(p.b for p in e.positions)
    all_letters.update(membership)
    learned, natural = fold(folder, matrix, examples, all_letters)
    with (folder / "hidden.tsv").open("w", encoding="utf-8") as f:
        for a in sorted(all_letters):
            result = recover(a, membership[a], seed(matrix, {a}))
            print(
                a,
                direct.get(a, ""),
                *(result[k] for k in SINGLE),
                *learned.get(a, ("", "")),
                natural.get(a, ""),
                sep="\t",
                file=f,
            )


class Masks:
    """Collect separate answers for the same observed letter, under each withholding."""

    def __init__(self, folder: Path) -> None:
        """Keep every abstention explicit."""
        self.guesses: dict[str, Relation] = {}
        with (folder / "hidden.tsv").open(encoding="utf-8") as f:
            for line in f:
                a, *ys = line.rstrip("\n").split("\t")
                self.guesses[a] = dict(zip(MASKS, ys, strict=True))

    def active(self, x: str, p: str) -> Iterable[str]:
        """Vote for the older suffix only when the guessed partner appears."""
        if len(p) <= len(x):
            for method, b in self.guesses.get(x[len(p) - 1], {}).items():
                if b == p[-1]:
                    yield method
