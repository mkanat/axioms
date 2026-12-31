"""Collect masked judgments on the same anchor with two different candidates."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from itertools import islice
from pathlib import Path

from ai.training.bridges.further.assess import Item, Passage, batches, marked
from ai.training.bridges.further.joint.align import DIR, MAINS, load
from ai.training.bridges.further.prepare import stops
from ai.training.bridges.sets import read
from ai.training.bridges.tables import PG, Books
from ai.training.completion.evaluate import key
from ai.training.completion.index import Index

BLIND = DIR / "blind"
GRADES = Path(__file__).with_name("ratings.tsv")


def limits() -> dict[str, set[str]]:
    """Keep all relevant origins out of a passage shared across panels."""
    roots = read()
    avoid: dict[str, set[str]] = defaultdict(set)
    for name in MAINS:
        for g in load(name):
            skip = set(g.words).union(*(roots[e.group].words for e in g.origins))
            for w in g.words:
                avoid[w].update(skip)
    return dict(avoid)


def extract() -> None:
    """Choose one separate D passage per word by the earlier book order."""
    avoid = limits()
    table = Index(PG / "index")
    books = Books.find(table)
    end = stops(table, books)[100]
    first = table.row(books.starts[books.cut])
    out: dict[str, tuple[str, Passage]] = {}
    with (PG / "train.txt").open(encoding="utf-8") as f:
        lines = islice(f, first, None)
        for i in range(books.cut, end):
            book = books.ids[i]
            for row in range(
                table.row(books.starts[i]), table.row(books.starts[i + 1])
            ):
                for w, p, text in marked(next(lines).split(), avoid):
                    rank = key(f"passage/{w}/{book}")
                    if w not in out or rank < out[w][0]:
                        out[w] = rank, Passage(book, row, p, text)
    with (DIR / "contexts.tsv").open("w", encoding="utf-8") as f:
        for w, (_, item) in sorted(out.items()):
            print(w, *item, sep="\t", file=f)
    print(
        "passages",
        len(out),
        "of",
        len(avoid),
        "books",
        len({item.book for _, item in out.values()}),
    )


def items(panel: str) -> list[Item]:
    """Read only the marked text for assessment."""
    displays = {}
    with (DIR / "contexts.tsv").open(encoding="utf-8") as f:
        for line in f:
            w, _, _, _, text = line.rstrip().split("\t")
            displays[w] = text
    result = []
    for n, g in enumerate(load(panel)):
        for i, j in ((0, 1), (0, 2)):
            x, y = g.words[i], g.words[j]
            if x in displays and y in displays:
                result.append(Item(n, (i, j), displays[x], displays[y]))
    if len({r.label() for r in result}) != len(result):
        raise ValueError("Duplicate reading")
    return result


def check_packet(
    folder: Path, name: str, packet: list[Item], grades: dict[str, list[str]]
) -> None:
    """Check order and all content identifiers before joining replies."""
    replies = (folder / f"{name}.txt").read_text(encoding="utf-8").splitlines()
    for item, line in zip(packet, replies, strict=True):
        label, code = line.split()
        if label != item.label():
            raise ValueError(f"Incorrect row in {name}")
        grades[label].append(code)


def distribute(*, collect: bool) -> None:
    """Write the packets or check the two fresh readings before saving grades."""
    BLIND.mkdir(exist_ok=True)
    grades: dict[str, list[str]] = defaultdict(list)
    for label_group, panel in zip(("p", "q"), MAINS, strict=True):
        folder = BLIND / label_group
        folder.mkdir(exist_ok=True)
        rows = items(panel)
        print(panel, "pairs", len(rows))
        for judge in ("a", "b"):
            for name, packet in batches(rows, judge).items():
                if collect:
                    check_packet(folder, name, packet, grades)
                else:
                    text = "".join(r.show(judge) + "\n" for r in packet)
                    (folder / f"{name}.tsv").write_text(text, encoding="utf-8")
    if collect:
        with GRADES.open("w", encoding="utf-8") as f:
            for label, votes in sorted(grades.items()):
                print(label, *votes, sep="\t", file=f)


def ratings() -> dict[str, tuple[str, str]]:
    """Check the content IDs, duplicate entries and accepted grades."""
    result = {}
    with GRADES.open(encoding="utf-8") as f:
        for line in f:
            label, a, b = line.split()
            for r in (a, b):
                if len(r) != 2 or r[0] not in "SCOUX" or r[1] not in "YNX":
                    raise ValueError("Incorrect grade")
            if label in result:
                raise ValueError("Duplicate grade")
            result[label] = a, b
    labels = [r.label() for panel in MAINS for r in items(panel)]
    if set(result) != set(labels) or len(result) != len(labels):
        raise ValueError("Unrecognized comparison")
    return result


if __name__ == "__main__":
    options = argparse.ArgumentParser(description=__doc__)
    mode = options.add_mutually_exclusive_group()
    mode.add_argument("--prepare", action="store_true")
    mode.add_argument("--collect", action="store_true")
    args = options.parse_args()
    if args.prepare:
        extract()
        distribute(collect=False)
    else:
        if args.collect:
            distribute(collect=True)
        data = ratings()
        for i in range(2):
            print(
                "agreement",
                sum(a[i] == b[i] for a, b in data.values()),
                "of",
                len(data),
                Counter((a[i], b[i]) for a, b in data.values()),
            )
