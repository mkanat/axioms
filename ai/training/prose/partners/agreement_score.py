"""Measure agreement, the contribution of each source and matched disruptions."""

from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.prose.partners.agreement import (
    ALTERNATIVES,
    METHODS,
    choices,
    enough,
    source,
)
from ai.training.prose.partners.evaluate import write_table
from ai.training.prose.partners.issued import proposals
from ai.training.prose.partners.outcomes import Counts, Paired, References
from ai.training.prose.partners.records import panels

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.literal.audit import Words
    from ai.training.prose.partners.outcomes import Case
    from ai.training.prose.partners.records import Panel


def answers(p: Panel, actual: dict[str, Words]) -> dict[str, Words]:
    """Construct all control decisions from the completed prefix ballots."""
    literal = p.choice("one")

    def take(name: str) -> Words:
        if not p.votes.get(name) or not p.votes[name].column:
            return literal
        w = p.choice(name)
        return w if w[0] != literal[0] else literal

    out = {
        "one": literal,
        "any": take("any"),
        "product": take("product"),
        "replies": take("product_repeated"),
        "omit": take(source(p, ("any", "known"))),
        "no_first": take(source(p, ("across", "known"))),
        "no_last": take(source(p, ("any", "across"))),
        "fixed": take(source(p, fixed=True)),
        "across_fixed": take(source(p, ("across",), fixed=True)),
        "across_first": take(source(p, ("across", "any", "known"))),
        "agreement": actual.get("agreement", literal),
        "unseen": actual.get("unseen", literal),
    }
    for name in ("any", "pool", "across", "known"):
        out[f"only_{name}"] = take(source(p, (name,)))
    for name in ALTERNATIVES:
        out[name] = take(source(p, ("any", name, "known")))
    # The development comparison also tried counting pairs of occurrences
    # for familiar placements, retaining the same diversity requirement.
    product = p.votes["product"]
    out["pair_last"] = take(
        source(p, ("any", "across"))
        if enough(p.votes["any"]) or enough(p.votes["across"])
        else "product"
        if min(product.pages, product.forms) >= 2
        else "one"
    )
    return out


@dataclass(slots=True)
class Novel:
    """Track how often each new observed position is proposed and recovered."""

    attempts: int = 0
    correct: int = 0
    letter_hits: int = 0
    origins: set[int] = field(default_factory=set)
    pairs: set[tuple[int, int]] = field(default_factory=set)
    recovered: set[tuple[int, int]] = field(default_factory=set)
    pages: set[int] = field(default_factory=set)
    alphabetic: set[tuple[int, int]] = field(default_factory=set)

    def add(self, p: Panel, t: Case, first: int) -> None:
        """Count each pair once for type coverage, even across pages."""
        self.attempts += 1
        self.pairs.add((p.x, first))
        if first != t.words[0]:
            return
        self.correct += 1
        self.pages.add(t.page)
        self.origins.add(p.x)
        self.recovered.add((p.x, first))
        if t.letters:
            self.letter_hits += 1
            self.alphabetic.add((p.x, first))

    def columns(self) -> dict[str, int]:
        """Summarize proposal and recovery diversity."""
        return {
            "offers": self.attempts,
            "hits": self.correct,
            "letters": self.letter_hits,
            "different": len(self.pairs),
            "recovered": len(self.recovered),
            "alphabetic": len(self.alphabetic),
            "pages": len(self.pages),
            "origins": len(self.origins),
        }


