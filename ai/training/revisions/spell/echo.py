"""At an unmarked word boundary, decide if an earlier difference can recur."""

from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.spell.columns import parse, rule_values
from ai.training.revisions.spell.prefix import Cursor

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path

    from ai.training.revisions.spell.catalog import Table
    from ai.training.revisions.spell.prefix import Motion
    from ai.training.revisions.spell.spelling import Rule


def order(m: Motion) -> tuple[bool, int, int, int, int]:
    """Place whole returns first, then closer agreements and finally recent changes."""
    return m.same, m.letters + m.words, m.letters, m.prior.observed, -m.at


class Group(NamedTuple):
    """Count agreements at either scale or both. Minus one omits a scale."""

    rule: Rule
    same: bool
    letters: int
    words: int


class Tally(NamedTuple):
    """Keep the whole denominator, even when neither spelling fits."""

    yes: int
    copy: int
    neither: int

    @property
    def transfer(self) -> bool:
        """Require three pages and a strict majority."""
        return self.yes >= 3 and self.yes > self.copy + self.neither


def groups(m: Motion) -> Iterable[Group]:
    """Keep movement of a new spelling separate throughout."""
    r = m.prior.rule
    return (
        Group(r, m.same, -1, -1),
        Group(r, m.same, m.letters, -1),
        Group(r, m.same, -1, m.words),
        Group(r, m.same, m.letters, m.words),
        # Distinguish the mirror comparison by the range 3 to 5.
        Group(r, m.same, m.letters, m.mirror + 3),
    )


def marks(a: str, b: str) -> Iterable[tuple[Motion, int]]:
    """Inspect a training continuation after fixing a candidate, including before End."""
    old = tuple(a.split())
    c = Cursor(old)
    for token in (*b.split(), ""):
        if c.history and (motions := c.moves()):
            m = max(motions, key=order)
            score = (
                0
                if token == m.y.partition(" ")[0]
                else 1
                if token == old[c.site.pos]
                else 2
            )
            yield m, score
        if token:
            c.append(token)


def observe(folder: Path) -> None:
    """Give one vote per page to each type of placement."""
    totals: dict[Group, list[int]] = {}
    seen: set[Group] = set()
    prior = ""
    with (folder / "openings.tsv").open(encoding="utf-8") as src:
        for row in src:
            page, _, _, _, a, b = row.rstrip("\n").split("\t")
            if page != prior:
                prior = page
                seen.clear()
            for m, score in marks(a, b):
                for k in groups(m):
                    if k not in seen:
                        totals.setdefault(k, [0, 0, 0])[score] += 1
                        seen.add(k)
    with (folder / "echo.tsv").open("w", encoding="utf-8") as out:
        for k, n in sorted(totals.items()):
            print(
                *rule_values(k.rule),
                int(k.same),
                k.letters,
                k.words,
                *n,
                sep="\t",
                file=out,
            )


NAMES = ("operation", "letters", "words", "joint", "mirror")
EXTRA = ("loose", "whole", "frequent", "literal", "strict")
EMPTY = Tally(0, 0, 0)


class Echo:
    """Read just the counts that can justify a transfer."""

    def __init__(self, folder: Path) -> None:
        """Load a single table for all controls."""
        self.ballots: dict[Group, Tally] = {}
        with (folder / "echo.tsv").open(encoding="utf-8") as src:
            for row in src:
                values = row.rstrip("\n").split("\t")
                same, letters, words, yes, copy, other = map(int, values[6:])
                self.ballots[Group(parse(values[:6]), bool(same), letters, words)] = (
                    Tally(yes, copy, other)
                )

    def vote(self, m: Motion) -> dict[str, Tally]:
        """Keep all evidence when the query is unrepresented."""
        return {
            k: self.ballots.get(g, EMPTY) for k, g in zip(NAMES, groups(m), strict=True)
        }


def proposals(
    m: Motion, registry: Echo, vocab: Table, literal: Table
) -> dict[str, bool]:
    """Test several independent reasons to make precisely the same change."""
    votes = {k: v.transfer for k, v in registry.vote(m).items()}
    x, y = m.x.partition(" ")[0], m.y.partition(" ")[0]
    votes.update(
        loose=True,
        whole=m.same,
        frequent=vocab.frequency(y) > vocab.frequency(x),
        literal=literal.frequency(m.x + "\t" + m.y) >= 3,
        strict=m.letters + m.words >= 5,
    )
    return votes
