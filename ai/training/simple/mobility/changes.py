"""Evaluate copy, single changes and simultaneous changes after decisions are sealed."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.mobility.admit import placements, written
from ai.training.simple.mobility.answers import (
    OUTCOMES,
    articles,
    correct,
    discovery_counts,
    latest,
    lexical,
    outcome,
)
from ai.training.simple.mobility.direct import eligible
from ai.training.simple.mobility.positions import FILES, addresses, entries
from ai.training.simple.mobility.train import OUT

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.simple.mobility.admit import Edit
    from ai.training.simple.mobility.answers import Article
    from ai.training.simple.mobility.positions import Entry
    from ai.training.simple.mobility.train import Row


class Check(NamedTuple):
    """Observable agreement, counted once per proposed change."""

    status: int
    y_near: bool
    x_near: bool
    y_wide: bool
    x_wide: bool
    y_full: bool
    x_full: bool

    @property
    def gain(self) -> int:
        """Count use of Y minus use of X across the target paragraph."""
        return (self.status == 2) - (self.status == 1)

    @property
    def placed(self) -> int:
        """Count recovery of Y minus recovery of X at the two source neighbors."""
        return self.y_near - self.x_near


def assess(a: Article, e: Entry, p: Edit, revised: Row) -> Check:
    """Check actual local intervals and full-paragraph agreement separately."""
    if eligible(a.ordinary, e) != p.i:
        raise ValueError("Invalid or copied source placement")
    return Check(
        outcome(a, e),
        correct(a, p.i, e, e.y),
        correct(a, p.i, e, e.x),
        correct(a, p.i, e, e.y, 3),
        correct(a, p.i, e, e.x, 3),
        revised == a.simple,
        a.equal,
    )


def sections(
    a: Article, e: Entry, p: Edit, prior: tuple[int, int, int]
) -> Iterator[str]:
    """Describe contexts and placements of the chosen actions."""
    yield f"round-{e.round}"
    if latest(e, prior):
        yield f"new-{e.round}"
    if a.clean:
        yield "clean"
    if not a.equal:
        yield "changed"
    if a.longest < 8:
        yield "under-eight"
    if p.i < 4:
        yield "opening"
    else:
        yield "interior"
    if p.familiar:
        yield "known-frame"
    else:
        yield "novel-frame"
    if not set(e.y).intersection(a.ordinary):
        yield "no-part-copied"
    if len(e.x) + len(e.y) > 2:
        yield "collection"
    if lexical(e):
        yield "distinct-spellings"


class Aggregate:
    """Summarize a collection of choices and its concentration."""

    def __init__(self) -> None:
        """No eligible passages have been read."""
        self.links: Counter[int] = Counter()
        self.pages: set[int] = set()
        self.frames: Counter[tuple[str, str]] = Counter()
        self.outcomes: Counter[int] = Counter()
        self.observed: list[Check] = []

    def include(self, p: Edit, e: Entry, article: Article, result: Check) -> None:
        """Include a single accepted change and the two immediate neighbors."""
        self.pages.add(p.row)
        self.links[p.k] += 1
        ordinary = article.ordinary
        left = ordinary[p.i - 1] if p.i else "<start>"
        j = p.i + len(e.x)
        right = ordinary[j] if j < len(ordinary) else "<end>"
        self.frames[(left, right)] += 1
        self.outcomes[result.status] += 1
        self.observed.append(result)

    def counts(self) -> tuple[int, ...]:
        """Retain exact multipliers and abstention denominators."""
        sums = tuple(
            sum(c[i] for c in self.observed) for i in range(1, len(Check._fields))
        )
        return (
            len(self.pages),
            len(self.observed),
            len(self.links),
            len(self.frames),
            max(self.links.values()),
            max(self.frames.values()),
            *(self.outcomes[i] for i in range(5)),
            *sums,
        )


def save_aggregates(path: Path, data: dict[tuple[str, str], Aggregate]) -> None:
    """Write counts as simple integers so all differences can be recomputed."""
    with path.open("w", encoding="utf-8") as out:
        print(
            "policy",
            "section",
            "pages",
            "placements",
            "links",
            "frames",
            "max_link",
            "max_frame",
            *OUTCOMES,
            *Check._fields[1:],
            sep="\t",
            file=out,
        )
        for (name, label), stats in sorted(data.items()):
            print(name, label, *stats.counts(), sep="\t", file=out)


type Policies = dict[str, dict[int, Check]]


def comparisons(path: Path, policies: Policies) -> None:
    """Hold the articles fixed, counting no action as making no change."""
    zero = Check(
        0,
        y_near=False,
        x_near=False,
        y_wide=False,
        x_wide=False,
        y_full=False,
        x_full=False,
    )
    main = policies["joint"]
    with path.open("w", encoding="utf-8") as out:
        print(
            "other",
            "shared",
            "joint_only",
            "other_only",
            "y_net",
            "improved",
            "worse",
            "place_net",
            "improved_place",
            "worse_place",
            sep="\t",
            file=out,
        )
        for name, other in sorted(policies.items()):
            pages = main.keys() | other.keys()
            pairs = [(main.get(i, zero), other.get(i, zero)) for i in pages]
            gain = [a.gain - b.gain for a, b in pairs]
            keep = [a.placed - b.placed for a, b in pairs]
            print(
                name,
                len(main.keys() & other.keys()),
                len(main.keys() - other.keys()),
                len(other.keys() - main.keys()),
                sum(gain),
                sum(v > 0 for v in gain),
                sum(v < 0 for v in gain),
                sum(keep),
                sum(v > 0 for v in keep),
                sum(v < 0 for v in keep),
                sep="\t",
                file=out,
            )


def isolated(
    actions: Path, scores: Path, rows: list[Article], dictionary: list[Entry]
) -> None:
    """Check each proposed single change, including a complete-paragraph test."""
    prior = discovery_counts(dictionary)
    summary: defaultdict[tuple[str, str], Aggregate] = defaultdict(Aggregate)
    policies: defaultdict[str, dict[int, Check]] = defaultdict(dict)
    with (scores / "proposals.tsv").open("w", encoding="utf-8") as out:
        print("policy", "page", "k", "i", *Check._fields, sep="\t", file=out)
        for name, p in placements(actions / "one.tsv"):
            e = dictionary[p.k]
            a = rows[p.row]
            revised = written(a.ordinary, [p], dictionary)
            status = assess(a, e, p, revised)
            if p.row in policies[name]:
                raise ValueError("Multiple changes in one-change policy")
            policies[name][p.row] = status
            print(name, p.row, p.k, p.i, *map(int, status), sep="\t", file=out)
            summary[(name, "all")].include(p, e, a, status)
            if name == "joint":
                for label in sections(a, e, p, prior[p.k]):
                    summary[(name, label)].include(p, e, a, status)
    save_aggregates(scores / "changes.tsv", summary)
    if "joint" in policies:
        comparisons(scores / "policy.tsv", dict(policies))


def together(
    actions: Path, scores: Path, rows: list[Article], dictionary: list[Entry]
) -> None:
    """Require disjoint local changes to appear at their respective positions."""
    groups: defaultdict[int, list[Edit]] = defaultdict(list)
    for _, p in placements(actions / "together.tsv"):
        groups[p.row].append(p)
    with (
        (scores / "paragraphs.tsv").open("w", encoding="utf-8") as out,
        (actions / "paragraphs.tsv").open(encoding="utf-8") as pred,
    ):
        print(
            "page",
            "edits",
            "y",
            "x",
            "y_near",
            "x_near",
            "all_y",
            "all_near",
            "full_y",
            "full_x",
            sep="\t",
            file=out,
        )
        for line in pred:
            row, forecast = line.rstrip("\n").split("\t")
            i = int(row)
            a = rows[i]
            edits = groups.pop(i)
            revised = written(a.ordinary, edits, dictionary)
            if tuple(forecast.split()) != revised:
                raise ValueError("Changed article after publication")
            outcomes = [assess(a, dictionary[p.k], p, revised) for p in edits]
            yes = sum(c.status == 2 for c in outcomes)
            no = sum(c.status == 1 for c in outcomes)
            y = sum(c.y_near for c in outcomes)
            x = sum(c.x_near for c in outcomes)
            print(
                i,
                len(edits),
                yes,
                no,
                y,
                x,
                int(yes == len(edits)),
                int(y == len(edits)),
                int(revised == a.simple),
                int(a.equal),
                sep="\t",
                file=out,
            )
    if groups:
        raise ValueError("Missing complete paragraphs")


def evaluate(split: str, *, different: bool) -> None:
    """Read complete Simple answers after all local changes are fixed."""
    _, ledger = addresses(split, different=different)
    scores = ledger.with_suffix(".scores")
    scores.mkdir(exist_ok=True)
    rows = articles(split, different=different)
    dictionary = entries(OUT / "exchanges.tsv")
    actions = ledger.with_suffix(".actions")
    isolated(actions, scores, rows, dictionary)
    together(actions, scores, rows, dictionary)
    print("Saved", scores / "changes.tsv", scores / "paragraphs.tsv")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=FILES)
    parser.add_argument("--different", action="store_true")
    args = parser.parse_args()
    evaluate(args.split, different=args.different)
