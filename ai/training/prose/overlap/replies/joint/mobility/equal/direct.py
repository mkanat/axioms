"""Compare movement after requiring every direct positional observation to agree."""

from __future__ import annotations

import argparse
from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT
from ai.training.prose.overlap.pairs.audit import read
from ai.training.prose.overlap.pairs.prepare import SIX
from ai.training.prose.overlap.replies.joint.depth.report import (
    SHAPES,
    observations,
)
from ai.training.prose.overlap.replies.joint.depth.run import EARLIER
from ai.training.prose.overlap.replies.joint.mobility.equal.report import (
    METRICS,
    Counts,
    trials,
)
from ai.training.prose.overlap.replies.joint.mobility.equal.run import directory
from ai.training.prose.overlap.replies.joint.mobility.report import PAIRS

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.overlap.replies.joint.depth.report import (
        Evidence,
    )
    from ai.training.prose.overlap.replies.joint.mobility.equal.report import (
        Trial,
    )


class Direct(NamedTuple):
    """One strict comparison with all 31 support decisions for each answer."""

    item: Trial
    evidence: Evidence

    def outcome(self) -> str:
        """Name each outcome by the author's actual next Mass."""
        q = self.item.question
        return "issued" if q.own else "rival" if q.other else "neither"

    def validate(self) -> None:
        """Verify that both original requests and all their smaller positions agree."""
        e = self.evidence
        q = self.item.question
        if (q.request, q.method, q.sparse) != (
            e.choice.request,
            e.choice.writer,
            e.choice.sparse,
        ):
            raise ValueError("Incorrect proposal match")
        if not e.paired():
            raise ValueError("Missing signed position")
        for a in (e.issued, e.rival):
            mask = sum(
                1 << i
                for i, (x, y) in enumerate(PAIRS)
                if a & (1 << SHAPES.index((x, y, 5)))
            )
            if mask != self.item.shared:
                raise ValueError("Inconsistent shared triple observations")

    def panels(self) -> Iterator[str]:
        """Separate identical sets with full support from those with some absences."""
        e = self.evidence
        q = self.item.question
        if e.issued == e.rival:
            labels = (
                "same",
                "full" if e.issued == (1 << len(SHAPES)) - 1 else "partial",
            )
        else:
            labels = ("different",)
        for label in labels:
            yield label
            if q.lexical:
                yield label + "_lexical"
            if q.sparse:
                yield label + "_sparse"


def joined(work: Path, depth: Path) -> Iterator[Direct]:
    """Match two independently recorded streams in original request order."""
    words = iter(read(SIX, work / "words"))
    records = observations(depth)
    for item in trials(work):
        q = item.question
        for evidence in records:
            choice = evidence.choice
            if (q.method, q.request) == (choice.writer, choice.request):
                break
        else:
            raise ValueError("Missing direct observations")
        for proposal in (choice.issued, choice.rival):
            if next(words) != (*choice.left, proposal):
                raise ValueError("Incorrect origins or proposal")
        comparison = Direct(item, evidence)
        comparison.validate()
        yield comparison
    if next(words, None) is not None:
        raise ValueError("Unexpected additional proposal")


def comparisons(base: Path, split: str) -> Iterator[Direct]:
    """Get the two sealed sources for this split."""
    depth = base / "overlap" / "replies" / "joint" / "depth" / split
    return joined(directory(base, split), depth)


def report(base: Path, split: str) -> None:
    """Keep original shared triples across every restricted and unrestricted check."""
    rows: dict[tuple[str, str, str], Counts] = defaultdict(Counts)
    for pair in comparisons(base, split):
        item = pair.item
        keep = item.retained()
        values = item.compare(item.shared)
        for name in pair.panels():
            for outcome in ("all", pair.outcome()):
                row = rows[(EARLIER[item.question.method], name, outcome)]
                row.add(item.shared, keep, values)
    print("writer panel correct n shared kept empty", *METRICS)
    for labels, counts in sorted(rows.items()):
        print(*labels, *counts.fields())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    args = parser.parse_args()
    report(ROOT / "prose", args.split)
