"""Score new divisions, retaining all rows and accounting for the shared cuts."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from itertools import pairwise
from typing import TYPE_CHECKING, NamedTuple

from ai.training.unspaced_rewrite.cuts import edges, load
from ai.training.unspaced_rewrite.edges import BASES, PART, Evidence, read
from ai.training.unspaced_rewrite.learn import Source

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.rephrase.exchanges import Words
    from ai.training.unspaced_rewrite.edges import Rules


class Effect(NamedTuple):
    """One more proposed gap can gain two correct intervals or lose one."""

    hits: int = 0
    gaps: int = 0
    correct: int = 0

    def plus(self, other: Effect) -> Effect:
        """Combine divisions of disjoint original units."""
        return Effect(
            self.hits + other.hits,
            self.gaps + other.gaps,
            self.correct + other.correct,
        )


@dataclass
class Result:
    """Retain the exact additive components of the whole-word score."""

    hits: int = 0
    predicted: int = 0
    target: int = 0
    exact: int = 0
    gaps: int = 0
    right: int = 0
    ending: Effect = field(default_factory=Effect)

    def add(
        self, hits: int, before: int, target: int, delta: Effect, ending: Effect
    ) -> None:
        """Score a row including unchanged positions and empty projections."""
        found = hits + delta.hits
        proposed = before + delta.gaps
        self.hits += found
        self.predicted += proposed
        self.target += target
        self.exact += found == proposed == target
        self.gaps += delta.gaps
        self.right += delta.correct
        self.ending = self.ending.plus(ending)

    def f1(self, *, protect: bool = False) -> float:
        """Give pooled whole-word F1, optionally leaving all 'ing' units intact."""
        omit = self.ending if protect else Effect()
        return (
            200
            * (self.hits - omit.hits)
            / max(1, self.predicted + self.target - omit.gaps)
        )


class Comparison:
    """Score all policies on the very same input and reference intervals."""

    def __init__(self, rules: Rules) -> None:
        """Group methods by their actual decisions on each original unit."""
        self.rules = rules
        self.results = {key: Result() for key in rules}
        self.by_word: dict[str, dict[int, list[str]]] = defaultdict(dict)
        for name, cuts in rules.items():
            for word, at in cuts.items():
                if at <= 0 or at >= len(word):
                    raise ValueError(f"Invalid division of {word}")
                self.by_word[word].setdefault(at, []).append(name)
        self.groups: Counter[tuple[str, str]] = Counter()
        self.rows = 0

    def label(self, word: str, names: list[str], right: int) -> None:
        """Separate common proposals from genuinely different cuts."""
        for name in ("again.all", "adjacent.all"):
            if name not in names:
                continue
            other = "again.all" if name == "adjacent.all" else "adjacent.all"
            if other in names:
                group = "same"
            elif word in self.rules.get(other, {}):
                group = "different"
            else:
                group = "only"
            self.groups[(name, group)] += 1
            self.groups[(name, group + ".right")] += right

    def assess(
        self, row: Words, truth: Words, group: dict[str, Result] | None = None
    ) -> None:
        """Measure one gain or loss per altered unit, preserving all external edges."""
        if "".join(row) != "".join(truth):
            raise ValueError("Changed letters")
        ref = edges(truth)
        limits = set(ref[1:-1])
        spans = set(pairwise(ref))
        delta: dict[str, Effect] = defaultdict(Effect)
        ending: dict[str, Effect] = defaultdict(Effect)
        hits = 0
        for word, (a, b) in zip(row, pairwise(edges(row)), strict=True):
            old = int((a, b) in spans)
            hits += old
            for i, names in self.by_word.get(word, {}).items():
                cut = a + i
                new = int((a, cut) in spans) + int((cut, b) in spans)
                change = Effect(new - old, 1, int(cut in limits))
                self.label(word, names, change.correct)
                for name in names:
                    delta[name] = delta[name].plus(change)
                    if word.endswith("ing"):
                        ending[name] = ending[name].plus(change)
        for name, result in self.results.items():
            result.add(hits, len(row), len(truth), delta[name], ending[name])
            if group is not None:
                group[name].add(hits, len(row), len(truth), delta[name], ending[name])
        self.rows += 1

    def report(self) -> None:
        """Give exact counts beside both versions of the F1 comparison."""
        print("Rows", self.rows)
        print(
            "Rule types hits proposed actual exact gaps right F1 protected-F1 ing-gaps ing-right"
        )
        for name, r in self.results.items():
            print(
                name,
                len(self.rules[name]),
                r.hits,
                r.predicted,
                r.target,
                r.exact,
                r.gaps,
                r.right,
                f"{r.f1():.4f}",
                f"{r.f1(protect=True):.4f}",
                r.ending.gaps,
                r.ending.correct,
            )
        if self.groups:
            print("Shared decisions", sorted(self.groups.items()))


def evaluate(part: str, panel: str, rules: Rules, ids: Path | None = None) -> None:
    """Use identical cuts for every document and report gains, ties and losses."""
    print(part, panel)
    questions = Source("inferred", part).rows(panel)
    answers = Source("given", part).rows(panel)
    comparison = Comparison(rules)
    if ids is None:
        for row, truth in zip(questions, answers, strict=True):
            comparison.assess(row, truth)
        comparison.report()
        return
    groups: dict[str, dict[str, Result]] = defaultdict(
        lambda: {name: Result() for name in rules}
    )
    with ids.open(encoding="ascii") as labels:
        for row, ref, key in zip(questions, answers, labels, strict=True):
            comparison.assess(row, ref, groups[key.strip()])
    comparison.report()
    for method in rules:
        if method == "initial":
            continue
        changes: Counter[int] = Counter()
        for group in groups.values():
            a, b = group[method].f1(), group["initial"].f1()
            changes[(a > b) - (a < b)] += 1
        print(method, "vs initial", changes[1], changes[0], changes[-1])


def development() -> None:
    """Reproduce the early comparison on the original development rows only."""
    whole = Counter(w for row in Source("inferred", "full").rows("train") for w in row)
    evidence = Evidence.observe(whole)
    rules: Rules = {"initial": {}}
    for base in BASES:
        proposals = load("full", base)
        rules[base + ".all"] = proposals
        for word, i in proposals.items():
            a, b = word[:i], word[i:]
            n = whole[word]
            total, nested, _ = evidence.compare(word, i)
            for limit in (1, 3):
                left = evidence.start[a] - n <= limit * whole[a]
                right = evidence.end[b] - n <= limit * whole[b]
                # This early reversed comparison retained the candidate itself.
                rev = (
                    evidence.end[a] <= limit * whole[a]
                    and evidence.start[b] <= limit * whole[b]
                )
                for name, keep in (
                    ("left", left),
                    ("right", right),
                    ("both", left and right),
                    ("rev", rev),
                    ("sum", nested <= limit * total),
                ):
                    if keep:
                        rules.setdefault(f"{base}.{limit}.{name}", {})[word] = i
    evaluate("full", "dev", rules)


def score(panel: str, *, initial: bool) -> None:
    """Use the original comparisons only for the post hoc analysis."""
    if initial:
        part = "full"
        rules: Rules = {"initial": {}}
        for name in ("again", "adjacent"):
            rules[name + ".all"] = load(part, name)
    else:
        part = PART
        rules = read()
    evaluate(part, panel, rules)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panel", choices=["dev", "test", "tune"])
    parser.add_argument("--initial", action="store_true")
    args = parser.parse_args()
    if args.panel == "tune":
        development()
    else:
        score(args.panel, initial=args.initial)
