"""Verify the raw ledgers and retain compact numeric tables without publishing any corpus text."""

from __future__ import annotations

import argparse
import csv
import hashlib
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.descriptions.expand import inputs, panel, seat, verify
from ai.training.descriptions.expand.occupied import learn, surfaces
from ai.training.descriptions.expand.passages import study
from ai.training.descriptions.expand.slots import issue

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable

type Record = dict[str, str]
type Group = tuple[str, Path]
type Filter = Callable[[Record], bool]
HERE = inputs.HERE / "results"


def important(r: Record) -> bool:
    """Keep the full main ballot and paired comparisons in each subgroup."""
    return r["group"] == "all" or r["method"] in {"plain", "reciprocal"}


def key_methods(r: Record) -> bool:
    """Separate all methods in the primary group, then specific controls elsewhere."""
    return r["group"] == "eligible" or r["method"] in {
        "prior",
        "cross",
        "inside",
        "common",
        "prose",
        "opposite",
        "reverse",
        "reciprocal",
    }


def all_rows(_row: Record) -> bool:
    """Retain a small table in full."""
    return True


def digest(path: Path) -> str:
    """Use exact file bytes."""
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def keep(
    dest: Path, inputs_: Iterable[Group], field: str, include: Filter = all_rows
) -> None:
    """Join comparable raw reports, adding the cut or training selection."""
    columns: list[str] = []
    with dest.open("w", encoding="utf-8", newline="") as stream:
        out = csv.writer(stream, delimiter="\t", lineterminator="\n")
        for key, path in inputs_:
            with path.open(encoding="utf-8") as source:
                items = csv.DictReader(source, delimiter="\t")
                if not items.fieldnames:
                    raise ValueError(path)
                if not columns:
                    columns = list(items.fieldnames)
                    out.writerow((field, *columns))
                if columns != items.fieldnames:
                    raise ValueError("Incompatible columns")
                for row in items:
                    if include(row):
                        out.writerow((key, *(row[tag] for tag in columns)))


class Snapshot:
    """Separate inherited inputs from the locally generated ledgers and support tables."""

    def __init__(self, part: str) -> None:
        """Reserve one destination per study."""
        self.dest = HERE / part
        self.dest.mkdir(parents=True, exist_ok=True)
        self.part = part
        self.paths: set[Path] = set()

    def table(
        self, name: str, group: str, items: list[Group], include: Filter = all_rows
    ) -> None:
        """Retain a compact selection with digests of every contributing raw file."""
        self.paths.update(path for _, path in items)
        keep(self.dest / (name + ".tsv"), items, group, include)

    def articles(self) -> None:
        """Verify all campaign decisions without intermixing the two source splits."""
        root = inputs.WORK / self.part
        verify.report(root, self.dest / "requests.tsv")
        cuts = ["0", "2", "8"]
        for k in cuts:
            folder = root / k
            self.paths.update(
                folder / n
                for n in (
                    "input",
                    "swap",
                    "keys",
                    "unknown",
                    "primary.ledger",
                    "swap.ledger",
                    "new.examples",
                )
            )
            if k != "0":
                self.paths.update(
                    folder / n
                    for n in (
                        "groups",
                        "selected",
                        "drafts",
                        "return.prose",
                        "cycle.tsv",
                    )
                )
        self.paths.add(root / "8" / "masked.ledger")
        for name in ("effects", "exposure", "long", "recovery", "decisions"):
            which = cuts if name in {"effects", "exposure"} else cuts[1:]
            filter_ = all_rows
            if name == "effects":
                filter_ = important
            elif name == "decisions":

                def chosen(r: Record) -> bool:
                    return r["versus"] == "always" or (
                        r["method"] == "always" and r["versus"] == "base"
                    )

                filter_ = chosen
            self.table(
                name, "cut", [(k, root / k / (name + ".tsv")) for k in which], filter_
            )
        for model in seat.BASES:
            for suffix in ("", "_masked"):
                self.paths.update((root / "2" / (model + suffix)).glob("*.tsv"))
        for model in ("broad", "width_modal"):
            self.paths.add(root / "2" / (model + ".blind"))
        table = learn.ROOT / self.part
        self.paths.update(table.glob("*.tsv"))
        self.table(
            "statements",
            "selection",
            [(m, root / "2" / m / "effects.tsv") for m in seat.BASES]
            + [("occupied", table / "effects.tsv")],
            lambda r: r["group"] in {"all", "name", "title", "changed"},
        )
        self.table(
            "held",
            "selection",
            [(n, root / "2" / (n + ".held.tsv")) for n in ("broad", "width_modal")],
            lambda r: r["group"] in {"all", "name"},
        )
        slots = issue.ROOT / self.part
        self.paths.update(
            slots / n
            for n in (
                "observed",
                "elected.tsv",
                "geometry.tsv",
                "changes.tsv",
                "choices.tsv",
            )
        )
        self.table(
            "choices", "split", [(self.part, slots / "choices.tsv")], key_methods
        )
        self.table("changes", "split", [(self.part, slots / "changes.tsv")])
        self.table("geometry", "split", [(self.part, slots / "geometry.tsv")])

    def challenge(self) -> None:
        """Include ratings and counts without distributing the review packets."""
        for name in ("quality", "checks"):
            for group, project in (("first", panel.FOLDER), ("second", surfaces.BASE)):
                self.table(
                    group + "_" + name, "study", [(group, project / (name + ".tsv"))]
                )
        for root, names in (
            (panel.FOLDER, ("paired", "titles", "seen")),
            (surfaces.BASE, ("contrast",)),
            (issue.ROOT / "missing", ("choices",)),
        ):
            for n in names:
                self.table(n, "study", [(root.name, root / (n + ".tsv"))])
        self.paths.update(
            issue.ROOT / "missing" / n
            for n in ("observed", "elected.tsv", "geometry.tsv")
        )
        self.paths.update(
            root / "assignment.tsv" for root in (panel.FOLDER, surfaces.BASE)
        )

    def passages(self) -> None:
        """Archive the final reading independently of the other held ledgers."""
        for n in ("quality", "checks", "paired"):
            self.table(n, "cut", [("8", study.FOLDER / (n + ".tsv"))])
        self.paths.add(study.FOLDER / "assignment.tsv")

    def write(self) -> None:
        """Leave an auditable hash for each answer and each summarized comparison."""
        with (self.dest / "records.sha256").open("w", encoding="utf-8") as stream:
            for path in sorted(self.paths):
                print(digest(path), path, sep="  ", file=stream)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=("dev", "test", "challenge", "passages"))
    snap = Snapshot(parser.parse_args().part)
    if snap.part == "challenge":
        snap.challenge()
    elif snap.part == "passages":
        snap.passages()
    else:
        snap.articles()
    snap.write()
