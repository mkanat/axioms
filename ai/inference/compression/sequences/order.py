"""Infer a whole family of span preferences from comparisons of the cuts."""

from __future__ import annotations

import json
from argparse import ArgumentParser
from dataclasses import dataclass
from functools import cached_property
from itertools import combinations, pairwise
from pathlib import Path
from types import MappingProxyType
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator


class Span(NamedTuple):
    """A nonempty contiguous span, using zero-based half-open indices."""

    start: int
    stop: int

    def size(self) -> int:
        """Count words, even if some consist of several model tokens."""
        if self.start < 0 or self.stop <= self.start:
            raise ValueError("Expected a nonempty span")
        return self.stop - self.start

    def members(self) -> tuple[int, ...]:
        """Return the individual positions in this span."""
        return tuple(range(self.start, self.stop))

    def text(self, words: list[str]) -> str:
        """Recover the text of this span from the original word sequence."""
        return " ".join(words[self.start : self.stop])


def triples(n: int, size: int) -> Iterator[tuple[Span, Span, Span]]:
    """Anchor on each adjacent pair and compare disjoint words or adjacent pairs."""
    if size not in {1, 2}:
        raise ValueError("Expected alternatives of one or two words")
    for i in range(n - 1):
        candidates = [
            Span(j, j + size)
            for j in range(n - size + 1)
            if j + size <= i or j >= i + 2
        ]
        for y, z in combinations(candidates, 2):
            if y.stop <= z.start:
                yield Span(i, i + 2), y, z


class Step(NamedTuple):
    """A real question with a left (+1), right (-1) or equal (0) answer."""

    span: Span
    answer: int


@dataclass(frozen=True)
class Order:
    """Keep the increasing order of the cuts with ties grouped together."""

    groups: tuple[tuple[int, ...], ...]

    def __post_init__(self) -> None:
        """Require each cut in one contiguous interval to appear once."""
        cuts = sorted(c for group in self.groups for c in group)
        if (
            len(cuts) < 2
            or not all(self.groups)
            or cuts[0] < 0
            or cuts != list(range(cuts[0], cuts[-1] + 1))
        ):
            raise ValueError("Expected consecutive cuts, each listed exactly once")

    @cached_property
    def ranks(self) -> MappingProxyType[int, int]:
        """Assign every cut its position in the weak order."""
        return MappingProxyType(
            {c: i for i, group in enumerate(self.groups) for c in group}
        )

    def answer(self, span: Span) -> int:
        """Recover a preference without a model or numerical probabilities."""
        ranks = self.ranks
        if (
            not span.start < span.stop
            or span.start not in ranks
            or span.stop not in ranks
        ):
            raise ValueError("The span must lie between the two references")
        a, b = ranks[span.start], ranks[span.stop]
        return (b > a) - (b < a)

    def premises(self) -> Iterator[Step]:
        """Read the adjacent links of a shortest description of this order."""
        for a, b in pairwise(c for group in self.groups for c in group):
            span = Span(min(a, b), max(a, b))
            yield Step(span, self.answer(span))

    def proof(self, span: Span) -> list[Step]:
        """Give the subchain of retained answers connecting these two cuts."""
        self.answer(span)
        cuts = [c for group in self.groups for c in group]
        i, j = cuts.index(span.start), cuts.index(span.stop)
        return list(self.premises())[min(i, j) : max(i, j)]


def discover(middle: Span, ask: Callable[[Span], int]) -> tuple[Order, int]:
    """Insert a cut by binary search, querying only valid intervening spans."""
    middle.size()
    groups = [[middle.start]]
    asked = 0
    for cut in range(middle.start + 1, middle.stop + 1):
        lo, hi = 0, len(groups)
        while lo < hi:
            mid = (lo + hi) // 2
            preference = ask(Span(groups[mid][0], cut))
            asked += 1
            if preference == 0:
                groups[mid].append(cut)
                break
            if preference == 1:
                lo = mid + 1
            elif preference == -1:
                hi = mid
            else:
                raise ValueError("Expected a ternary comparison")
        else:
            groups.insert(lo, [cut])
    return Order(tuple(tuple(g) for g in groups)), asked


def show(words: list[str], order: Order, span: Span) -> None:
    """Show a deduction from the saved premise chain."""
    ranks = order.ranks
    left, right = Span(0, min(ranks)), Span(max(ranks), len(words))
    names = {1: left.text(words), -1: right.text(words), 0: "equal"}
    print("Sequence", " ".join(words))
    print("Alternatives", names[1], "vs", names[-1])
    proof = order.proof(span)
    print("Retained judgments used", len(proof))
    for link, step in enumerate(proof, 1):
        print(link, step.span.text(words), "->", names[step.answer])
    print("Answer", span.text(words), "->", names[order.answer(span)])


def main() -> None:
    """Replay the measurements using only the question order and ties."""
    path = Path(__file__).with_name("orders.json")
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("model")
    parser.add_argument("example")
    parser.add_argument("span", help="A contiguous phrase between the two alternatives")
    parser.add_argument(
        "--file", type=Path, default=path, help="Orders saved by the model experiment"
    )
    args = parser.parse_args()
    examples = json.loads(args.file.read_text(encoding="utf-8"))
    models: dict[str, dict[str, list[list[int]]]] = examples["models"]
    texts: dict[str, str] = examples["texts"]
    if args.model not in models:
        parser.error("Choose one of " + ", ".join(models))
    if args.example not in models[args.model]:
        parser.error("Choose one of " + ", ".join(models[args.model]))
    words = texts[args.example].split()
    groups = models[args.model][args.example]
    order = Order(tuple(tuple(g) for g in groups))
    width = len(args.span.split())
    spans = [Span(i, i + width) for i in order.ranks if i + width in order.ranks]
    matches = [s for s in spans if s.text(words) == args.span]
    if len(matches) != 1 or not width:
        parser.error("Choose a unique nonempty phrase between the two references")
    show(words, order, matches[0])


if __name__ == "__main__":
    main()
