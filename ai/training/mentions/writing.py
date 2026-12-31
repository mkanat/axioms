"""Measure how completing a Collection affects writing beyond its visible words."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.mentions.edges import (
    Observed,
    labelled,
    omitted,
    rows,
    table,
)
from ai.training.mentions.prepare import OUT, PROSE, WIDTH

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.mentions.edges import Label

HORIZON = 6
BALLOTS = ("Lead", "Initial", "Caps", "Pooled", "Rotated", "Multi", "ShiftedMulti")
WRITERS = ("Direct", "Whole", "Words", *BALLOTS)
ENDINGS = ("Stop", "One", "Direct", "Whole", *BALLOTS)
SITE = 12
CAST = 2 + 5 * len(BALLOTS)
type Tokens = tuple[int, ...]


def agreement(guess: Tokens, future: Tokens) -> int:
    """Measure the matching prefix through the first paragraph End, if reached."""
    for i, (x, y) in enumerate(zip(guess, future, strict=False)):
        if x != y:
            return i
        if not x:
            return i + 1
    return min(len(guess), len(future))


def remaining(tokens: Tokens) -> int:
    """Count real tokens before the first paragraph End."""
    return tokens.index(0) if 0 in tokens else len(tokens)


class Attempt(NamedTuple):
    """Post-prediction record of how far each continuation matched."""

    real: int
    wrote: bool
    extra: int
    hits: Tokens


class Writer(Observed):
    """Reconstruct chosen continuations from the fixed training witnesses."""

    def __init__(self, out: Path) -> None:
        """Open the suffix requests and the decisions sealed for each position."""
        super().__init__(out)
        self.requests = table(out / "requests")
        self.pools = table(out / "pools")
        self.sites = table(out / "sites")
        self.cast = table(out / "cast")
        if len(self.cast) != CAST * len(self.text):
            raise ValueError("Incomplete writing")

    def next_at(self, witness: int) -> Tokens:
        """Return seven training Masses, padded on the right with End."""
        i = SITE * witness + 3
        return tuple(self.sites[i : i + WIDTH - 1])

    def attempt(self, p: int) -> Attempt:
        """Observe how far each answer matches from this cut."""
        group = self.requests[4 * p]
        future = tuple(self.text[p + 1 : p + 1 + HORIZON])
        n = remaining(future)
        if not group:
            return Attempt(n, wrote=False, extra=0, hits=(0,) * len(WRITERS))
        start = self.pools[3 * group]
        a = p * CAST
        votes = self.cast[a : a + CAST]
        # Most methods return identical positions. Read each witness only once.
        choices = (votes[0], votes[1], votes[6], *votes[5::5])
        results = {k: agreement(self.next_at(start + k), future) for k in set(choices)}
        return Attempt(
            n, wrote=True, extra=votes[3], hits=tuple(results[k] for k in choices)
        )

    def endings(self, q: Label) -> Iterator[tuple[int, int, bool]]:
        """Compare right distance and the identity of every proposed remaining word."""
        p = q.key + q.anchor
        right = q.actual[1]
        gold = tuple(self.text[p + 1 : p + 1 + right])
        a = p * CAST
        group = self.requests[p * 4]
        yield 0, 0, not right
        if not group:
            for _ in ENDINGS[1:]:
                yield -1, -1, False
            return
        start = self.pools[3 * group]
        direct = start + self.cast[a]
        yield 0, 1, right == 1 and self.next_at(direct)[:1] == gold
        for k in (a, a + 1):
            site = start + self.cast[k]
            bounds = divmod(self.sites[SITE * site + 10], WIDTH)
            yield *bounds, bounds[1] == right and self.next_at(site)[:right] == gold
        yield from self.proposed(p, gold)

    def proposed(self, p: int, gold: Tokens) -> Iterator[tuple[int, int, bool]]:
        """Score all ballots against the same hidden words."""
        group, _, fragment, capitals = self.requests[p * 4 : p * 4 + 4]
        start = self.pools[3 * group]
        a = p * CAST
        right = len(gold)
        for i, name in enumerate(BALLOTS):
            first = a + 2 + i * 5
            site, n, count = self.cast[first : first + 3]
            prefix = (
                capitals if name == "Caps" else 1 if name == "Initial" else fragment
            )
            if name == "Pooled":
                prefix = (
                    self.sites[SITE * (start + site) + 10] // WIDTH + 1 if count else 1
                )
            yield prefix - 1, n, n == right and self.next_at(start + site)[:n] == gold


@dataclass
class Success:
    """Paired gains are measured relative to the next-column vote."""

    one: int = 0
    three: int = 0
    six: int = 0
    through: int = 0
    plus: int = 0
    minus: int = 0
    plus3: int = 0
    minus3: int = 0
    pages: Counter[int] = field(default_factory=Counter)

    def add(self, page: int, n: int, length: int, direct: int) -> None:
        """Include End in the one-token trial. Three and six need real future tokens."""
        self.one += length >= 1
        self.three += length >= 3 and n >= 3
        self.six += length >= 6 and n >= 6
        self.through += length >= min(HORIZON, n + 1)
        delta = int(length >= 1) - int(direct >= 1)
        if delta:
            self.plus += delta > 0
            self.minus += delta < 0
            self.pages[page] += delta
        if n >= 3:
            self.plus3 += direct < 3 <= length
            self.minus3 += length < 3 <= direct

    def report(self, name: str) -> None:
        """Show paired gains and losses by cut and article."""
        print(
            name,
            self.one,
            self.three,
            self.six,
            self.through,
            self.plus,
            self.minus,
            self.plus3,
            self.minus3,
            sum(c > 0 for c in self.pages.values()),
            sum(c < 0 for c in self.pages.values()),
        )


@dataclass
class Span:
    """Joint left and right scores and exact answers at the right edge."""

    left: int = 0
    right: int = 0
    both: int = 0
    full: int = 0
    over: int = 0
    under: int = 0
    extended: int = 0
    right_words: int = 0

    def add(self, q: Label, answer: tuple[int, int, bool]) -> None:
        """Treat complete abstentions as misses."""
        a, b = q.actual
        left, r, exact = answer
        self.left += left == a
        self.right += r == b
        self.both += (left, r) == q.actual
        self.full += exact and left == a
        self.over += r > b
        self.under += 0 <= r < b
        self.extended += r > 0
        self.right_words += exact

    def report(self, name: str) -> None:
        """Print all counts with the same denominator."""
        print(
            name,
            self.left,
            self.right,
            self.both,
            self.right_words,
            self.full,
            self.over,
            self.under,
            self.extended,
        )


@dataclass
class Totals:
    """Keep every eligible prompt in the denominator including abstentions."""

    cuts: int = 0
    pages: set[int] = field(default_factory=set)
    available: int = 0
    three: int = 0
    six: int = 0
    extended: int = 0
    hits: list[Success] = field(default_factory=lambda: [Success() for _ in WRITERS])
    ends: list[Span] = field(default_factory=lambda: [Span() for _ in ENDINGS])

    def add(self, page: int, a: Attempt) -> None:
        """Record literal continuations from a common prefix."""
        self.cuts += 1
        self.pages.add(page)
        self.available += a.wrote
        self.three += a.real >= 3
        self.six += a.real >= 6
        self.extended += a.extra > 0
        for s, n in zip(self.hits, a.hits, strict=True):
            s.add(page, a.real, n, a.hits[0])

    def report(self, name: str, *, with_edges: bool) -> None:
        """Show raw denominators and margins for one group."""
        print(
            name,
            self.cuts,
            len(self.pages),
            self.available,
            self.three,
            self.six,
            self.extended,
        )
        for method, s in zip(WRITERS, self.hits, strict=True):
            s.report(method)
        if with_edges:
            for method, e in zip(ENDINGS, self.ends, strict=True):
                e.report("R_" + method)


def prompts(q: Label, obs: Writer) -> Iterator[tuple[Label, list[str]]]:
    """Find the prompts beginning or ending a link after writing."""
    groups = ["random"]
    if min(q.actual) > 0:
        groups.append("interior")
    if q.stop - q.start > 1:
        groups.append("random_multi")
        pos = 4 * (q.key + q.anchor)
        if obs.requests[pos]:
            aligned = obs.requests[pos + 2] == q.actual[0] + 1
            groups.append("left_correct" if aligned else "left_missed")
    if obs.cast[CAST * (q.key + q.anchor) + 3]:
        groups.append("random_extended")
    yield q, groups
    if q.source[q.stop - 1].isalpha():
        yield q._replace(anchor=q.stop - 1), ["last"]
    if not q.source[q.start].isalpha():
        return
    first = q._replace(anchor=q.start)
    if q.stop - q.start == 1:
        yield first, ["first", "first_single"]
        return
    groups = ["first", "first_multi", "first_" + obs.classify(q)]
    if all(w.islower() for w in q.phrase):
        groups.append("first_lower")
    if not (q.repeated or obs.reused(first)):
        groups.append("first_clear")
    if obs.cast[CAST * (q.key + q.start) + 3]:
        groups.append("first_extended")
    yield first, groups


def unlabelled(split: str, obs: Writer, repeated: set[int]) -> dict[str, Totals]:
    """Score the full prose before looking up links."""
    prose: dict[str, Totals] = defaultdict(Totals)
    pages = (PROSE / f"{split}.ids").read_text(encoding="utf-8").splitlines()
    for k, i, text in rows(split):
        page = int(pages[i])
        for j, w in enumerate(text):
            if not w.isalpha():
                continue
            a = obs.attempt(k + j)
            prose["all"].add(page, a)
            if j + 1 < len(text) and text[j + 1].isalpha():
                prose["word_next"].add(page, a)
            if not obs.count(k + j, 1):
                prose["unseen_anchor"].add(page, a)
            if i not in repeated and (j < WIDTH or not obs.count(k + j, WIDTH + 1)):
                prose["fresh_prefix"].add(page, a)
            if a.extra:
                prose["extended"].add(page, a)
    return prose


def score(split: str) -> None:
    """Read sealed outputs. Any division using the future is diagnostic only."""
    obs = Writer(OUT / split)
    repeated = omitted(split)
    prose = unlabelled(split, obs, repeated)
    links: dict[str, Totals] = defaultdict(Totals)
    for item in labelled(split, repeated):
        for q, groups in prompts(item, obs):
            p = q.key + q.anchor
            a = obs.attempt(p)
            bounds = list(obs.endings(q))
            for name in groups:
                c = links[name]
                c.add(q.page, a)
                for s, answer in zip(c.ends, bounds, strict=True):
                    s.add(q, answer)
    print("group cuts pages wrote n3 n6 lead_extended")
    print("method 1 3 6 through gains losses gains3 losses3 pages_up pages_down")
    print("R_method left right both exact_right exact_both over under extended")
    for k, v in prose.items():
        v.report(k, with_edges=False)
    for k, v in links.items():
        v.report(k, with_edges=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    score(parser.parse_args().split)
