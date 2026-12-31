"""Compare proposed headings with the supplied titles in the same training rows."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.boundaries.run import SOURCE
from ai.training.definitions.run import name
from ai.training.inferred.compare import marker
from ai.training.inferred.prepare import OUT

if TYPE_CHECKING:
    from pathlib import Path


def shapes(source: Path, folder: Path) -> dict[str, Counter[str]]:
    """Keep empty, long and ineligible headings in the counts."""
    groups: dict[str, Counter[str]] = defaultdict(Counter)
    with (
        (source / "train.titles").open(encoding="utf-8") as supplied,
        (source / "train.txt").open(encoding="utf-8") as leads,
        (folder / "edge" / "train.titles").open(encoding="utf-8") as proposed,
        (folder / "rotated" / "train.titles").open(encoding="utf-8") as noise,
    ):
        for reference_line, lead, proposal_line, shuffled in zip(
            supplied, leads, proposed, noise, strict=True
        ):
            title = reference_line.rstrip("\n")
            heading = proposal_line.rstrip("\n")
            short = name(heading)
            reference = name(title)
            following = marker(lead, heading) if heading else "abstain"
            width = min(5, len(heading.split()))
            for group in ("all", following, f"width {width}"):
                counts = groups[group]
                counts["rows"] += 1
                counts["supplied"] += bool(reference)
                counts["answered"] += bool(heading)
                counts["full"] += (
                    bool(heading) and heading.casefold() == title.casefold()
                )
                counts["eligible"] += bool(short)
                counts["matched"] += bool(short) and short == reference
            groups["all"]["rotated matches"] += bool(reference) and (
                name(shuffled.rstrip("\n")) == reference
            )
    return groups


if __name__ == "__main__":
    for label, scores in shapes(SOURCE, OUT).items():
        print(label, dict(scores))
