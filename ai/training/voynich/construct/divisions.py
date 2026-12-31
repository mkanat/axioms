"""Apply frozen word constructions to lines with every internal space erased."""

from __future__ import annotations

import argparse
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from functools import cache
from itertools import pairwise, starmap
from multiprocessing import get_context
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.voynich.grammar import pieces

from .data import END, PANELS, SOURCE, START, WORK, Text, divide, lines
from .existing_order import Projection
from .score import RESULTS, frozen, save

if TYPE_CHECKING:
    from collections.abc import Iterator

    from .data import Line, Records
    from .score import Values
    from .write import Predictions

RULES = ("any", "parts", "parts-marked", "whole", "whole-marked")
type Graph = list[list[tuple[int, str]]]
type Strength = tuple[int, ...]


class Paths(NamedTuple):
    """Number of orders, best group of witnesses and size of that tie."""

    total: int
    best: Strength
    tied: int
    sample: Line = ()


def strongest(paths: dict[int, Paths]) -> Paths:
    """Compare support multiplicities as in ordering.orders.strongest at all lengths."""
    if not paths:
        return Paths(0, (), 0)
    above = max(p.best[-1] for p in paths.values()) + 1
    return max(paths.values(), key=lambda p: (*p.best, above))


class Grammar:
    """Permit only the Masses given, reading the untouched training positions."""

    def __init__(self, text: Text) -> None:
        """Use the existing weakest-witness ordering, including zero for absence."""
        projection = Projection(text.rows)
        self.column = projection.roles.two
        self.observed = projection.roles.direct
        strengths = {
            e: Fraction(n, min(projection.parts[-2][e[0]], projection.parts[2][e[1]]))
            for e, n in self.column.seen.items()
        }
        rank = {x: i for i, x in enumerate(sorted(set(strengths.values())), 1)}
        self.level = {e: rank[x] for e, x in strengths.items()}

    def strength(self, x: str, y: str) -> int:
        """Rank of the two-sign support at this boundary."""
        return self.level.get(self.column.key(x, y), 0)

    def accept(self, x: str, y: str, rule: str) -> bool:
        """Require a witness at every internal contact and optionally both boundaries."""
        if rule == "any" or ((x == START or y == END) and not rule.endswith("-marked")):
            return True
        return (
            bool(self.strength(x, y))
            if rule.startswith("parts")
            else (x, y) in self.observed
        )

    def solve(self, graph: Graph, rule: str) -> dict[int, Paths]:
        """Count each division once. Keep the best tied scores by word count."""

        @cache
        def suffix(begin: int, previous: str) -> dict[int, Paths]:
            if begin == len(graph) - 1:
                if not self.accept(previous, END, rule):
                    return {}
                return {0: Paths(1, (self.strength(previous, END),), 1)}
            options: dict[int, Paths] = {}
            for stop, current in graph[begin]:
                if not self.accept(previous, current, rule):
                    continue
                weight = self.strength(previous, current)
                for n, state in suffix(stop, current).items():
                    old = options.get(n + 1, Paths(0, (), 0))
                    best = tuple(sorted((*state.best, weight)))
                    ties = (old.tied if old.best >= best else 0) + (
                        state.tied if best >= old.best else 0
                    )
                    options[n + 1] = Paths(
                        old.total + state.total,
                        max(old.best, best),
                        ties,
                        (current, *state.sample) if best > old.best else old.sample,
                    )
            return options

        result = suffix(0, START)
        suffix.cache_clear()
        return result

    def check(self, row: Line, rule: str) -> Strength:
        """Compare the complete transcription to a solved graph, only at scoring time."""
        pairs = list(pairwise((START, *row, END)))
        if not all(self.accept(x, y, rule) for x, y in pairs):
            return ()
        return tuple(sorted(starmap(self.strength, pairs)))


class Inventory:
    """Use each word once, keeping all extended EVA units whole."""

    def __init__(self, words: set[str]) -> None:
        """Accept a set of known or constructed forms."""
        self.words = words
        self.max_length = max(len(pieces(w)) for w in words)

    def graph(self, symbols: Line) -> Graph:
        """Compute all possible cuts without supplying any of the true spaces."""
        n = len(symbols)
        graph: Graph = [[] for _ in range(n + 1)]
        for i in reversed(range(n)):
            for j in range(i + 1, min(n, i + self.max_length) + 1):
                if (j == n or graph[j]) and (s := "".join(symbols[i:j])) in self.words:
                    graph[i].append((j, s))
        return graph


