"""Blindly assign previously constructed calibration endings to independent readers."""

from __future__ import annotations

import csv
import random
import struct
from array import array
from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.mobility.transfer.records import words
from ai.training.simple.mobility.transfer.run import OUT, digest
from ai.training.simple.mobility.transfer.score import verified

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

PANEL = OUT / "panel"
SOURCE = OUT / "calibrate.simple"
CONDITIONS = ("new", "literal", "author", "exchange")
PEOPLE = 12
PAGES = 48
type Text = tuple[int, ...]


class Prompt(NamedTuple):
    """One opening and the three alternatives initially attached to it."""

    page: int
    cut: int
    opening: Text
    new: Text
    literal: Text
    author: Text


class Entry(NamedTuple):
    """A single anonymous display and its hidden attribution."""

    item: int
    methods: str
    prefix: Text
    ending: Text


def choices(folder: Path) -> Iterator[Prompt]:
    """Screen by coverage and training overlap before looking at any reading."""
    verified(folder / "constructed.sha256")
    verified(folder / "replayed.sha256")
    text = array("I")
    text.frombytes((folder / "given").read_bytes())
    record = struct.Struct("<90I")
    with (
        (folder / "construction_cases.tsv").open(encoding="utf-8") as info,
        (folder / "constructed").open("rb") as rendered,
    ):
        for row in csv.DictReader(info, delimiter="\t"):
            result = tuple(int(i) for i in record.unpack(rendered.read(record.size)))
            if row["novel"] != "1" or int(row["cut"]) < 6:
                continue
            at = result[0]
            answer = tuple(text[at + 1 : at + 7])
            if len(answer) != 6 or not all(answer) or not all(result[6:12]):
                continue
            cut = int(row["cut"])
            yield Prompt(
                int(row["page"]),
                cut,
                tuple(text[at + 1 - cut : at + 1]),
                result[60:66],
                result[6:12],
                answer,
            )
        if rendered.read(1):
            raise ValueError("Uncounted constructions")


def sample(rng: random.Random) -> list[Prompt]:
    """Select one opening per article and retain distinct visible prefixes."""
    group: dict[int, list[Prompt]] = defaultdict(list)
    for q in choices(SOURCE):
        group[q.page].append(q)
    print(sum(map(len, group.values())), "eligible openings on", len(group), "pages")
    picked: list[Prompt] = []
    for items in group.values():
        rng.shuffle(items)
        picked.append(items[0])
    rng.shuffle(picked)
    result: list[Prompt] = []
    seen: set[Text] = set()
    for item in picked:
        if item.opening not in seen:
            result.append(item)
            seen.add(item.opening)
            if len(result) == PAGES:
                return result
    raise ValueError("Too few distinct openings")


def allocate(rng: random.Random, pages: list[Prompt]) -> dict[int, list[Entry]]:
    """Rotate the assignments on groups of four prompt pairs."""
    ballots: dict[int, list[Entry]] = defaultdict(list)
    for block in range(0, PAGES, 8):
        people = list(range(1, PEOPLE + 1))
        rng.shuffle(people)
        order = list(range(4))
        rng.shuffle(order)
        for d in range(8):
            item = block + d
            prompt = pages[item]
            options = (prompt.new, prompt.literal, prompt.author, pages[item ^ 1].new)
            for j, choice in enumerate(options):
                if choice in options[:j]:
                    continue
                methods = ",".join(
                    c for c, t in zip(CONDITIONS, options, strict=True) if t == choice
                )
                first = 3 * ((j + order[d // 2]) % 4)
                for person in people[first : first + 3]:
                    ballots[person].append(Entry(item, methods, prompt.opening, choice))
    for packet in ballots.values():
        rng.shuffle(packet)
        if len({q.prefix for q in packet}) != len(packet):
            raise ValueError("Repeated display")
    return ballots


def save(pages: list[Prompt], ballots: dict[int, list[Entry]]) -> None:
    """Keep the anonymous files separate from the key and later votes."""
    names = words(OUT)
    with (SOURCE / "new").open(encoding="utf-8") as source:
        names.extend(line.rstrip("\n") for line in source)
    PANEL.mkdir(exist_ok=True)
    key = PANEL / "key.tsv"
    paths = [key]
    with key.open("w", encoding="utf-8") as hidden:
        print("reader\tid\titem\tmethods\tpage\tcut", file=hidden)
        for reader in sorted(ballots):
            path = PANEL / f"input{reader:02}.tsv"
            paths.append(path)
            with path.open("w", encoding="utf-8") as shown:
                for i, row in enumerate(ballots[reader], 1):
                    page = pages[row.item]
                    print(
                        reader,
                        i,
                        row.item,
                        row.methods,
                        page.page,
                        page.cut,
                        sep="\t",
                        file=hidden,
                    )
                    print(
                        i,
                        " ".join(names[j] for j in row.prefix),
                        " ".join(names[j] for j in row.ending),
                        sep="\t",
                        file=shown,
                    )
    print(sum(map(len, ballots.values())), "reader judgments requested")
    digest(paths, PANEL / "packets.sha256")


def main() -> None:
    """Prepare the fixed calibration-only panel."""
    rng = random.Random(0x70616E656C)  # ruff: ignore[suspicious-non-cryptographic-random-usage]
    pages = sample(rng)
    save(pages, allocate(rng, pages))


if __name__ == "__main__":
    main()
