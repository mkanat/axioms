"""Check the full joined phrases, including a direct wider-interval control."""

from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.mobility.answers import articles, contains, correct
from ai.training.simple.mobility.positions import FILES, Entry, addresses, entries
from ai.training.simple.mobility.touching import offers
from ai.training.simple.mobility.train import HOME, OUT, paired

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

    from ai.training.simple.mobility.answers import Article
    from ai.training.simple.mobility.touching import Joint
    from ai.training.simple.mobility.train import Paired, Row

type Frame = tuple[str, str]


@dataclass
class History:
    """Article support for the full combined phrases under a wider direct observation."""

    source: int = 0
    target: int = 0
    joint: int = 0
    unique: int = 0
    direct: int = 0
    diverse: bool = False
    first: Frame | None = None

    def observe(self, neighbors: Frame) -> None:
        """Count a new literal observation once and check simultaneous diversity."""
        self.direct += 1
        if self.first is None:
            self.first = neighbors
        self.diverse |= neighbors != self.first

    @property
    def published(self) -> bool:
        """Use the original publication count and exact neighbor variation requirement."""
        return self.direct >= 3 and self.diverse


@dataclass
class Node:
    """Look for just the requested contiguous Masses in one pass."""

    branches: dict[str, Node] = field(default_factory=dict)
    phrase: Row | None = None

    def register(self, phrase: Row) -> None:
        """Keep all full Collections even when one is the beginning of another."""
        node = self
        for token in phrase:
            if token not in node.branches:
                node.branches[token] = Node()
            node = node.branches[token]
        node.phrase = phrase

    def positions(self, row: Row) -> dict[Row, int]:
        """Return a unique position or minus one for multiple occurrences."""
        seen: dict[Row, int] = {}
        for i, word in enumerate(row):
            node = self.branches.get(word)
            j = i + 1
            while node is not None:
                if node.phrase is not None:
                    key = node.phrase
                    seen[key] = -1 if key in seen else i
                if j >= len(row):
                    break
                node = node.branches.get(row[j])
                j += 1
        return seen


def outside(row: Row, i: int, w: int) -> Frame:
    """Read one ordinary or boundary token immediately beyond either edge."""
    return (row[i - 1] if i else "<start>", row[i + w] if i + w < len(row) else "<end>")


def census(requested: set[Paired], training: Iterable[Paired]) -> dict[Paired, History]:
    """Test direct co-occurrence and publication at the entire new interval width."""
    left: defaultdict[Row, list[Row]] = defaultdict(list)
    node = Node()
    history = {pair: History() for pair in requested}
    counts: defaultdict[Row, int] = defaultdict(int)
    for x, y in requested:
        left[x].append(y)
        node.register(x)
        node.register(y)
    for a, b in training:
        first = node.positions(a)
        second = node.positions(b)
        for phrase in second:
            counts[phrase] += 1
        for x, i in first.items():
            for y in left.get(x, ()):
                info = history[(x, y)]
                info.source += 1
                if y not in second:
                    continue
                info.joint += 1
                j = second[y]
                if i < 0 or j < 0 or y in first or x in second:
                    continue
                info.unique += 1
                frame = outside(a, i, len(x))
                if frame == outside(b, j, len(y)):
                    info.observe(frame)
    for (_, y), info in history.items():
        info.target = counts[y]
    return history


class Answer(NamedTuple):
    """Agreement across the whole new interval and successively wider contexts."""

    present: bool
    adjacent: bool
    wide: bool
    entire: bool


def judge(article: Article, v: Joint, e: Entry) -> dict[str, Answer]:
    """Keep exactly the same start and stop positions across four alternative writings."""
    a = v.adjacent
    start = a.start(v.i)
    variants = v.alternatives(e)
    ordinary = article.ordinary
    whole = Entry(variants["neither"], variants["both"], e.round, e.support)
    end = start + len(whole.x)
    if ordinary[start:end] != whole.x or contains(ordinary, whole.y):
        raise ValueError("Invalid joint placement")
    return {
        label: Answer(
            contains(article.simple, change),
            correct(article, start, whole, change),
            correct(article, start, whole, change, 3),
            ordinary[:start] + change + ordinary[end:] == article.simple,
        )
        for label, change in variants.items()
    }


def samples(v: Joint, e: Entry, observed: History, article: Article) -> Iterator[str]:
    """Keep the memorization controls and round-specific evidence distinct."""
    yield "all"
    yield f"round-{e.round}"
    if article.clean:
        yield "clean"
    if v.support >= 2:
        yield "multiple"
    if not observed.published:
        yield "no-direct-publication"
    if not observed.direct:
        yield "no-literal"
    if not observed.joint:
        yield "never-paired"
    if not observed.target:
        yield "never-in-simple"
    if not observed.source:
        yield "never-in-ordinary"
    if v.rival:
        yield "stand-alone"
        if v.rival != v.adjacent.t:
            yield "conflict"


