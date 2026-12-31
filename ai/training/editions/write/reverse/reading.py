"""Mask equivalent counts of changes in new and disjoint reading tasks."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import groupby
from typing import TYPE_CHECKING

from ai.training.corpus.editions.overlap import flagged
from ai.training.editions.write.reading import (
    Item,
    adjudicate,
    code,
    packets,
    sample,
    votes,
)
from ai.training.editions.write.reverse.choose import Plan, words
from ai.training.editions.write.reverse.drafts import DATA, HERE, checked
from ai.training.editions.write.run import END, Direction

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.editions.write.reading import Entry
    from ai.training.editions.write.run import Seq

ROOT = DATA / "blind"
VOTES = HERE / "ballots.tsv"
DIRECTIONS = (
    Direction("asv", "bsb"),
    Direction("bsb", "asv"),
    Direction("bbe", "ylt"),
    Direction("ylt", "bbe"),
    Direction("dby", "web"),
    Direction("web", "dby"),
)
ARMS = ("full", "share", "all", "reference")
BATCH = 64


@dataclass(frozen=True)
class Case:
    """An unprompted passage shared by the four available rewrites."""

    direction: Direction
    row: int
    source: Seq
    responses: dict[str, Seq]

    @property
    def key(self) -> str:
        """One unambiguous key per original address across all packets."""
        return f"return-{self.direction.name}-{self.row}"

    def items(self) -> Iterator[Item]:
        """Display exact duplicates once and keep method names out of packets."""
        style = "earlier" if self.direction.b in {"asv", "dby", "ylt"} else "current"
        by_line: dict[str, list[str]] = defaultdict(list)
        for name in ARMS:
            reply = self.responses[name]
            if reply[-1] != END or END in reply[:-1]:
                raise ValueError("Incomplete proposal")
            line = "\t".join(
                (style, " ".join(self.source[:-1]), "-", " ".join(reply[:-1]))
            )
            by_line[line].append(name)
        for line, names in by_line.items():
            yield Item(self.key, self.key, tuple(names), line)


def eligible(direction: Direction, exclude: set[int]) -> Iterator[Case]:
    """Require a decision between at least two new lexical Masses on both sides."""
    data = zip(checked(direction, "test"), direction.examples("test"), strict=True)
    for i, ((item, back), (a, b)) in enumerate(data):
        if i in exclude or len(a) < 12:
            continue
        if item.source != (*a, END):
            raise ValueError("Address mismatch")
        plan = Plan.prepare(i, item, back)
        sel = plan.select()
        if sel["full"] == sel["share"]:
            continue
        responses = {name: plan.compose(sel[name]) for name in ARMS[:-1]}
        x, y = (
            Counter(w for w in words(responses[m]) if w not in a)
            for m in ("full", "share")
        )
        if x.total() != y.total():
            raise ValueError("Noncomparable proposals")
        if min(len(x), len(y)) < 2 or x == y:
            continue
        responses["reference"] = (*b, END)
        yield Case(direction, i, item.source, responses)


def cases() -> Iterator[Case]:
    """Keep addresses disjoint from earlier readings and each other."""
    exclude = (
        flagged("test") | flagged("test", "dev") | {t.row for _, t in sample("test")}
    )
    for d in DIRECTIONS:
        pool = sorted(eligible(d, exclude), key=lambda c: code(c.key))
        if len(pool) < BATCH:
            raise ValueError("Too few differences")
        for case in pool[:BATCH]:
            yield case
            exclude.add(case.row)


def prepare(entries: list[Entry]) -> None:
    """Use a fresh masked packet for each independent session."""
    ROOT.mkdir(parents=True, exist_ok=True)
    for name, group in groupby(entries, lambda e: e.packet):
        with (ROOT / f"{name}.txt").open("w", encoding="utf-8") as f:
            for r in group:
                print(r.token, r.display.line, sep="\t", file=f)
    print(len({e.packet for e in entries}), "packets", len(entries), "displays")


def collect(entries: list[Entry]) -> None:
    """Collect only the assigned replies and reject missing or duplicate votes."""
    with VOTES.open("w", encoding="utf-8") as f:
        for name, group in groupby(entries, lambda e: e.packet):
            answers = votes(ROOT / f"{name}.votes")
            for r in group:
                print(r.token, answers.pop(r.token), sep="\t", file=f)
            if answers:
                raise ValueError("Unexpected answer")


def score(prompts: list[Case], entries: list[Entry]) -> None:
    """Require both readings on each criterion and count paired gains and losses."""
    labels = adjudicate(entries, votes(VOTES))
    table: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    for c in prompts:
        results = {}
        for name in ARMS:
            p = table[(c.direction.name, name)]
            x, y = (labels[(c.key, name, k)] for k in ("a", "b"))
            p["n"] += 1
            p["exact"] += c.responses[name] == c.responses["reference"]
            for i, criterion in enumerate(("flow", "same", "style")):
                p[criterion] += x[i] == y[i] == "1"
                p["d_" + criterion] += x[i] != y[i]
            results[name] = {"both": x[:2] == y[:2] == "11", "all": x == y == "111"}
        for k in ("both", "all"):
            for name in ARMS:
                p = table[(c.direction.name, name)]
                p[k] += results[name][k]
                p[k + "_up"] += results["full"][k] and not results[name][k]
                p[k + "_down"] += results[name][k] and not results["full"][k]
    headings = (
        "n",
        "exact",
        "flow",
        "same",
        "style",
        "both",
        "all",
        "both_up",
        "both_down",
        "all_up",
        "all_down",
        "d_flow",
        "d_same",
        "d_style",
    )
    print("direction", "method", *headings, sep="\t")
    for key, counts in table.items():
        print(*key, *(counts[h] for h in headings), sep="\t")


def run(action: str) -> None:
    """Reconstruct the sample and masked assignments before scoring."""
    prompts = list(cases())
    entries = list(packets([item for c in prompts for item in c.items()]))
    if len({e.token for e in entries}) != len(entries):
        raise ValueError("Repeated response token")
    if action == "prepare":
        prepare(entries)
    elif action == "gather":
        collect(entries)
    else:
        score(prompts, entries)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare", "gather", "score"])
    run(parser.parse_args().action)
