"""Offer one of two independently chosen edits to each reader of the same excerpt."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.mobility.admit import placements, written
from ai.training.simple.mobility.blind.panel import BASE, PAIRS, digest
from ai.training.simple.mobility.positions import addresses, entries
from ai.training.simple.mobility.train import OUT, freeze, token_rows

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.simple.mobility.admit import Edit
    from ai.training.simple.mobility.positions import Entry
    from ai.training.simple.mobility.train import Row

NAMES = ("larch", "cedar", "maple", "beech")
GROUPS = ("same-start", "different-start")
LIMIT = 48


class Item(NamedTuple):
    """The same passage, two possible edit positions and the offered continuations."""

    joint: Edit
    local: Edit
    start: int
    stop: int

    @property
    def group(self) -> str:
        """Separate disagreements at the same source offset."""
        return GROUPS[int(self.joint.i != self.local.i)]


def disagreement(
    row: Row, dual: tuple[Edit, Edit], dictionary: list[Entry], counts: Counter[str]
) -> Item | None:
    """Keep distinct outcomes and one shared window for both readers."""
    a, b = dual
    if a.row != b.row:
        raise ValueError("Mismatched source")
    counts["both"] += 1
    if written(row, [a], dictionary) == written(row, [b], dictionary):
        counts["same-text"] += 1
        return None
    i = min(a.i, b.i)
    j = max(p.i + len(dictionary[p.k].x) for p in dual)
    item = Item(a, b, max(0, i - 18), min(len(row), j + 18))
    counts[f"distinct-{item.group}"] += 1
    if j - i > 80:
        counts[f"long-{item.group}"] += 1
        return None
    return item


def display(row: Row, item: Item, choice: Edit, dictionary: list[Entry]) -> str:
    """Show just one of the two edit positions in an otherwise complete excerpt."""
    e = dictionary[choice.k]
    end = choice.i + len(e.x)
    if not item.start <= choice.i < end <= item.stop or row[choice.i : end] != e.x:
        raise ValueError("Lost the offered change")
    before = " ".join(row[item.start : choice.i])
    after = " ".join(row[end : item.stop])
    if item.start:
        before = "… " + before
    if item.stop < len(row):
        after += " …"
    return f"{before} ⟦{' '.join(e.x)}⟧ {after}\t⟦{' '.join(e.y)}⟧".strip()


def selection(items: list[Item], rows: list[Row], counts: Counter[str]) -> list[Item]:
    """Choose a balanced disjoint subset in a preassigned article order."""
    chosen: list[Item] = []
    pages: set[Row] = set()
    seen: set[Row] = set()
    for group in GROUPS:
        eligible = []
        for item in sorted(items, key=lambda v: digest(f"editors/{v.local.row}")):
            if item.group != group:
                continue
            row = rows[item.local.row]
            excerpt = row[item.start : item.stop]
            if row in pages or excerpt in seen:
                counts[f"repeated-{group}"] += 1
                continue
            pages.add(row)
            seen.add(excerpt)
            eligible.append(item)
        n = min(LIMIT, len(eligible) // 6 * 6)
        counts[f"shown-{group}"] = n
        chosen.extend(eligible[:n])
    return chosen


def packet(
    items: list[Item], rows: list[Row], dictionary: list[Entry], folder: Path
) -> list[Path]:
    """Distribute both changes independently of the eventual reader order."""
    files = []
    key = folder / "key.tsv"
    with key.open("w", encoding="utf-8") as out:
        for j, name in enumerate(NAMES):
            path = folder / f"{name}.tsv"
            order = sorted(
                range(len(items)), key=lambda i: digest(f"edit-order/{name}/{i}")
            )
            with path.open("w", encoding="utf-8") as f:
                for index, i in enumerate(order, 1):
                    item = items[i]
                    local = j in PAIRS[i % len(PAIRS)]
                    p = item.local if local else item.joint
                    print(
                        index,
                        display(rows[p.row], item, p, dictionary),
                        sep="\t",
                        file=f,
                    )
                    print(
                        name,
                        index,
                        i,
                        item.group,
                        p.row,
                        item.start,
                        item.stop,
                        "local" if local else "joint",
                        p.k,
                        p.i,
                        sep="\t",
                        file=out,
                    )
            files.append(path)
    files.append(key)
    return files


def prepare(split: str) -> None:
    """Use only ordinary text and the already issued edits."""
    source, ledger = addresses(split)
    decisions = ledger.with_suffix(".local")
    if not (decisions / "written.sha256").exists():
        raise ValueError("No sealed edits")
    folder = BASE / "editors" / split
    folder.mkdir(exist_ok=True, parents=True)
    rows = list(token_rows(source))
    dictionary = entries(OUT / "exchanges.tsv")
    offers = {
        (label, p.row): p
        for label, p in placements(decisions / "changes.tsv")
        if label in {"local", "joint"}
    }
    counts: Counter[str] = Counter()
    items = []
    for i, row in enumerate(rows):
        if ("local", i) in offers:
            dual = offers[("joint", i)], offers[("local", i)]
            x = disagreement(row, dual, dictionary, counts)
            if x is not None:
                items.append(x)
    chosen = selection(items, rows, counts)
    files = packet(chosen, rows, dictionary, folder)
    path = folder / "counts.tsv"
    with path.open("w", encoding="utf-8") as out:
        for label, n in sorted(counts.items()):
            print(label, n, sep="\t", file=out)
    freeze(folder, [*files, path])
    print(folder, counts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "calibrate", "reserve"))
    prepare(parser.parse_args().split)
