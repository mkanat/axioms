"""Explore repeated changes of origin on fully visible Brown usage questions."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from fractions import Fraction
from itertools import combinations
from statistics import median
from typing import TYPE_CHECKING, NamedTuple

from .run import FORM, Decisions, examples, report, training, triples

if TYPE_CHECKING:
    from .run import Example, Origins, Scores


class Layer(NamedTuple):
    """Alternative sets for one side and one depth, each encoded as bits."""

    projected: int
    union: int
    intersection: int
    direct: int
    direct_intersection: int
    reverse: int
    reverse_intersection: int


@dataclass
class Index:
    """Read signed columns and cache large sets exactly, one bit per training Mass."""

    origins: Origins
    ids: dict[str, int]
    masks: dict[tuple[int, str], int] = field(default_factory=dict)

    def alternatives(self, origins: set[str], d: int, word: str) -> int:
        """Union occupied positions across origins, excluding the original Mass."""
        result = 0
        for y in origins:
            key = (d, y)
            if key not in self.masks:
                bits = bytearray((len(self.ids) + 7) // 8)
                for x in self.origins.get(key, set()):
                    i = self.ids[x]
                    bits[i // 8] |= 1 << (i % 8)
                self.masks[key] = int.from_bytes(bits, "little")
            result |= self.masks[key]
        if word in self.ids:
            result &= ~(1 << self.ids[word])
        return result

    def project(self, path: list[str], d: int) -> int:
        """Move inward, replacing each intervening Mass using both its neighbors."""
        allowed = {path[-1]}
        for i in range(len(path) - 2, 0, -1):
            # x fits the original inner neighbor and one possible outer neighbor.
            eligible = self.origins.get((-d, path[i - 1]), set())
            allowed = {
                x
                for x in eligible
                if x != path[i]
                and not self.origins.get((-d, x), set()).isdisjoint(allowed)
            }
        return self.alternatives(allowed, d, path[0])

    def layers(self, path: list[str], d: int) -> list[Layer]:
        """Keep each new projection separately and in combination with earlier ones."""
        result: list[Layer] = []
        union = 0
        intersection = direct_intersection = reverse_intersection = (
            1 << len(self.ids)
        ) - 1
        for n in range(1, len(path)):
            projected = self.project(path[: n + 1], d)
            reverse = self.project(path[: n + 1], -d)
            direct = self.alternatives({path[n]}, n * d, path[0])
            union |= projected
            intersection &= projected
            direct_intersection &= direct
            reverse_intersection &= reverse
            result.append(
                Layer(
                    projected,
                    union,
                    intersection,
                    direct,
                    direct_intersection,
                    reverse,
                    reverse_intersection,
                )
            )
        return result


def compare(a: Layer, b: Layer) -> Scores:
    """Measure overlap of the alternatives and compare widths alone as a control."""
    ratios = [
        Fraction((x & y).bit_count(), (x | y).bit_count() or 1)
        for x, y in zip(a, b, strict=True)
    ]
    for first, second in ((a.projected, b.projected), (a.intersection, b.intersection)):
        x, y = first.bit_count(), second.bit_count()
        ratios.append(Fraction(min(x, y), max(1, x, y)))
    return tuple(ratios)


def similarities(
    evidence: list[list[list[Layer]]], n: int
) -> dict[tuple[int, int], Scores]:
    """Combine the left and right evidence for each pair at one depth."""
    scores: dict[tuple[int, int], Scores] = {}
    for i, j in combinations(range(len(evidence)), 2):
        left, right = [
            compare(a[n], b[n]) for a, b in zip(evidence[i], evidence[j], strict=True)
        ]
        # Doubling all scores does not change a comparison.
        scores[(i, j)] = scores[(j, i)] = tuple(
            x + y for x, y in zip(left, right, strict=True)
        )
    return scores


def evaluate(
    cases: list[Example], scores: dict[tuple[int, int], Scores]
) -> tuple[list[Decisions], list[Decisions]]:
    """Score all and disjoint triples in the same two directions."""
    contexts = [set(t.context.values()) for t in cases]
    full, apart = [Decisions(), Decisions()], [Decisions(), Decisions()]
    for r, label in enumerate("ab"):
        for i, j, k in triples(cases, "agreed", label):
            a, b = scores[(i, j)], scores[(i, k)]
            full[r].add(a, b)
            if contexts[i].isdisjoint(contexts[j]) and contexts[i].isdisjoint(
                contexts[k]
            ):
                apart[r].add(a, b)
    return full, apart


def main() -> None:
    """Hold contexts fixed while increasing the number of intermediate replacements."""
    _, origins, vocabulary = training(radius=3)
    index = Index(origins, {x: i for i, x in enumerate(sorted(vocabulary))})
    totals: dict[tuple[int, str], list[Decisions]] = defaultdict(list)
    sizes: dict[int, list[int]] = defaultdict(list)
    print(
        "depth sample words triples projected union intersection direct direct_intersection reversed reversed_intersection widths intersection_widths (score/ties)"
    )
    for word, group in examples().items():
        cases = [
            t for t in group if len(t.context) == 6 and t.reading("agreed") in "ab"
        ]
        if not all(any(triples(cases, "agreed", label)) for label in "ab"):
            continue
        evidence = [
            [
                index.layers([word, *(t.context[d * j] for j in (1, 2, 3))], d)
                for d in (-1, 1)
            ]
            for t in cases
        ]
        for n in range(3):
            sizes[n].extend(
                side[n].projected.bit_count() for pair in evidence for side in pair
            )
            full, apart = evaluate(cases, similarities(evidence, n))
            for name, items in (("full", full), ("disjoint", apart)):
                if all(count.n for count in items):
                    if name == "disjoint":
                        report(f"{n + 1} {word} (disjoint)", items, 9)
                    family = "form" if word in FORM else "other"
                    totals[(n, name)].extend(items)
                    totals[(n, f"{name}_{family}")].extend(items)
    for n, counts in sizes.items():
        print(
            n + 1,
            "sides",
            len(counts),
            "median",
            median(counts),
            "empty",
            counts.count(0),
        )
    for (n, name), results in sorted(totals.items()):
        report(f"{n + 1} {name}", results, 9)


if __name__ == "__main__":
    main()
