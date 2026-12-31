"""Recount article agreements on selected queries from words in original positions."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.align.checks.spelling import origins, strings

if TYPE_CHECKING:
    from collections.abc import Iterable

    from ai.training.simple.align.checks.spelling import Origin, Source, Words

type Rank = tuple[int, ...]
type Ranks = tuple[Rank, ...]
type Rarity = dict[Origin, int]
LIMIT = 64
NAMES = (
    "places",
    "bag",
    "start",
    "numbers",
    "uppercase",
    "single",
    "pair",
    "seldom",
    "anywhere",
    "reflected",
    "same_order",
    "opposite",
    "origin_count",
    "positioned_singles",
)


@dataclass(slots=True)
class Incidence:
    """Save the entire list of supporters of every eligible query origin."""

    total: int = 0
    training: int = 0
    witnesses: list[int] = field(default_factory=list)

    def add(self, index: int, *, training: bool) -> None:
        """Retain addresses only up to the per-side admission limit."""
        self.total += 1
        self.training += training
        if self.total <= LIMIT:
            self.witnesses.append(index)
        elif self.total == LIMIT + 1:
            self.witnesses.clear()


class QueryRows:
    """Measure every query origin in both complete pools of alternatives."""

    def __init__(self, questions: Iterable[Words], *, hidden: bool) -> None:
        """Retain exactly the origins relevant to the chosen questions."""
        self.hidden = hidden
        selected: set[Origin] = set()
        for row in questions:
            selected.update(origins(strings(row, hidden=hidden)))
        self.english = {key: Incidence() for key in selected}
        self.simple = {key: Incidence() for key in selected}

    def side(self, side: str) -> dict[Origin, Incidence]:
        """Identify the source edition."""
        if side == "en":
            return self.english
        if side == "simple":
            return self.simple
        raise ValueError(side)

    def observe(self, language: str, index: int, row: Words, *, training: bool) -> None:
        """Count repeated words once per paragraph."""
        evidence = self.side(language)
        for key in origins(row):
            if (info := evidence.get(key)) is not None:
                info.add(index, training=training)

    def propose(self, row: Words, other: str) -> tuple[Rarity, list[int]]:
        """Find every eligible alternative in the other edition."""
        rarity: Rarity = {}
        candidates = set[int]()
        opposite = self.side(other)
        for key in origins(row):
            a = self.english[key]
            b = self.simple[key]
            if 1 <= a.total <= LIMIT and 1 <= b.total <= LIMIT:
                rarity[key] = 129 - (a.total + b.total)
                candidates.update(opposite[key].witnesses)
        return rarity, sorted(candidates)

    def available_before(self, row: Words) -> int:
        """Count shared origins admitted when only the training rows set the ceiling."""
        return sum(
            bool(self.english[k].total and self.simple[k].total)
            and max(self.english[k].training, self.simple[k].training) <= LIMIT
            for k in origins(row)
        )

    def training_ceiling(self, q: Words, r: Words) -> bool:
        """Ask whether the training rows alone would admit either kind of shared origin."""
        return any(
            max(self.english[k].training, self.simple[k].training) <= LIMIT
            for k in origins(q) & origins(r)
        )


class Passage:
    """Record the first position of each spelling in the projected paragraph."""

    def __init__(self, raw: Words, *, hidden: bool) -> None:
        """Keep original coordinates, including every omitted word."""
        self.raw = raw
        self.view = strings(raw, hidden=hidden)
        self.pos: dict[str, int] = {}
        for p, t in enumerate(self.view):
            if t:
                self.pos.setdefault(t, p)

    def first(self, word: str) -> str:
        """Return the first observed spelling with case restored."""
        return self.raw[self.pos[word]]


def agreements(ordinary: Passage, simple: Passage, rarity: Rarity) -> Ranks:
    """Rank a single admitted pair in fourteen ways using the original spellings."""
    singles = []
    pairs = []
    for key in origins(simple.view) & origins(ordinary.view):
        if key in rarity:
            (singles if len(key) == 1 else pairs).append(rarity[key])
    n = len(singles) + len(pairs)
    if not n:
        raise ValueError("Proposed without a qualifying origin")
    rare = max(singles + pairs)
    terms = ordinary.pos.keys() & simple.pos.keys()
    common = len(terms)
    first = 0
    for left, right in zip(ordinary.view, simple.view, strict=False):
        if not left or left != right:
            break
        first += 1
    digits = sum(any(c.isdigit() for c in ordinary.first(w)) for w in terms)
    capitals = sum(
        all(any(c.isupper() for c in p.first(w)) for p in (ordinary, simple))
        for w in terms
    )
    direct = max(Counter(ordinary.pos[w] - simple.pos[w] for w in terms).values())
    mirror = max(Counter(ordinary.pos[w] + simple.pos[w] for w in terms).values())
    return (
        (n, rare, direct, common),
        (common,),
        (first,),
        (digits,),
        (capitals,),
        (len(singles), max(singles, default=0), common),
        (len(pairs), max(pairs, default=0), common),
        (rare, n, common),
        (n, rare, common),
        (n, rare, mirror, common),
        (direct, common),
        (mirror, common),
        (n, common),
        (len(singles), max(singles, default=0), direct, common),
    )


class Decision(NamedTuple):
    """Record a score before encoding it as a four-byte field."""

    rank: Rank = ()
    target: int = 4294967295
    ties: int = 0

    def fields(self) -> tuple[int, int, int]:
        """Produce the three corresponding fields for the released comparison."""
        value = int.from_bytes(bytes(self.rank).ljust(4, b"\x00"), "big")
        return value, self.target, self.ties


class Outcome(NamedTuple):
    """Record admission of the true pair separately from rank verification."""

    candidates: int
    votes: list[Decision]
    eligible: bool
    training_only: bool
    used_origins: int
    training_origins: int

    def fields(self) -> tuple[int, ...]:
        """Serialize the independent decisions for a field-by-field comparison."""
        return (*(item for d in self.votes for item in d.fields()), self.candidates)


def replay(q: int, source: Source, other: Source, book: QueryRows) -> Outcome:
    """Find all maxima and record ties explicitly in the other edition's order."""
    question = Passage(source.question(q), hidden=book.hidden)
    evidence, ids = book.propose(question.view, other.side)
    best = [Decision() for _ in NAMES]
    for k in ids:
        target = Passage(other.question(k), hidden=book.hidden)
        ordinary, simple = (
            (question, target) if source.side == "en" else (target, question)
        )
        values = agreements(ordinary, simple, evidence)
        for i, r in enumerate(values):
            if r[0] > 0 and r >= best[i].rank:
                old = best[i]
                best[i] = (
                    Decision(r, k, 1)
                    if r > old.rank
                    else Decision(r, old.target, old.ties + 1)
                )
    # Only after choosing the answers, check whether the same subject was eligible.
    truth = other.index[source.order[q]]
    ref = strings(other.question(truth), hidden=book.hidden)
    if source.place(q) != other.place(truth):
        raise ValueError("Unpaired sources")
    if (truth in ids) != bool(origins(ref) & evidence.keys()):
        raise ValueError("Broken coverage check")
    return Outcome(
        len(ids),
        best,
        truth in ids,
        book.training_ceiling(question.view, ref),
        len(evidence),
        book.available_before(question.view),
    )
