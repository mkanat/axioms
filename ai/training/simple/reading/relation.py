"""Read the two answers to a difficult identification alongside the actual pair."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.reading.corpus import (
    COHORTS,
    Corpus,
    choices,
    display,
    rank,
)
from ai.training.simple.reading.packets import Trial

if TYPE_CHECKING:
    from ai.training.simple.reading.corpus import (
        Key,
        Pick,
        Words,
    )
    from ai.training.simple.reading.packets import Display

WIDTH = 96
MASK = "·"
LEVELS = {"same": 64, "different": 32}
CANDIDATES = ("hidden", "bag", "pair")


def restrict(tokens: Words) -> Words:
    """Recreate the alignment writer's independent position exclusions in each row."""
    blocked = {w.casefold() for w in tokens[:4]}
    return tuple(
        w.casefold()
        if w.isalpha() and w.islower() and w.casefold() not in blocked
        else MASK
        for w in tokens[:WIDTH]
    )


def offsets(row: Words) -> dict[str, list[int]]:
    """Record each position separately, retaining the original gaps."""
    out: dict[str, list[int]] = {}
    for i, w in enumerate(row):
        if w != MASK:
            out.setdefault(w, []).append(i)
    return out


class Match(NamedTuple):
    """Count admitted spellings once per shared displacement."""

    types: int
    written: int
    reversed_order: int


def geometry(a: Words, b: Words) -> Match:
    """Compare a signed shift and reflection with the same shared spellings."""
    x, y = offsets(a), offsets(b)
    shared = x.keys() & y.keys()
    signed: Counter[int] = Counter()
    reflected: Counter[int] = Counter()
    for w in shared:
        signed.update({i - j for i in x[w] for j in y[w]})
        reflected.update({i + j for i in x[w] for j in y[w]})
    return Match(
        len(shared), max(signed.values(), default=0), max(reflected.values(), default=0)
    )


class Pair(NamedTuple):
    """One query and three different answers, before the two independent views."""

    who: Key
    proposals: dict[str, Key]
    tied: bool
    query: Words
    answers: dict[str, Words]

    def trial(self, view: str) -> Trial:
        """Give the reader only two pieces of text."""
        if view not in {"visible", "hidden"}:
            raise ValueError(view)

        def show(tokens: Words) -> str:
            if view == "visible":
                return display(tokens[:WIDTH])
            return display(restrict(tokens))

        options: dict[str, Display | None] = {
            m: (show(self.query), show(a)) for m, a in self.answers.items()
        }
        return Trial(self.who, self.who.cohort, options)

    def displays(self, view: str) -> list[str]:
        """Check repeated questions and options in the chosen view."""
        shown = [v for v in self.trial(view).alternatives.values() if v is not None]
        return [shown[0][0], *(v[1] for v in shown)]

    def check(self) -> bool:
        """Require sufficiently many retained tokens and distinct alternatives."""
        for v in (self.query, *self.answers.values()):
            if sum(w != MASK for w in restrict(v)) < 4:
                return False
        return all(
            len(set(self.displays(view)[1:])) == 3 for view in ("visible", "hidden")
        )

    def overlap(self) -> dict[str, Match]:
        """Measure order and type counts independently of the upstream scores."""
        query = restrict(self.query)
        return {
            name: geometry(query, restrict(words))
            for name, words in self.answers.items()
        }


def resolve(c: Corpus, q: Key, first: Pick, second: Pick) -> Pair | None:
    """Keep only two different misses, while retaining both underlying ties."""
    a, b = first.answer, second.answer
    if not a or not b or len({q, a, b}) < 3 or not c.eligible(q):
        return None
    targets = {"hidden": a, "bag": b, "pair": q}
    query = c.read(q, "simple")
    answers = {m: c.read(who, "en") for m, who in targets.items()}
    pair = Pair(q, targets, first.ties != 1 or second.ties != 1, query, answers)
    return pair if pair.check() else None


def sample(part: str) -> list[Pair]:
    """Take the first shuffled eligible disjoint queries in each title cohort."""
    hidden = choices(part, "hidden")
    bag = choices(part, "bag")
    if hidden.keys() != bag.keys():
        raise ValueError("Query sets differ")
    claimed: set[Key] = set()
    material: set[str] = set()
    selected: list[Pair] = []
    counts = Counter[str]()
    with Corpus(part) as c:
        for title in COHORTS:
            queries = sorted(
                (q for q in hidden if q.cohort == title),
                key=lambda q: rank("relation", q.code()),
            )
            for q in queries:
                counts[title + ".queries"] += 1
                pair = resolve(c, q, hidden[q], bag[q])
                if not pair:
                    continue
                counts[title + ".eligible"] += 1
                if counts[title + ".chosen"] >= LEVELS[title] or not claimed.isdisjoint(
                    pair.proposals.values()
                ):
                    continue
                views = set(pair.displays("hidden") + pair.displays("visible"))
                if not material.isdisjoint(views):
                    continue
                selected.append(pair)
                claimed.update(pair.proposals.values())
                material.update(views)
                counts[title + ".chosen"] += 1
    print("Alignment", dict(counts))
    return selected
