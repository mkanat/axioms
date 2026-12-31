"""Compare two uses of a frame, hiding the selection and the competing pairings."""

from __future__ import annotations

import argparse
from collections import defaultdict
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.frames import OUT, TATOEBA
from ai.training.bridges.sets import EDGES, read
from ai.training.completion.evaluate import key
from ai.training.interiors.display import parse

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.bridges.sets import Link

HERE = Path(__file__).parent
BLIND = OUT / "blind"
JUDGES = ("a", "b")
CODES = "XSCOU"


class Display(NamedTuple):
    """One common use and a second reading with one Mass changed."""

    group: int
    edge: Link
    first: str
    second: str

    def text(self, judge: str) -> str:
        """Counterbalance order within each pair."""
        a, b = self.first, self.second
        if int(key(f"rotate/{a}/{b}"), 16) % 2 == JUDGES.index(judge):
            a, b = b, a
        return f"{self.label()}\t{a}\t{b}"

    def label(self) -> str:
        """Derive the identifier from the two readings, without the answer."""
        return key(f"{self.first}\t{self.second}")


def displays() -> Iterator[Display]:
    """Locate every use of the group in a common training frame."""
    groups = read()
    indices = {g.row for g in groups}
    with (TATOEBA / "train.txt").open(encoding="utf-8") as stream:
        rows = {
            i: line.casefold().split() for i, line in enumerate(stream) if i in indices
        }
    for n, g in enumerate(groups):
        row = rows[g.row]
        forms = [" ".join([*row[: g.cut], x, *row[g.cut + 1 :]]) for x in g.words]
        for a, b in EDGES:
            yield Display(n, (a, b), forms[a], forms[b])


def panels(
    entries: list[Display], judge: str, family: str, parts: int
) -> dict[str, list[str]]:
    """Keep all other proposed exchanges from a given set hidden."""
    cases: dict[int, list[Display]] = defaultdict(list)
    ids = set()
    for d in entries:
        if d.label() in ids:
            raise ValueError("Duplicate item")
        cases[d.group].append(d)
        ids.add(d.label())
    files: dict[str, list[str]] = defaultdict(list)
    for group, options in cases.items():
        options.sort(key=lambda d: key(f"assign/{judge}/{d.label()}"))
        bucket = int(key(f"bucket/{judge}/{group}"), 16) % parts
        for j, item in enumerate(options):
            name = f"{family}-{judge}-{j * parts + bucket:02d}"
            files[name].append(item.text(judge))
    for name, rows in files.items():
        rows.sort(key=lambda line: key(f"order/{name}/{line}"))
    return dict(sorted(files.items()))


def make(entries: list[Display], family: str, parts: int) -> None:
    """Write masked local files to be used exactly once per reader."""
    BLIND.mkdir(exist_ok=True, parents=True)
    for judge in JUDGES:
        files = panels(entries, judge, family, parts)
        for name, rows in files.items():
            (BLIND / f"{name}.tsv").write_text("\n".join(rows) + "\n", encoding="utf-8")
        print(
            family,
            judge,
            len(files),
            sum(map(len, files.values())),
            min(map(len, files.values())),
            max(map(len, files.values())),
        )


def gather(entries: list[Display], family: str, parts: int) -> None:
    """Validate all independent decisions and save labels in stable order."""
    decisions = []
    for judge in JUDGES:
        group = {}
        for name, rows in panels(entries, judge, family, parts).items():
            data = (BLIND / f"{name}.ratings").read_text(encoding="utf-8").splitlines()
            expected = {x.split("\t")[0] for x in rows}
            group.update(parse(data, expected, CODES))
        decisions.append(group)
    with (HERE / f"{family}.tsv").open("w", encoding="utf-8") as f:
        for label, x in sorted(decisions[0].items()):
            f.write(f"{label}\t{x}\t{decisions[1][label]}\n")


def read_grades(entries: list[Display], family: str) -> dict[str, tuple[str, str]]:
    """Require agreement on display identities before replaying judgments."""
    ids = {d.label() for d in entries}
    if len(ids) != len(entries):
        raise ValueError("Repeated display")
    columns = []
    rows = (HERE / f"{family}.tsv").read_text(encoding="utf-8").splitlines()
    for i in (1, 2):
        marks = [f"{row.split()[0]}\t{row.split()[i]}" for row in rows]
        columns.append(parse(marks, ids, CODES))
    return {x: (columns[0][x], columns[1][x]) for x in ids}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gather", action="store_true")
    args = parser.parse_args()
    items = list(displays())
    if args.gather:
        gather(items, "uses", 8)
    else:
        make(items, "uses", 8)
