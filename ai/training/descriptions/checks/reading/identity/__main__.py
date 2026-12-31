"""Issue a further reading of labels for closely matched articles."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.checks.reading.draw import draw as original
from ai.training.descriptions.checks.reading.draw import exchange
from ai.training.descriptions.checks.reading.identity.draw import LIMIT, draw
from ai.training.descriptions.checks.reading.identity.packets import assign, material
from ai.training.descriptions.checks.reading.identity.ratings import (
    collect,
    combine,
    recover,
)
from ai.training.descriptions.checks.reading.identity.score import tables
from ai.training.descriptions.checks.reading.inputs import HERE, HOUSE, read, sources
from ai.training.descriptions.checks.reading.packets import seal
from ai.training.descriptions.checks.reading.validate import validate

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.descriptions.checks.reading.identity.draw import Pair
    from ai.training.descriptions.checks.reading.identity.packets import Ticket


def verify_frame(pair: Pair) -> None:
    """Check label positions and literal evidence before any card leaves the study."""
    a, b = pair.sides()
    x, y = a.label.split(), b.label.split()
    gap = pair.words.index("")
    if x[gap] == y[gap]:
        raise ValueError("No difference in published descriptions")
    x[gap] = y[gap] = ""
    if tuple(x) != pair.words or tuple(y) != pair.words:
        raise ValueError("More than one changed position")
    prose = [set(s.text.casefold().split()) for s in (a, b)]
    expected = int(pair.name != "absent")
    for j, article in enumerate((a, b)):
        words = set(article.label.split())
        margin = len(words & prose[j]) - len(words & prose[1 - j])
        if margin != expected:
            raise ValueError("Different amount of literal evidence from design")
    c = pair.contrast
    if c.left < 1 or c.right < 1 or c.span() < (6 if pair.name == "additional" else 4):
        raise ValueError("Too few shared positions")


class Study(NamedTuple):
    """Recreate every article contrast and anonymous ticket from prepared data."""

    pairs: list[Pair]
    groups: list[list[Ticket]]

    def pools(self) -> str:
        """Report achieved coverage and distributions of aligned positions."""
        fields = ["panel\trequested\tpairs\tmin_span\tmax_span\tspan_sum\n"]
        for name in ("visible", "absent", "additional"):
            counts = [p.contrast.span() for p in self.pairs if p.name == name]
            fields.append(
                f"{name}\t{LIMIT}\t{len(counts)}\t{min(counts, default=0)}\t{max(counts, default=0)}\t{sum(counts)}\n"
            )
        return "".join(fields)

    def manifest(self, work: Path, *, check: bool) -> str:
        """Compile and seal all masked displays with their private mapping."""
        counts = Counter(p.name for p in self.pairs)
        if counts["visible"] != counts["absent"] or any(
            n > LIMIT for n in counts.values()
        ):
            raise ValueError("Unexpected panel sizes")
        for pair in self.pairs:
            verify_frame(pair)
        return seal(work, material(self.pairs, self.groups), check=check)

    def score(self, data: str) -> dict[str, str]:
        """Check the entire archive before restoring orientations and scoring."""
        ratings = recover(self.groups, data)
        items = combine(self.pairs, self.groups, ratings)
        return tables(items, self.groups, ratings)


def prepare(split: str) -> Study:
    """Reserve all articles and foil sources in the first exercise."""
    rows = list(read(split))
    selected, _, used = original(split, rows)
    pairs = draw(split, rows, exchange(split, rows, selected, used))
    return Study(pairs, assign(split, pairs))


def run(split: str, stage: str) -> None:
    """Store article data in the ignored folder and preserve anonymous responses."""
    folder = HOUSE / "identity" / split
    inputs = sources(split)
    seal(folder, [("inputs.sha256", inputs)], check=stage != "issue")
    study = prepare(split)
    manifest = study.manifest(folder, check=stage != "issue")
    print(study.pools(), end="")
    print("packets", len(study.groups), "judgments", sum(map(len, study.groups)))
    seal(folder, [("packets.sha256", manifest)], check=stage != "issue")
    if stage == "issue":
        return
    archive = HERE / "identity" / "results" if split == "test" else folder / "results"
    if stage == "record":
        if not validate(folder, range(len(study.groups)), identity=True):
            raise ValueError("Incomplete or changed ratings")
        ratings = collect(study.groups, folder)
    else:
        ratings = (archive / "ratings.tsv").read_text(encoding="utf-8")
    reports = study.score(ratings)
    files = {
        "packets.sha256": manifest,
        "inputs.sha256": inputs,
        "pools.tsv": study.pools(),
        "ratings.tsv": ratings,
        **reports,
    }
    seal(archive, files.items(), check=stage == "replay")
    print(reports["pairs.tsv"], end="")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("split", choices=("dev", "test"))
    p.add_argument("stage", choices=("issue", "record", "replay"))
    args = p.parse_args()
    run(args.split, args.stage)
