"""Inspect every proposed two-block placement before choosing one answer."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.meaning.write.effects import Relationship, records
from ai.training.descriptions.meaning.write.input import output, source
from ai.training.descriptions.meaning.write.score import contains, release, text_table

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.descriptions.meaning.write.effects import Pair, Trace
    from ai.training.descriptions.meaning.write.score import Release, Table, Words


class Placement(NamedTuple):
    """An issued pair of intervals in the order predicted at the first role."""

    x: Words
    y: Words
    other: Words
    literal: Words
    mirror: Words
    left: bool

    def arrange(self, a: Words, b: Words) -> Words:
        """Put the first partner on its elected side of the second one."""
        return a + b if self.left else b + a

    @property
    def answer(self) -> Words:
        """Whole proposed answer."""
        return self.arrange(self.y, self.other)

    @classmethod
    def from_trace(cls, row: Trace) -> Placement:
        """Keep signs and all words within multiword intervals in original order."""
        other = tuple(row["other"].split())
        return cls(
            tuple(row["x"].split()),
            tuple(row["y"].split()),
            other,
            tuple(row["second"].split()) or other,
            tuple(row["mirror"].split()),
            int(row["dy"]) < 0,
        )

    def score(self, target: Words) -> Counter[str]:
        """Every reversal and substitution has exactly the original opportunity."""
        c: Counter[str] = Counter()
        c["proposed"] += 1
        for label, words in (
            ("answer", self.answer),
            ("reversed", self.arrange(self.other, self.y)),
            ("copy", self.arrange(self.x, self.other)),
            ("unchanged", self.arrange(self.y, self.literal)),
        ):
            c[label] += contains(target, words)
            c[label + "_exact"] += target == words
        if self.mirror:
            c["mirrored"] += 1
            c["correct"] += c["answer"]
            c["opposite"] += contains(target, self.arrange(self.y, self.mirror))
        return c


def groups(row: Trace, stages: dict[Pair, int], unseen: set[str]) -> Iterator[str]:
    """Separate single and doubled changes and preserve nested tests of order."""
    kind = row["kind"]
    yield "all"
    if kind != "literal":
        yield "two_changes"
        if kind != "both" or int(row["dx"]) > 0:
            yield "two_unordered"
        if kind in {"agreed", "both"}:
            yield "two_agree_order"
        if kind == "both":
            yield "two_agree_order_distance"
            if int(row["dx"]) > 0:
                yield "two_agree_order_distance_unordered"
    else:
        yield "one_change"
        if row["other"] in unseen:
            yield "one_unknown"
        if row["mirror"]:
            yield "one_reversible"
    if int(row["a"]) * 32 >= int(row["exposure"]):
        yield "substantial"
    if stages[(row["x"], row["y"])] >= 2:
        yield "later"
    relationship = Relationship.from_trace(row)
    if relationship.strict:
        yield "strict"
    if relationship.longer:
        yield "longer"


def analyze(base: Path, ref: Release, stages: dict[Pair, int]) -> None:
    """Report both opportunities and pages. One page can have many placements."""
    with (base.parent / "additional").open(encoding="utf-8") as f:
        unknown = {row.rstrip("\n") for row in f}
    counts: dict[str, Counter[str]] = defaultdict(Counter)
    opportunities: dict[str, set[int]] = defaultdict(set)
    successes: dict[str, set[int]] = defaultdict(set)
    complete: dict[str, set[int]] = defaultdict(set)
    for row in records(base / "compose/possibilities.tsv"):
        i = int(row["page"])
        target = ref.refs[i]
        if not target:
            continue
        observation = Placement.from_trace(row).score(target)
        for label in groups(row, stages, unknown):
            counts[label].update(observation)
            opportunities[label].add(i)
            if observation["answer"]:
                successes[label].add(i)
            if observation["answer_exact"]:
                complete[label].add(i)
    results: Table = []
    for label, c in sorted(counts.items()):
        results.append(
            {
                "scope": label,
                "articles": len(opportunities[label]),
                "any_match": len(successes[label]),
                "any_exact": len(complete[label]),
                **{
                    k: c[k]
                    for k in (
                        "proposed",
                        "answer",
                        "reversed",
                        "copy",
                        "unchanged",
                        "answer_exact",
                        "reversed_exact",
                        "copy_exact",
                        "unchanged_exact",
                        "mirrored",
                        "correct",
                        "opposite",
                    )
                },
            }
        )
    text_table(base / "placements.tsv", results)


def main() -> None:
    """Summarize the released development or test projections."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--ratio", type=int, nargs="+", default=(128,))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    ref = release(args.split, pilot=args.pilot)
    stages = {
        (row["source"], row["target"]): int(row["pass"])
        for row in records(source(pilot=args.pilot) / "edges.tsv")
        if row["chosen"] == "1"
    }
    for ratio in args.ratio:
        root = output(pilot=args.pilot) / (args.split + ".blank") / str(ratio)
        analyze(root, ref, stages)


if __name__ == "__main__":
    main()
