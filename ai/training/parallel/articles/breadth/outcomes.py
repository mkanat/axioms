"""Measure the gain per fixed cut, retaining unchanged outcomes in every denominator."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.parallel.articles.admit import Direct
from ai.training.parallel.articles.breadth.fixed import saved
from ai.training.parallel.articles.breadth.literal import CUT, DATA
from ai.training.parallel.articles.breadth.targets import known, targets
from ai.training.parallel.articles.literal.run import NAMES
from ai.training.parallel.articles.origins import END, LIMIT

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.parallel.align import Row
    from ai.training.parallel.articles.breadth.fixed import Answers, Opening
    from ai.training.parallel.articles.breadth.targets import Target

PAIRS = (
    ("agreement", "whole12"),
    ("agreement", "greedy12"),
    ("agreement", "whole3"),
    ("agreement", "greedy3"),
    ("agreement", "single"),
    ("agreement", "copy"),
    ("agreement", "transfer"),
    ("agreement", "copies"),
    ("single", "copy"),
    ("transfer", "copies"),
)


def literal(split: str) -> Iterator[Direct]:
    """Read only this study's requests after the independent measurement."""
    with (
        (DATA / f"{split}.literal.tsv").open(encoding="utf-8") as outputs,
        (DATA / f"{split}.literal.widths.tsv").open(encoding="utf-8") as widths,
    ):
        if outputs.readline().split() != [
            "row",
            "cut",
            *NAMES,
        ] or widths.readline().split() != ["row", "cut", "local", "extended"]:
            raise ValueError("Invalid literal report")
        for a, b in zip(outputs, widths, strict=True):
            yield Direct.read(a, b)


class Branch(NamedTuple):
    """All proposal and activation decisions on this one visible opening."""

    methods: tuple[str, ...]
    outputs: Answers
    bounds: tuple[tuple[Row, ...], ...] = ()

    @classmethod
    def on(cls, entry: Opening, output: Direct | None) -> Branch:
        """Compare signed suffix lengths before consulting any answer."""
        c = entry.choice
        if c is None:
            if output is not None:
                raise ValueError("Spurious external request")
            return cls((), {})
        local = {k: tuple(w.casefold() for w in v) for k, v in c.proposals.items()}
        actions = list(c.routes())
        if output is not None:
            if (entry.row, CUT) != (output.row, output.cut):
                raise ValueError("Misaligned direct answer")
            local.update(output.answers)
            if c.suffix > output.width:
                actions.append("longer")
        options = tuple(
            tuple(tuple(w.casefold() for w in x) for x in values)
            for values in c.options
        )
        return cls(tuple(actions), local, options)


def decisions(split: str, *, local: bool) -> Iterator[tuple[Opening, Branch]]:
    """Use the shorter path only to validate counts during the development scan."""
    if local and split != "dev":
        raise ValueError("All methods required on test articles")
    external: Iterator[Direct] = iter(()) if local else literal(split)
    for entry in saved(split):
        trace = next(external) if entry.choice and not local else None
        yield entry, Branch.on(entry, trace)
    if next(external, None) is not None:
        raise ValueError("Unexpected extra control")


@dataclass
class Delta:
    """Wins and losses compare the same positions of each activated branch."""

    changed: int = 0
    wins: int = 0
    losses: int = 0
    gains: Counter[str] = field(default_factory=Counter)

    def add(self, page: str, reference: Row, a: Row, b: Row) -> None:
        """Count changes to unobserved continuations separately from gains."""
        if a != b:
            self.changed += 1
            if a == reference:
                self.wins += 1
                self.gains[page] += 1
            elif b == reference:
                self.losses += 1
                self.gains[page] -= 1

    def summary(self, base: Counter[str], largest: set[str]) -> dict[str, int | float]:
        """Retain all pages, including those with no activations or no gains."""
        net = self.wins - self.losses
        if net != self.gains.total():
            raise ValueError("Page aggregation error")
        mean = sum(g / base[page] for page, g in self.gains.items()) / len(base)
        return {
            "changed": self.changed,
            "wins": self.wins,
            "losses": self.losses,
            "net": net,
            "per_10000": round(10000 * net / base.total(), 6),
            "mean_page_per_10000": round(10000 * mean, 6),
            "win_pages": sum(v > 0 for v in self.gains.values()),
            "loss_pages": sum(v < 0 for v in self.gains.values()),
            "minus_ten": net - sum(self.gains[pg] for pg in largest),
            "minus_best": net - max(0, max(self.gains.values(), default=0)),
        }


