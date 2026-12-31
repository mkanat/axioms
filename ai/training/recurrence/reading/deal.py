"""Blind two assignments of the displays, keeping each opening apart."""

from __future__ import annotations

import argparse
from collections import defaultdict
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.recurrence.reading.panel import END, N, digest, panel
from ai.training.recurrence.survey import DIRECTORY

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.recurrence.ledger import Seq
    from ai.training.recurrence.reading.panel import Item

ROOT = Path(__file__).parent
WORK = DIRECTORY / "reading"
COUNT = {"dev": {"fit": 6, "role": 2}, "test": {"fit": 48, "role": 16}}
GRADES = {"fit": "AMBX", "role": "SLDNX"}
LEFT = "⟦"
RIGHT = "⟧"


class Display(NamedTuple):
    """One introduction so far and a single unlabelled continuation."""

    opening: str
    continuation: str

    def key(self) -> str:
        """Identify an exact display without revealing its contents."""
        return digest(self.opening + "\t" + self.continuation)[:24]

    def group(self) -> str:
        """Keep other proposals for this exact opening out of the same session."""
        return self.opening.replace(LEFT + " ", "").replace(" " + RIGHT, "")

    def line(self, i: int) -> str:
        """Assign numbers by local position, keeping punctuation intact."""
        return f"{i:03}\t{self.opening}\t{self.continuation}\n"


def phrase(v: list[str], z: Seq, start: int | None = None, w: int = 0) -> str:
    """Keep all token boundaries, marking only the designated occurrences."""
    words = [v[x] if x else END for x in z]
    if LEFT in words or RIGHT in words or any(x and v[x] == END for x in z):
        raise ValueError("Reserved display symbol")
    if start is not None:
        if start < 0 or w < 1 or start + w > len(z) or not all(z[start : start + w]):
            raise ValueError("Invalid span")
        words.insert(start + w, RIGHT)
        words.insert(start, LEFT)
    return " ".join(words)


def views(i: Item, v: list[str], kind: str) -> dict[str, Display]:
    """Leave every spelling unmarked for the fluency and plausibility question."""
    if kind == "fit":
        left = phrase(v, i.t.visible)
        return {k: Display(left, phrase(v, z)) for k, z in i.proposals.items()}
    if kind != "role":
        raise ValueError(kind)
    left = phrase(v, i.t.visible, 0, i.w)
    shown = {}
    for k, j in i.roles():
        reply = i.proposals[k]
        if reply[j : j + i.w] != i.t.visible[: i.w]:
            raise ValueError("No repetition at proposed position")
        shown[k] = Display(left, phrase(v, reply, j, i.w))
    return shown


def assign(displays: set[Display], k: str, count: int) -> dict[str, list[Display]]:
    """Balance packet sizes, vary assignments and order using separate digests."""
    groups: dict[str, list[Display]] = defaultdict(list)
    for d in displays:
        groups[d.group()].append(d)
    if len({d.key() for d in displays}) != len(displays):
        raise ValueError("Display digest collision")
    bins: dict[str, list[Display]] = {f"{k}{n:02}": [] for n in range(count)}
    for g in sorted(groups, key=lambda x: (-len(groups[x]), digest(f"group/{k}/{x}"))):
        destinations = sorted(
            bins, key=lambda b: (len(bins[b]), digest(f"bin/{g}/{b}"))
        )
        tasks = sorted(groups[g], key=lambda d: digest(f"slot/{k}/{d.key()}"))
        if len(tasks) > count:
            raise ValueError("Too many proposals for the same opening")
        for b, d in zip(destinations, tasks, strict=False):
            bins[b].append(d)
    for b, pack in bins.items():
        pack.sort(key=lambda d: digest(f"order/{b}/{d.key()}"))
        if len({d.group() for d in pack}) != len(pack):
            raise ValueError("Same opening in one packet")
    if {d for pack in bins.values() for d in pack} != displays or sum(
        map(len, bins.values())
    ) != len(displays):
        raise ValueError("Incomplete assignment")
    return bins


def packets(
    rows: list[dict[str, Display]], split: str, kind: str
) -> Iterator[tuple[str, list[Display]]]:
    """Show each distinct pair only once per assignment."""
    displays = {d for alternatives in rows for d in alternatives.values()}
    for arm in ("a", "b"):
        yield from assign(displays, kind + arm, COUNT[split][kind]).items()


def render(pack: list[Display]) -> str:
    """Write the exact text of one task sheet."""
    return "".join(d.line(i) for i, d in enumerate(pack, 1))


def make(split: str) -> None:
    """Materialize anonymous tasks under ignored storage only."""
    data, v = panel(split)
    where = WORK / split
    where.mkdir(parents=True, exist_ok=True)
    for kind in COUNT[split]:
        rows = [views(i, v, kind) for i in data]
        sizes = []
        for k, pack in packets(rows, split, kind):
            (where / (k + ".tsv")).write_text(render(pack), encoding="utf-8")
            sizes.append(len(pack))
        print(
            kind, sum(sizes), "readings", len(sizes), "sessions", min(sizes), max(sizes)
        )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("split", choices=N)
    make(cli.parse_args().split)
