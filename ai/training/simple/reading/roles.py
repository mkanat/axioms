"""Learn signed word positions around two numbers, then try alignment without them."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from itertools import product
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.reading.corpus import fold, path, rank, rows
from ai.training.simple.reading.number import number

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.simple.reading.corpus import Key, Words

REACH = 6
type Term = tuple[int, str]
type Context = tuple[Term, ...]
type Pair = tuple[Context, Context]
type Correspondence = tuple[Term, Term]
type Matrix = tuple[int, int, int, int]


def context(words: Words, k: int, *, prefix: bool) -> Context:
    """Keep gaps even when an identifying Mass is withheld."""
    stop = k if prefix else min(len(words), k + REACH + 1)
    return tuple(
        (i - k, words[i])
        for i in range(max(0, k - REACH), stop)
        if i != k and not any(c.isdigit() for c in words[i])
    )


class Article(NamedTuple):
    """Keep the source and target observations in their own order."""

    who: Key
    prompts: Pair
    sources: Pair
    crossed: int
    origins: Matrix


def single(words: Words) -> dict[str, int]:
    """Find four-digit strings that occur once in this particular opening."""
    counts = Counter(x for x in words if number(x))
    return {x: i for i, x in enumerate(words) if counts[x] == 1}


def example(key: Key, ordinary: Words, simple: Words) -> Article | None:
    """Take two shared origins, shuffled by article and ordinary source position."""
    source = single(ordinary)
    target = single(simple)
    shared = [(j, target[x]) for x, j in source.items() if x in target]
    if len(shared) < 2:
        return None
    first, second = sorted(shared, key=lambda jk: rank("training", key.code(), jk[0]))[
        :2
    ]
    (a, p), (b, q) = sorted((first, second))
    i, j = sorted((p, q))
    prompts = (context(simple, i, prefix=True), context(simple, j, prefix=True))
    sources = (context(ordinary, a, prefix=False), context(ordinary, b, prefix=False))
    return Article(key, prompts, sources, int(p > q), (i, j, a, b))


def train() -> tuple[list[Article], list[Article]]:
    """Separate observed A from B with values withheld during placement decisions."""
    observed = []
    hidden = []
    with path("train", "same", "clean").open(encoding="utf-8") as f:
        clean = {int(line) for line in f}
    for key, ordinary, simple in rows("train"):
        if key.row not in clean:
            continue
        ex = example(key, fold(ordinary), fold(simple))
        if ex:
            group = int(rank("half", key.code()), 16) % 2
            (observed if group == 0 else hidden).append(ex)
    return observed, hidden


class Hits(NamedTuple):
    """Ask about each target position, each source position and all their pairings."""

    forward: int
    back: int
    pairs: int

    @property
    def total(self) -> int:
        """Give each supported position a turn from each side."""
        return self.forward + self.back


def coverage(matches: list[Correspondence]) -> Hits:
    """Retain position identity even where the same spelling occupies two places."""
    return Hits(
        len({a for a, _ in matches}), len({b for _, b in matches}), len(matches)
    )


@dataclass(slots=True)
class Inventory:
    """Each count gives the number of articles with a corresponding observation."""

    signed: Counter[Correspondence] = field(default_factory=Counter)
    any_position: Counter[tuple[str, str]] = field(default_factory=Counter)

    def add(self, article: Article, cross: int) -> None:
        """Change only the pairings. Keep all observations on both sides fixed."""
        observations = {
            edge
            for i in range(2)
            for edge in product(article.prompts[i], article.sources[cross ^ i])
        }
        self.signed.update(observations)
        self.any_position.update({(a[1], b[1]) for a, b in observations})

    def count(self, a: Context, b: Context) -> Hits:
        """Answer only from positions seen in at least two other articles."""
        return coverage([pair for pair in product(a, b) if self.signed[pair] >= 2])

    def variants(self, a: Context, b: Context) -> dict[str, int]:
        """Keep the supported witnesses fixed while changing the test on them."""
        exact = [pair for pair in product(a, b) if self.signed[pair]]
        repeated = [pair for pair in exact if self.signed[pair] >= 2]
        primary = coverage(repeated)
        common = coverage([pair for pair in repeated if pair[0][1] == pair[1][1]])
        changed = coverage([pair for pair in repeated if pair[0][1] != pair[1][1]])
        letters = coverage(
            [pair for pair in repeated if pair[0][1].isalpha() and pair[1][1].isalpha()]
        )
        anywhere = coverage(
            [(x, y) for x, y in product(a, b) if self.any_position[(x[1], y[1])] >= 2]
        )
        return {
            "both": primary.total,
            "forward": primary.forward,
            "back": primary.back,
            "pairs": primary.pairs,
            "one_article": coverage(exact).total,
            "equal_mass": common.total,
            "changed_mass": changed.total,
            "letters": letters.total,
            "anywhere": anywhere.total,
        }


def matrix(obs: Inventory, a: Pair, b: Pair) -> Matrix:
    """Compute all four possibilities with no number spellings."""
    return (
        obs.count(a[0], b[0]).total,
        obs.count(a[0], b[1]).total,
        obs.count(a[1], b[0]).total,
        obs.count(a[1], b[1]).total,
    )


def reciprocal(values: Matrix) -> int | None:
    """Demand that either pairing is preferred strictly by all four origins."""
    a, b, c, d = values
    if min(a, d) > max(b, c):
        return 0
    if min(b, c) > max(a, d):
        return 1
    return None


def direct(known: list[Article], rule: str) -> Inventory:
    """Observe each article using the same role pairing procedure."""
    out = Inventory()
    for article in known:
        cross = {
            "actual": article.crossed,
            "crossed": 1 - article.crossed,
            "ordinal": 0,
        }[rule]
        out.add(article, cross)
    return out


class Second(NamedTuple):
    """Mark the articles admitted through reciprocal evidence, keeping truth separate."""

    known: list[Article]
    masked: list[Article]
    resolved: dict[Key, int]

    def inventory(self, method: str) -> Inventory:
        """Revisit the identical B pages for each conditional comparison."""
        if method in {"actual", "ordinal", "crossed"}:
            return direct(self.known, method)
        data = direct(self.known, "actual")
        for q in self.masked:
            if method == "all_correct":
                data.add(q, q.crossed)
            elif q.who in self.resolved:
                vote = self.resolved[q.who]
                cross = {
                    "second": vote,
                    "opposite": 1 - vote,
                    "by_order": 0,
                    "revealed": q.crossed,
                }[method]
                data.add(q, cross)
        return data

    def counts(self) -> Iterator[tuple[str, int, int, int, int]]:
        """Retain the dependence of agreement on the actual ordering."""
        for n, articles in (("observed", self.known), ("withheld", self.masked)):
            for k in (0, 1):
                group = [q for q in articles if q.crossed == k]
                chosen = [q for q in group if q.who in self.resolved]
                yield (
                    n,
                    k,
                    len(group),
                    len(chosen),
                    sum(self.resolved[q.who] == k for q in chosen),
                )


def admit(known: list[Article], masked: list[Article]) -> Second:
    """Promote only reciprocal alignments made without seeing the values on B."""
    if not {a.who for a in known}.isdisjoint(q.who for q in masked):
        raise ValueError("Role inventory and query overlap")
    cells = direct(known, "actual")
    resolved: dict[Key, int] = {}
    for q in masked:
        vote = reciprocal(matrix(cells, q.prompts, q.sources))
        if vote is not None:
            resolved[q.who] = vote
    return Second(known, masked, resolved)