class Evaluation:
    """Restore unchanged replies and compare each omission on identical cuts."""

    def __init__(self, base: Path, split: str, cap: int) -> None:
        """Open references separately from the writing process."""
        work = base / "prose" / "partners"
        self.refs = References(base, split)
        self.cap = cap
        self.ledgers = (
            {name: proposals(work / f"{split}.{name}") for name in METHODS}
            if cap == 32
            else {}
        )
        self.counts: dict[tuple[str, str], Counts] = defaultdict(Counts)
        self.pairs: dict[tuple[str, str, str], Paired] = defaultdict(Paired)
        self.types: dict[tuple[str, str], Novel] = defaultdict(Novel)

    def check(self, p: Panel) -> dict[str, Words]:
        """Read proposals on the full run or reconstruct them at smaller caps."""
        wanted = choices(p, self.refs.followers)
        if not self.ledgers:
            return wanted
        actual = {
            name: v.pop(p.number) for name, v in self.ledgers.items() if p.number in v
        }
        if wanted != actual:
            raise ValueError(f"Different agreement ledger at {p.number}")
        return actual

    def compare(self, p: Panel, t: Case, replies: dict[str, Words]) -> None:
        """Include the cuts on which only one of the controls can act."""
        chosen = replies["agreement"]
        for name in (
            "omit",
            "no_first",
            "no_last",
            "any",
            "product",
            "replies",
            "pair_last",
            *ALTERNATIVES,
        ):
            old = replies[name]
            self.pairs[("agreement", name, "eligible")].add(t, old, chosen)
            if t.clear:
                self.pairs[("agreement", name, "clear")].add(t, old, chosen)
            if name in ALTERNATIVES and not enough(p.votes["any"]):
                yes = enough(p.votes["across"])
                other = enough(p.votes[name])
                if yes or other:
                    label = (
                        "both"
                        if yes and other
                        else "trial_only"
                        if yes
                        else "control_only"
                    )
                    self.pairs[("agreement", name, label)].add(t, old, chosen)

    def add(self, p: Panel) -> None:
        """Measure changes, new proposals, and each tier of the selected method."""
        actual = self.check(p)
        replies = answers(p, actual)
        t = self.refs.recover(p)
        direct = replies["one"]
        new: dict[int, bool] = {direct[0]: False}
        for name, w in replies.items():
            if w[0] not in new:
                new[w[0]] = not self.refs.followers.has(p.x, w[0])
            fresh = new[w[0]]
            flags = 24 + 4 * fresh
            self.counts[("eligible", name)].add(t, w, 0, flags)
            if name != "one":
                self.pairs[(name, "one", "eligible")].add(t, direct, w)
            if t.clear:
                self.counts[("clear", name)].add(t, w, 0, flags)
            if w == direct:
                continue
            self.counts[("changed", name)].add(t, w, 0, flags)
            if fresh:
                self.counts[("offered_new", name)].add(t, w, 0, flags)
                self.pairs[(name, "one", "offered_new")].add(t, direct, w)
                if self.cap == 32:
                    self.types[("all", name)].add(p, t, w[0])
        self.compare(p, t, replies)
        if "agreement" in actual:
            self.detail(p, t, replies, fresh=new[actual["agreement"][0]])

    def detail(
        self, p: Panel, t: Case, replies: dict[str, Words], *, fresh: bool
    ) -> None:
        """Distinguish a new position from the specific source that supplied it."""
        w = replies["agreement"]
        stage = source(p)
        labels = [f"via_{stage}"]
        if t.clear:
            labels.append("changed_clear")
        if fresh:
            labels.append(f"new_via_{stage}")
            if t.clear:
                labels.append("new_clear")
            if p.choice("any")[0] != w[0]:
                labels.append("new_different_any")
                if p.votes["pool"].column and p.choice("pool")[0] != w[0]:
                    labels.append("new_different_both")
        for scope in labels:
            self.counts[(scope, "agreement")].add(t, w, 0, 24 + 4 * fresh)
            for name in ("one", "any", "omit", "split", "amount_k"):
                self.pairs[("agreement", name, scope)].add(t, replies[name], w)
            if fresh and self.cap == 32:
                self.types[(scope, "agreement")].add(p, t, w[0])

    def save(self, work: Path, split: str) -> None:
        """Store comparable counts at each scale, checking for extra replies."""
        if any(self.ledgers.values()):
            raise ValueError("Ledger entries outside the eligible population")
        suffix = "" if self.cap == 32 else f".{self.cap}"
        path = work / f"{split}.agreement"
        write_table(
            path.with_name(f"{path.name}{suffix}.tsv"), "scope variant", self.counts
        )
        write_table(
            path.with_name(f"{path.name}-pairs{suffix}.tsv"),
            "variant control scope",
            self.pairs,
        )
        if self.cap == 32:
            write_table(
                path.with_name(f"{path.name}-types.tsv"), "scope variant", self.types
            )


def run(base: Path, split: str, cap: int) -> None:
    """Read all eligible cuts, retaining unchanged literal answers."""
    work = base / "prose" / "partners"
    results = Evaluation(base, split, cap)
    for p in panels(work, split, cap):
        if p.one.width == 1:
            results.add(p)
    results.save(work, split)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--cap", type=int, choices=(8, 16, 32), default=32)
    args = parser.parse_args()
    run(ROOT / "prose" / "pilot" if args.pilot else ROOT, args.split, args.cap)
