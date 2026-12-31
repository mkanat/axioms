"""Settle tied placements locally and transfer one more change by its neighbors."""

from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

from ai.training.parallel.articles.choices import frame, options, prior
from ai.training.parallel.articles.origins import LIMIT, SUFFIX
from ai.training.parallel.articles.propose import assemble, parts, slots

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.corpus.articles.lookup import Articles
    from ai.training.parallel.align import Row
    from ai.training.parallel.articles.choices import Frame
    from ai.training.parallel.articles.gaps import Change, Seed
    from ai.training.parallel.articles.placements import Summary, Table
    from ai.training.parallel.articles.positions import Cells

LOCAL = ("projected", "unmoved", "reverse")
SECOND = ("frequent", "majority", "mutual", "two", "sole")


def choose(f: Frame, terms: tuple[Row, ...], blocked: Row, table: Cells) -> Row:
    """Rank by jointly witnessed placements, then by one-sided placements."""

    def rank(y: Row) -> tuple[int, int]:
        counts = f.measure(y, blocked, table)
        return sum(counts[2:]), sum(counts[:2])

    return max(terms, key=rank)


def local(seed: Seed, table: Cells) -> dict[str, Row]:
    """Keep other proposed positions fixed, varying one interval at a time."""
    q = seed.q
    locs = slots(q)
    base = prior(locs)
    unchanged = tuple(s.source() for s in locs)
    if assemble(q, locs, base) != seed.answer:
        return dict.fromkeys(LOCAL, seed.answer)
    proposed = {name: list(base) for name in LOCAL}
    for i, s in enumerate(locs):
        terms = options(s)
        if len(terms) < 2:
            continue
        before = frame(q, locs, unchanged, i)
        after = frame(q, locs, base, i)
        for name, f in zip(LOCAL, (after, before, after.reverse()), strict=True):
            proposed[name][i] = choose(f, terms, q.start[-SUFFIX:], table)
    return {k: assemble(q, locs, tuple(v)) for k, v in proposed.items()}


def lexical(row: Row) -> Row:
    """Measure lexical changes on the visible alphabetic positions only."""
    return tuple(w.casefold() for w in row if w.casefold().isalpha())


def contributors(seed: Seed) -> int:
    """Identify up to two necessary, distinct intervals with different new words."""
    q = seed.q
    locs = slots(q)
    base = prior(locs)
    if assemble(q, locs, base) != seed.answer:
        return 0
    pieces = tuple(parts(q, locs, base))
    pairs: set[tuple[Row, str]] = set()
    for i, s in enumerate(locs):
        if len(s.old) != s.width:
            continue
        without = (*base[:i], s.source(), *base[i + 1 :])
        if lexical(assemble(q, locs, without)) == lexical(seed.answer):
            continue
        start = sum(map(len, pieces[: 2 * i + 1]))
        changed = set(lexical(s.new[: max(0, LIMIT - start)])) - set(lexical(q.old))
        for w in changed:
            if any(a != lexical(s.old) and b != w for a, b in pairs):
                return 2
        pairs.update((lexical(s.old), w) for w in changed)
    return int(bool(pairs))


type Group = dict[str, Summary]


class Reading(NamedTuple):
    """Count qualifying pages for the term and term-page pairs for all spellings."""

    term: str
    pages: int
    total: int
    first: tuple[int, int, int]

    @classmethod
    def get(cls, group: Group, term: str, i: int) -> Reading:
        """Retrieve a witness satisfying the same extra positions as the count."""
        x = group.get(term)
        total = sum(v[i] for v in group.values())
        if x is None:
            return cls(term, 0, total, (-1, -1, -1))
        j = 4 + 3 * i
        return cls(term, x[i], total, (x[j], x[j + 1], x[j + 2]))

    def written(self, train: Articles) -> Row:
        """Use the exact spelling of this observation for display."""
        pg, r, j = self.first
        page = train.at(pg)
        words = train.paragraphs(page)[r - page.first].split()
        term = words[j : j + len(self.term.split())]
        if " ".join(term).casefold() != self.term:
            raise ValueError("Incorrect original spelling")
        return tuple(term)


class Move(NamedTuple):
    """A proposed additional change with the evidence for and against it."""

    gap: Change
    level: int
    old: Reading
    new: Reading
    crossed: bool

    def rules(self) -> Iterator[str]:
        """Compare the new origin alone with progressively stronger checks."""
        if self.new.pages < 2:
            return
        yield "frequent"
        if 2 * self.new.pages <= self.new.total:
            return
        yield "majority"
        if self.crossed or 2 * self.old.pages <= self.old.total:
            return
        yield "mutual"
        if self.old.pages < 2:
            return
        yield "two"
        if self.old.pages == self.old.total and self.new.pages == self.new.total:
            yield "sole"

    def rank(self, rule: str) -> tuple[int, int, int, int]:
        """Prefer longer signed frames, breaking ties by their corroboration."""
        other = self.level.bit_count()
        known = self.old.pages if rule not in {"frequent", "majority"} else 0
        return len(self.gap.after.fixed) + other, other, self.new.pages, known


def alternatives(gap: Change, table: Table) -> Iterator[Move]:
    """Require a unique leading spelling at the new origin at this placement."""
    before = table[gap.before.line()]
    after = table[gap.after.line()]
    if before is None or not after:
        return
    z = " ".join(gap.previous).casefold()
    for i in range(4):
        maximum = max(v[i] for v in after.values())
        if maximum < 2:
            continue
        leaders = [w for w, v in after.items() if v[i] == maximum]
        if len(leaders) != 1 or leaders[0] == z:
            continue
        w = leaders[0]
        old = Reading.get(before, z, i)
        new = Reading.get(after, w, i)
        yield Move(gap, i, old, new, w in before or z in after)


def second(
    seed: Seed, table: Table, train: Articles
) -> tuple[dict[str, Row], dict[str, Move]]:
    """Commit at most one further change. Keep the proposal when no rule applies."""
    winners: dict[str, Move] = {}
    for gap in seed.explore():
        for move in alternatives(gap, table):
            for rule in move.rules():
                if rule not in winners or move.rank(rule) > winners[rule].rank(rule):
                    winners[rule] = move
    answers = dict.fromkeys(SECOND, seed.answer)
    if winners:
        full = seed.full()
        restored = {m.new: m.new.written(train) for m in set(winners.values())}
        for rule, m in winners.items():
            answers[rule] = m.gap.place(full, restored[m.new])
    return answers, winners