@dataclass
class Route:
    """Compare active branches. Every other cut keeps its own fallback."""

    pages: Counter[str] = field(default_factory=Counter)
    hits: Counter[str] = field(default_factory=Counter)
    comparisons: dict[tuple[str, str], Delta] = field(
        default_factory=lambda: defaultdict(Delta)
    )

    def add(self, page: str, reference: Row, system: Branch) -> None:
        """Treat a missing direct alignment as a miss on an activated request."""
        self.pages[page] += 1
        answers = system.outputs
        if system.bounds:
            for label, options in zip(
                ("available", "longest", "any_copy"), system.bounds, strict=True
            ):
                self.hits[label] += reference in options
        for name, words in answers.items():
            self.hits[name] += words == reference
        for pair in PAIRS:
            a, b = pair
            if b in answers:
                self.comparisons[pair].add(page, reference, answers[a], answers[b])

    def summary(self, base: Counter[str]) -> dict[str, object]:
        """Report active denominators separately from all eligible cuts."""
        if "available" in self.hits and not (
            self.hits["agreement"]
            <= self.hits["longest"]
            <= self.hits["available"]
            <= self.pages.total()
            and self.hits["copy"] <= self.hits["any_copy"] <= self.hits["available"]
        ):
            raise ValueError("Candidate coverage mismatch")
        top = {pg for pg, _ in self.pages.most_common(10)}
        results = {}
        for (a, b), pair in self.comparisons.items():
            if self.hits[a] - self.hits[b] != pair.wins - pair.losses:
                raise ValueError("Hit count and paired differences disagree")
            results[f"{a}-{b}"] = pair.summary(base, top)
        return {
            "activations": self.pages.total(),
            "activated_pages": len(self.pages),
            "hits": self.hits,
            "pairs": results,
        }


@dataclass
class Population:
    """Keep the unconditional denominator distinct from each decision subset."""

    pages: Counter[str] = field(default_factory=Counter)
    leads: int = 0
    groups: dict[str, Route] = field(default_factory=lambda: defaultdict(Route))

    def add(self, page: str, reference: Row, system: Branch, *, lead: bool) -> None:
        """Keep the count of changes at zero when no paragraph is available."""
        self.pages[page] += 1
        self.leads += lead
        if lead and system.methods:
            raise ValueError("First paragraph cannot have a donor")
        for method in system.methods:
            self.groups[method].add(page, reference, system)

    def summary(self) -> dict[str, object]:
        """Express novelty contributions relative to all fixed cuts."""
        result = {name: rows.summary(self.pages) for name, rows in self.groups.items()}
        return {
            "cuts": self.pages.total(),
            "pages": len(self.pages),
            "first": self.leads,
            "routes": result,
        }


def levels(reference: Row, branch: Branch) -> Iterator[tuple[str, Row, Branch]]:
    """Score a real End once, including in a fixed-width measure when available."""
    yield "exact", reference, branch
    for width in (1, 3, LIMIT):
        if len(reference) >= width:
            truncated = {k: y[:width] for k, y in branch.outputs.items()}
            yield (
                f"next{width}",
                reference[:width],
                Branch(
                    branch.methods, truncated, branch.bounds if width == LIMIT else ()
                ),
            )
    if END not in reference:
        yield "six_text", reference, branch
    if sum(w.isalpha() for w in reference) >= 2:
        yield "words", reference, branch


def scopes(entry: Opening, target: Target) -> Iterator[str]:
    """Select comparison groups after predictions have been recorded."""
    yield "all"
    if target.screened:
        yield "screened"
        if target.long_rows:
            yield "long_rows"
        if (
            sum(w.isalpha() for w in entry.start) >= 7
            and sum(w.isalpha() and w.islower() for w in entry.start) >= 5
        ):
            yield "lowercase"


def measure(split: str, *, local: bool) -> dict[str, dict[str, object]]:
    """Read aligned records, accounting for inactive choices on every denominator."""
    training: dict[str, bool] = {} if local else known(split)
    results: dict[str, Population] = defaultdict(Population)
    stream = zip(decisions(split, local=local), targets(split), strict=True)
    for (entry, branch), target in stream:
        if entry.row != target.row:
            raise ValueError("Mismatched target")
        novel = not local and bool(target.query) and not training[target.query]
        groups = tuple(scopes(entry, target))
        for metric, reference, conditions in levels(target.answer, branch):
            for name in groups:
                results[f"{name}.{metric}"].add(
                    entry.page, reference, conditions, lead=target.lead
                )
        if not local:
            if novel:
                for k in ("whole3", "whole12", "copy", "copies"):
                    if branch.outputs[k] == target.answer:
                        raise ValueError("A direct copy cannot be novel")
            selected = branch if novel else Branch((), {})
            for group in groups:
                results[f"{group}.novel"].add(
                    entry.page, target.answer, selected, lead=target.lead
                )
    return {label: population.summary() for label, population in results.items()}


def report(split: str, *, local: bool) -> None:
    """Save all denominators, conditional scores and paired evaluations."""
    results = measure(split, local=local)
    filename = DATA / f"{split}.{'local' if local else 'report'}.json"
    filename.write_text(json.dumps(results, indent=1) + "\n", encoding="utf-8")
    print(split, filename, flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--split", choices=["dev", "test"], default="dev")
    cli.add_argument("--local", action="store_true")
    args = cli.parse_args()
    report(args.split, local=args.local)
