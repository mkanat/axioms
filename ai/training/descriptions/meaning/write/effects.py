"""Ask what happened at the changed role and at its displaced neighbors."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.meaning.reserve import strict_pair
from ai.training.descriptions.meaning.write.input import output, source
from ai.training.descriptions.meaning.write.score import (
    contains,
    release,
    text_table,
)

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

    from ai.training.descriptions.meaning.write.score import Release, Table, Words

type Trace = dict[str, str]
type Pair = tuple[str, str]


def records(path: Path) -> Iterator[Trace]:
    """Apply the header to every following record."""
    with path.open(encoding="utf-8") as f:
        yield from csv.DictReader(f, delimiter="\t")


class Relationship(NamedTuple):
    """The spelling used in prose and the spelling written instead."""

    x: Words
    y: Words
    other: Words

    @property
    def strict(self) -> bool:
        """No run of three letters in common, even ignoring spaces."""
        return strict_pair("".join(self.x), "".join(self.y))

    @property
    def longer(self) -> bool:
        """One or both of the two intervals occupies several positions."""
        return max(len(self.x), len(self.y)) > 1

    @classmethod
    def from_trace(cls, row: Trace) -> Relationship:
        """To isolate the intervention use X or, if available, the original target."""
        x = tuple(row["x"].split())
        y = tuple(row["y"].split())
        return cls(x, y, tuple(row["other_y"].split()) if "other_y" in row else x)


class Trial(NamedTuple):
    """Match a reply with an intervention retaining the original neighbors."""

    full: Words
    proposed: Words
    fixed: Words
    cut: int
    row: Trace

    @property
    def key(self) -> Pair:
        """Locate the partnership in the earlier elections."""
        return self.row["x"], self.row["y"]

    def moved(self) -> list[int]:
        """Absolute positions of all differences in the emitted tail."""
        return [
            i
            for i, (u, v) in enumerate(
                zip(self.proposed, self.fixed, strict=True), start=self.cut
            )
            if u != v
        ]

    def scores(self) -> Counter[str]:
        """Exact paired outcomes at the interval, at moved words and at End."""
        q = int(self.row["q"])
        h = Relationship.from_trace(self.row)
        c: Counter[str] = Counter()
        target = self.full[self.cut :]
        c["requests"] += 1
        c["exact"] += self.proposed == target
        c["same_neighbors"] += self.fixed == target
        c["next"] += self.proposed[:1] == target[:1]
        c["fixed_next"] += self.fixed[:1] == target[:1]
        if q >= self.cut:
            if self.proposed[q - self.cut : q - self.cut + len(h.y)] != h.y:
                raise ValueError("Changed role not found at the issued coordinate")
            c["future_roles"] += 1
            c["role_anywhere"] += contains(target, h.y)
            c["role_at"] += self.full[q : q + len(h.y)] == h.y
            c["alternative_at"] += self.full[q : q + len(h.other)] == h.other
            c["next_role"] += q == self.cut
            c["next_word"] += q == self.cut and self.proposed[:1] == target[:1]
            c["next_other"] += q == self.cut and h.other[:1] == target[:1]
        changed = self.moved()
        c["changed"] += bool(changed)
        for i in changed:
            if q <= i < q + len(h.y):
                raise ValueError("A role changed during position transport")
            c["moves"] += 1
            value = self.full[i] if i < len(self.full) else None
            hit = self.proposed[i - self.cut] == value
            c["move_hit"] += hit
            c["fixed_hit"] += self.fixed[i - self.cut] == value
            if int(self.row["new"]) & (1 << i):
                c["unknown"] += 1
                c["unknown_hit"] += hit
        return c

    def groups(self, stage: int, *, novel: bool) -> Iterator[str]:
        """Separate prior evidence, lexical overlap and support for positioning."""
        h = Relationship.from_trace(self.row)
        yield "all"
        yield f"stage{stage}"
        if stage >= 2:
            yield "later"
            if h.strict:
                yield "later_strict"
        if h.strict:
            yield "strict"
        if h.longer:
            yield "longer"
        if len(h.other) == len(h.y):
            yield "equal_width"
        else:
            yield "different_width"
        if "other_x" in self.row:
            same = len(h.other) == len(h.y) and len(self.row["other_x"].split()) == len(
                h.x
            )
            yield "both_equal_widths" if same else "either_different_width"
        if novel:
            yield "novel_reference"
        if self.moved():
            yield "changes"
        if int(self.row["new"]) >> self.cut:
            yield "unknown"
        yield from self.support()

    def support(self) -> Iterator[str]:
        """Describe confirmation by different examples and outside contacts."""
        if not int(self.row["donors"]):
            yield "no_same_examples"
        if int(self.row["votes"]) > 1:
            yield "multiple"
        if int(self.row["both"]):
            yield "two_sides"
        if not int(self.row["agree"]):
            yield "no_contacts"
        if "varied" in self.row:
            positions = int(self.row["edits"]) >> self.cut
            varied = int(self.row["varied"]) >> self.cut
            if positions and positions & varied == positions:
                yield "verified_changes"


def observations(ref: Release, root: Path, mode: str) -> Iterator[Trial]:
    """Only primary and fixed traces with a released target are compared."""
    same = root.name == "answers"
    path = "main" if same else "cross"
    fixed = ref.load(root / ("fixed.tsv" if same else "frozen.tsv"), mode)
    replies = ref.load(root / (path + ".tsv"), mode)
    for row in records(root / (path + ".trace")):
        i, k = int(row["page"]), int(row["cut"])
        if not ref.refs[i]:
            continue
        yield Trial(ref.refs[i], replies.pop((i, k)), fixed.pop((i, k)), k, row)
    if replies or fixed:
        raise ValueError("A reply lacks an observation trace")


def analyze(root: Path, ref: Release, mode: str, stages: dict[Pair, int]) -> None:
    """Keep every subgroup, even one containing no successes."""
    summary: Table = []
    for name in ("answers", "cross"):
        if not (root / name).is_dir():
            continue
        tally: dict[str, Counter[str]] = defaultdict(Counter)
        for item in observations(ref, root / name, mode):
            results = item.scores()
            for label in item.groups(stages[item.key], novel=item.full not in ref.seen):
                tally[label].update(results)
        for label, c in sorted(tally.items()):
            summary.append(
                {
                    "group": name,
                    "scope": label,
                    **{
                        key: c[key]
                        for key in (
                            "requests",
                            "exact",
                            "same_neighbors",
                            "next",
                            "fixed_next",
                            "future_roles",
                            "role_anywhere",
                            "role_at",
                            "alternative_at",
                            "next_role",
                            "next_word",
                            "next_other",
                            "changed",
                            "moves",
                            "move_hit",
                            "fixed_hit",
                            "unknown",
                            "unknown_hit",
                        )
                    },
                }
            )
    if summary:
        text_table(root / "effects.tsv", summary)


def report(
    split: str, ratios: Iterable[int], modes: Iterable[str], *, pilot: bool
) -> None:
    """Attach the first election stage at scoring time."""
    ref = release(split, pilot=pilot)
    stages = {
        (r["source"], r["target"]): int(r["pass"])
        for r in records(source(pilot=pilot) / "edges.tsv")
        if r["chosen"] == "1"
    }
    for mode in modes:
        for ratio in ratios:
            root = output(pilot=pilot) / (split + "." + mode) / str(ratio)
            analyze(root, ref, mode, stages)


def main() -> None:
    """Summarize actual interventions at words and intervals."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument(
        "--mode", nargs="+", choices=("blank", "prefix"), default=("blank", "prefix")
    )
    parser.add_argument("--ratio", nargs="+", type=int, default=(128,))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    report(args.split, args.ratio, args.mode, pilot=args.pilot)


if __name__ == "__main__":
    main()