class Totals:
    """Keep correlated exposures and article coverage visible together."""

    def __init__(self) -> None:
        """Begin without any observed placements."""
        self.pages: set[int] = set()
        self.intervals: set[tuple[int, int, Row, Row]] = set()
        self.actions: set[Paired] = set()
        self.pairs: list[tuple[Answer, Answer]] = []

    def add(self, v: Joint, e: Entry, proposed: Answer, alternative: Answer) -> None:
        """Count this placement as well as the number of distinct article uses."""
        self.pages.add(v.row)
        a = v.adjacent
        x, y = a.join(e.x, a.s), a.join(e.y, a.t)
        self.intervals.add((v.row, a.start(v.i), x, y))
        self.actions.add((x, y))
        self.pairs.append((proposed, alternative))

    def summarize(self) -> Iterator[int]:
        """Report raw paired wins and losses at every tested radius."""
        yield len(self.pages)
        yield len(self.intervals)
        yield len(self.actions)
        yield len(self.pairs)
        for i in range(len(Answer._fields)):
            yield sum(u[i] for u, _ in self.pairs)
            yield sum(v[i] for _, v in self.pairs)
            yield sum(u[i] and not v[i] for u, v in self.pairs)
            yield sum(v[i] and not u[i] for u, v in self.pairs)


type Cells = defaultdict[tuple[str, str, str, str], Totals]


def summarize(cells: Cells, folder: Path) -> None:
    """Give the counts in machine-readable order."""
    with (folder / "scores.tsv").open("w", encoding="utf-8") as f:
        print(
            "writers",
            "group",
            "scope",
            "opponent",
            "pages",
            "intervals",
            "actions",
            "trials",
            *(
                f"{key}_{who}"
                for key in Answer._fields
                for who in ("joint", "other", "wins", "losses")
            ),
            sep="\t",
            file=f,
        )
        for bucket, totals in sorted(cells.items()):
            print(*bucket, *totals.summarize(), sep="\t", file=f)


def include(
    cells: Cells,
    v: Joint,
    e: Entry,
    h: History,
    article: Article,
) -> dict[str, Answer]:
    """Compare alternatives only on positions selected by the same rule."""
    results = judge(article, v, e)
    for group in ["accepted", "chosen"] if v.chosen else ["accepted"]:
        for scope in samples(v, e, h, article):
            for opponent, reply in results.items():
                if opponent != "both":
                    cells[(v.kind, group, scope, opponent)].add(
                        v, e, results["both"], reply
                    )
    return results


def evaluate(split: str, *, different: bool) -> None:
    """Revisit full training introductions and only then read the withheld second account."""
    _, ledger = addresses(split, different=different)
    folder = ledger.with_suffix(".touching")
    if not (folder / "written.sha256").exists():
        raise ValueError("Required joint action file absent")
    questions = list(offers(folder / "joints.tsv"))
    dictionary = entries(OUT / "exchanges.tsv")
    requested = set()
    for v in questions:
        possibilities = v.alternatives(dictionary[v.k])
        requested.add((possibilities["neither"], possibilities["both"]))
    training = census(requested, paired(HOME, "paired"))
    rows = articles(split, different=different)
    cells: Cells = defaultdict(Totals)
    with (folder / "answers.tsv").open("w", encoding="utf-8") as out:
        print(
            "question",
            "ordinary",
            "simple",
            "joint",
            "unique",
            "direct",
            "diverse",
            "published",
            "change",
            *Answer._fields,
            sep="\t",
            file=out,
        )
        for i, v in enumerate(questions):
            a = rows[v.row]
            e = dictionary[v.k]
            alternatives = v.alternatives(e)
            h = training[(alternatives["neither"], alternatives["both"])]
            results = include(cells, v, e, h, a)
            for name, answer in results.items():
                print(
                    i,
                    h.source,
                    h.target,
                    h.joint,
                    h.unique,
                    h.direct,
                    int(h.diverse),
                    int(h.published),
                    name,
                    *map(int, answer),
                    sep="\t",
                    file=out,
                )
    summarize(cells, folder)
    print(folder, len(questions), "paired changes", len(requested), "phrases")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=FILES)
    parser.add_argument("--different", action="store_true")
    args = parser.parse_args()
    evaluate(args.split, different=args.different)