def evaluate_line(
    grammar: Grammar, inventory: Inventory, row: Line, rule: str
) -> dict[str, float]:
    """Give the exact length and order to the scorer after solving all lengths."""
    graph = inventory.graph(pieces("".join(row)))
    paths = grammar.solve(graph, rule) if graph[0] else {}
    all_ways = sum(p.total for p in paths.values())
    same = paths.get(len(row), Paths(0, (), 0))
    free = strongest(paths)
    truth = grammar.check(row, rule) if inventory.words.issuperset(row) else ()
    allowed = bool(truth)
    if allowed and (not same.total or truth > same.best):
        raise ValueError("An admissible division disappeared")
    c: dict[str, float] = {
        "lines": 1,
        "any": int(all_ways > 0),
        "admitted": int(allowed),
        "only": int(allowed and all_ways == 1),
        "ways": all_ways,
    }
    c["length_any"] = int(bool(same.total))
    c["length_only"] = int(allowed and same.total == 1)
    c["length_ways"] = same.total
    if allowed:
        c["uniform"] = 1 / same.total
        c["free_uniform"] = 1 / all_ways
    if truth and truth == same.best:
        c["best"] = 1
        c["unique"] = int(same.tied == 1)
        c["credit"] = 1 / same.tied
        if truth == free.best:
            c["free_best"] = 1
            c["free_unique"] = int(free.tied == 1)
            c["free_credit"] = 1 / free.tied
            if free.tied == 1 and free.sample != row:
                raise ValueError("Wrong unique division")
    return c


def inventories(text: Text, lists: Predictions) -> Iterator[tuple[str, Inventory]]:
    """Make vocabularies before consulting the held lines or their lengths."""
    seen = set(text.words)
    yield "known", Inventory(seen)
    for rule in ("frequency", "strict"):
        for k in (1000, 10000):
            yield (
                f"{rule}{k}",
                Inventory(seen | {s for _, s in lists["word"][rule][:k]}),
            )


FIELDS = "lines any admitted only ways length_any length_only length_ways uniform best unique credit free_uniform free_best free_unique free_credit"


def measure(training: Text, held: Records, lists: Predictions) -> Iterator[Values]:
    """Separate the ability to supply the spelling from the ability to place it."""
    grammar = Grammar(training)
    for name, inventory in inventories(training, lists):
        for rule in RULES:
            totals: dict[str, dict[str, float]] = defaultdict(dict)
            for rec in held:
                missing = sum(w not in training.words for w in rec.line)
                scores = evaluate_line(grammar, inventory, rec.line, rule)
                groups = ["all", ("known", "one", "multiple")[min(2, missing)]]
                if rec.clear:
                    groups.append("clear")
                if missing and inventory.words.issuperset(rec.line):
                    groups.append("supplied-new")
                if len(set(rec.line) - training.words.keys()) >= 2:
                    groups.append("two-types")
                if len(rec.line) >= 3:
                    groups.append("three-plus")
                if len(rec.line) >= 8:
                    groups.append("eight-plus")
                for group in groups:
                    for key, value in scores.items():
                        totals[group][key] = totals[group].get(key, 0) + value
            for group, c in sorted(totals.items()):
                yield (
                    name,
                    rule,
                    group,
                    *(
                        f"{c.get(k, 0):.9f}"
                        if k in {"credit", "uniform", "free_credit", "free_uniform"}
                        else int(c.get(k, 0))
                        for k in FIELDS.split()
                    ),
                )


def evaluate(job: tuple[Path, Path, str]) -> list[Values]:
    """Load canonical outputs, retaining every test line."""
    source, work, panel = job
    train, held = divide(source, panel)
    return [(panel, *r) for r in measure(Text(lines(train)), held, frozen(work, panel))]


def main() -> None:
    """Compare all lexical inventories with and without additional origins."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=SOURCE)
    parser.add_argument("--out", type=Path, default=RESULTS)
    parser.add_argument("--work", type=Path, default=WORK)
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args()
    with ProcessPoolExecutor(
        max_workers=args.jobs, mp_context=get_context("spawn")
    ) as pool:
        blocks = list(pool.map(evaluate, [(args.source, args.work, p) for p in PANELS]))
    save(
        args.out / "divisions.tsv",
        "panel list rule group " + FIELDS,
        (r for block in blocks for r in block),
    )


if __name__ == "__main__":
    main()
