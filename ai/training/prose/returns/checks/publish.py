"""Collect the checked reports as tab-separated tables without opening any corpus."""

from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass, field
from pathlib import Path

from ai.training.prose.returns.checks.grouping import DEST

RUNS = ("pilot", "introductions", "dev", "test")
FIELDS = "data split order"
type Counts = tuple[int, int, int]
type Trial = tuple[str, str, str]


def lines(name: str) -> list[str]:
    """Read one completed text report."""
    rows = (DEST / name).read_text(encoding="utf-8").splitlines()
    if not rows:
        raise ValueError(("Missing output", name))
    return rows


@dataclass
class Table:
    """Require field names and counts to stay constant across the runs."""

    rows: list[str] = field(default_factory=list)

    def extend(self, header: str, prefix: str, records: list[str]) -> None:
        """Use the first run's column order for every subsequent run."""
        names = header.split()
        if not self.rows:
            self.rows.append("\t".join(names))
        if self.rows[0].split() != names:
            raise ValueError(("Changed header", header))
        for line in records:
            row = prefix.split() + line.split()
            if len(row) != len(names):
                raise ValueError(("Field count", row))
            self.rows.append("\t".join(row))

    def save(self, path: Path) -> None:
        """Write one header and all the supplied records."""
        path.write_text("\n".join(self.rows) + "\n", encoding="utf-8")


def check_exposure(paired: list[str], support: list[str], novelty: list[str]) -> None:
    """Recover the same novel gains and losses under the stricter exposure partition."""
    original: dict[Trial, tuple[int, int]] = {}
    for row in paired[3:]:
        voice, a, b, *counts = row.split()
        if counts:
            original[(voice.removesuffix("s"), a, b)] = (int(counts[8]), int(counts[9]))
    for r in csv.DictReader(support, delimiter="\t"):
        key = (
            r["voice"],
            r["before"].removesuffix("_first"),
            r["after"].removesuffix("_first"),
        )
        pair = (int(r["new+"]), int(r["new-"]))
        if original.setdefault(key, pair) != pair:
            raise ValueError(("Different novel support score", key, pair))
    separate: dict[Trial, dict[str, Counts]] = {}
    for r in csv.DictReader(novelty, delimiter="\t"):
        key = (r["voice"], r["before"], r["after"])
        separate.setdefault(key, {})[r["scope"]] = (
            int(r["opportunities"]),
            int(r["gained"]),
            int(r["lost"]),
        )
    for key, group in separate.items():
        if key in original and original[key] != group["new"][1:]:
            raise ValueError(("Novel total disagreement", key, group))
        for i, value in enumerate(group["new"]):
            unseen = group["prompt_new"][i]
            if (
                value != unseen + group["prompt_contains"][i]
                or max(group["article_new"][i], group["clear_prompt_new"][i]) > unseen
            ):
                raise ValueError(("Inconsistent exposure counts", key, group))


class Summary:
    """Combine results of the two site orders without changing the counts."""

    def __init__(self) -> None:
        """Start with the hidden-ending challenge and the six comparison tables."""
        self.audit = [
            *lines("words.txt"),
            "",
            "Pilot truncation and replacement",
            *lines("boundaries.txt"),
        ]
        self.events = Table()
        self.contrasts = Table()
        self.mergers = Table()
        self.changes = Table()
        self.support = Table()
        self.novelty = Table()

    def supporting(self, name: str) -> None:
        """Join the two follow-up reports after checking their common counts."""
        tag = "witnesses/" + name
        self.audit.extend(["", *lines(tag + ".issue")])
        if name != "introductions":
            self.audit.extend(lines(tag + ".check"))
        support = lines(tag + ".tsv")
        novelty = lines(tag + ".novelty.tsv")
        check_exposure(lines(name + ".txt"), support, novelty)
        self.support.extend(support[0], "", support[1:])
        self.novelty.extend(novelty[0], "", novelty[1:])

    def collect(self, name: str, order: str) -> None:
        """Check that each paired report comes with a matching independent recount."""
        tag = name + (".reverse" if order == "reverse" else "")
        heading, events, keys, *paired = lines(tag + ".txt")
        data, split, _, total, _, sixes = heading.split()
        self.audit.extend(
            ["", heading + " " + order, *lines(tag + ".issue"), *lines(tag + ".audit")]
        )
        if order == "forward" and name != "introductions":
            for kind in ("one", "three"):
                self.audit.extend(lines(f"{name}.{kind}.details"))
        prefix = f"{data} {split} {order}"
        self.events.extend(
            FIELDS + " " + events, prefix, [r for r in paired if len(r.split()) == 3]
        )
        self.contrasts.extend(
            FIELDS + " openings six " + keys,
            f"{prefix} {total} {sixes}",
            [r for r in paired if len(r.split()) > 3],
        )
        confirmed, groups, *rows = lines(tag + ".coalitions")
        if confirmed != heading:
            raise ValueError(("Mismatched denominator", tag))
        if order == "reverse":
            k = rows.index("grouping forward reverse affected_sixes")
            self.changes.extend(
                "data split " + rows[k], f"{data} {split}", rows[k + 1 :]
            )
            rows = rows[:k]
        self.mergers.extend(FIELDS + " " + groups, prefix, rows)

    def write(self, path: Path) -> None:
        """Keep all exported files human-readable."""
        path.mkdir(exist_ok=True, parents=True)
        (path / "audit.txt").write_text("\n".join(self.audit) + "\n", encoding="utf-8")
        self.events.save(path / "indicators.tsv")
        self.contrasts.save(path / "comparisons.tsv")
        self.mergers.save(path / "groups.tsv")
        self.changes.save(path / "precedence.tsv")
        self.support.save(path / "support.tsv")
        self.novelty.save(path / "novelty.tsv")


def export(through: str, output: Path) -> None:
    """Publish the complete runs up to the selected partition."""
    result = Summary()
    for name in RUNS[: RUNS.index(through) + 1]:
        if name != "test":
            result.audit.extend(
                ["", *lines(("full" if name == "dev" else name) + ".verify")]
            )
        for order in ("forward", "reverse"):
            result.collect(name, order)
        result.supporting(name)
    result.write(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--through", choices=RUNS, required=True)
    parser.add_argument("--output", type=Path, default=DEST / "summary")
    args = parser.parse_args()
    export(args.through, args.output)
