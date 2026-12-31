"""Match two substitutions while preserving both occupants and their outside positions."""

from __future__ import annotations

import argparse
from collections import defaultdict
from hashlib import sha256
from itertools import combinations, product
from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.meaning.positions import DISTINCT, spelling, windows
from ai.training.revisions.meaning.requests import paths

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.revisions.meaning.positions import Window


def shape(term: str) -> str:
    """Match both the number of words and the case of each word."""

    def label(w: str) -> str:
        if w.islower():
            return "l"
        if w.isupper():
            return "u"
        if w.istitle():
            return "t"
        return "?"

    return "".join(map(label, term.split()))


class Change(NamedTuple):
    """One observed substitution used for assignment questions."""

    index: int
    page: int
    x: str
    y: str


class Assignment(NamedTuple):
    """Two old and two new words in otherwise compatible positions."""

    a: Change
    b: Change

    @property
    def terms(self) -> tuple[str, str, str, str]:
        """Use each spelling exactly once in either assignment."""
        return self.a.x, self.b.x, self.a.y, self.b.y

    def code(self, purpose: str) -> bytes:
        """Draw pairings and the displayed assignment by different fixed orders."""
        return sha256(f"{purpose}/{self.a.index}/{self.b.index}".encode()).digest()

    def valid(self, *, strict: bool) -> bool:
        """Require two pages, four terms, and eligible exchanges in both orders."""
        if self.a.page == self.b.page or len(set(self.terms)) != 4:
            return False
        flag = DISTINCT if strict else 1
        return bool(spelling(self.a.x, self.b.y) & spelling(self.b.x, self.a.y) & flag)


def paired(rows: list[Window], *, strict: bool, full: bool) -> list[Assignment]:
    """Group by left and right Masses and the shapes of both occupants."""
    groups: dict[tuple[str, ...], list[Change]] = defaultdict(list)
    for i, r in enumerate(rows):
        if strict and not r.flags & DISTINCT:
            continue
        old, new = shape(r.x), shape(r.y)
        if "?" in old + new:
            continue
        around = r.frames if full else (r.l1, r.r1)
        k = (*around, old, new)
        groups[k].append(Change(i, r.page, r.x.casefold(), r.y.casefold()))
    out = []
    for samples in groups.values():
        for a, b in combinations(samples, 2):
            exchange = Assignment(a, b)
            if exchange.valid(strict=strict):
                out.append(exchange)
    return sorted(out, key=lambda pair: pair.code("order"))


def panel(pairs: list[Assignment], *, unique: bool) -> Iterator[Assignment]:
    """Keep each article at most once and optionally also every spelling."""
    used_pages: set[int] = set()
    used_words: set[str] = set()
    for a in pairs:
        pages = (a.a.page, a.b.page)
        if used_pages.isdisjoint(pages) and (
            not unique or used_words.isdisjoint(a.terms)
        ):
            used_pages.update(pages)
            used_words.update(a.terms)
            yield a


def balanced(q: Assignment) -> bool:
    """Require equal letter-position and length support in both directions."""
    x, y, a, b = (t.replace(" ", "") for t in q.terms)

    def matches(u: str, v: str) -> int:
        size = min(len(u), len(v))
        return sum(int(u[i] == v[i]) + int(u[-1 - i] == v[-1 - i]) for i in range(size))

    def length(u: str, v: str) -> int:
        return abs(len(u) - len(v))

    return all(f(x, a) + f(y, b) == f(x, b) + f(y, a) for f in (matches, length))


def questions(rows: list[Window]) -> Iterator[tuple[str, list[Assignment]]]:
    """Draw the most tightly matched position and spelling questions separately."""
    for strict, full in product((True, False), (False, True)):
        pairs = paired(rows, strict=strict, full=full)
        name = ("strict" if strict else "broad") + ("_four" if full else "_two")
        yield name, pairs
        if strict and not full:
            yield name + "_balanced", [q for q in pairs if balanced(q)]


def prepare(folder: Path) -> None:
    """Hide the observed pairing and keep all article fields outside the query."""
    rows = [w for w in windows(folder) if w.flags]
    with (
        (folder / "assignments").open("w", encoding="utf-8") as requests,
        (folder / "solutions").open("w", encoding="ascii") as answers,
    ):
        for name, pairs in questions(rows):
            for unique in (False, True):
                group = name + ("_unique" if unique else "")
                n = 0
                for a in panel(pairs, unique=unique):
                    x, y, u, v = a.terms
                    flip = a.code("assignment")[0] % 2
                    if flip:
                        u, v = v, u
                    print(x, y, u, v, sep="\t", file=requests)
                    print(group, a.a.index, a.b.index, flip, file=answers)
                    n += 1
                print(group, len(pairs), n)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("pilot", "dev", "test"))
    prepare(paths(parser.parse_args().split)[0])
