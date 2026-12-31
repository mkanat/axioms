"""Prepare blind packets, archive complete readings or reproduce the tables."""

from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.prose.free.reading.checks import Display
from ai.training.prose.free.reading.design import design
from ai.training.prose.free.reading.measure import report
from ai.training.prose.free.reading.packets import prepare
from ai.training.prose.free.reading.provenance import validate_scan
from ai.training.prose.free.reading.ratings import archive, check_fixed, parse, recover
from ai.training.prose.run import home

if TYPE_CHECKING:
    from ai.training.prose.free.reading.packets import Book


ROOT = home(pilot=False) / "prose" / "free" / "reading"
HERE = Path(__file__).parent


def hashes(book: Book) -> str:
    """Bind every reader packet and row count in advance."""
    return "".join(f"{p.name}\t{len(p.views)}\t{p.digest()}\n" for p in book.packets)


def verify(book: Book, folder: Path) -> None:
    """Check the published method and packet assignments before collection."""
    if (folder / "manifest.tsv").read_text(encoding="ascii") != hashes(book):
        raise ValueError("Changed packet manifest")
    if (folder / "assignment.tsv").read_text(encoding="ascii") != book.assignment():
        raise ValueError("Changed method or exposure assignment")


def create(book: Book, folder: Path) -> None:
    """Write anonymous prompts. Keep the assignment file separate."""
    inputs = folder / "packets"
    inputs.mkdir(parents=True, exist_ok=True)
    (folder / "answers").mkdir(exist_ok=True)
    if any((folder / "answers").iterdir()):
        verify(book, folder)
    for p in book.packets:
        (inputs / f"{p.name}.tsv").write_text(p.text(), encoding="utf-8")
    (folder / "manifest.tsv").write_text(hashes(book), encoding="ascii")
    (folder / "assignment.tsv").write_text(book.assignment(), encoding="ascii")
    for panel in book.panels:
        print(*panel[:4], len(panel.cases))
    print(
        "Control match widths",
        sorted(Counter(t.depth for t in book.panels[0].cases).items()),
    )
    print(
        "Distinct displays", len(set(book.views.values())), "packets", len(book.packets)
    )
    print("Assignment", book.digest())


def status(folder: Path) -> None:
    """Report completeness and syntax only. Never show preliminary ratings."""
    missing = []
    invalid = []
    rows = (folder / "manifest.tsv").read_text(encoding="ascii").splitlines()
    for line in rows:
        name, size, _ = line.split("\t")
        try:
            grades = parse(
                (folder / "answers" / f"{name}.tsv").read_text(encoding="ascii"),
                int(size),
            )
            packet = (folder / "packets" / f"{name}.tsv").read_text(encoding="utf-8")
            for i, (row, code) in enumerate(
                zip(packet.splitlines(), grades, strict=True), 1
            ):
                check_fixed(code, Display(*row.split("\t")[1:]), i)
        except FileNotFoundError:
            missing.append(name)
        except ValueError as exc:
            invalid.append(name)
            print(name, exc)
    print(len(rows), "packets", len(missing), "missing", len(invalid), "invalid")
    if missing:
        print("Missing", *missing)


def run(mode: str, action: str, *, sources: bool) -> None:
    """Keep pilot files separate from all development and evaluation records."""
    folder = ROOT / mode
    if action == "status":
        status(folder)
        return
    pilot = mode == "pilot"
    base = home(pilot=pilot)
    split = "dev" if pilot else mode
    book = prepare(design(base, split, pilot=pilot), base, split)
    if action == "prepare":
        create(book, folder)
        return
    if action == "collect":
        verify(book, folder)
        for p in book.packets:
            raw = (folder / "packets" / f"{p.name}.tsv").read_bytes()
            if p.text().encode() != raw:
                raise ValueError(("Issued packet changed", p.name))
        coded = archive(book, folder / "answers")
        path = folder / "ratings.tsv"
        if path.exists() and path.read_text(encoding="ascii") != coded:
            raise ValueError("Conflicting ratings archive")
        path.write_text(coded, encoding="ascii")
    else:
        path = HERE / f"{mode}.tsv"
        coded = path.read_text(encoding="ascii")
    ratings = recover(book, coded)
    flags = ROOT.parent / "sources" / mode / "flags.tsv" if sources else None
    if flags:
        validate_scan(flags, base / "prose" / "free" / split)
    report(book, ratings, folder / "tables", flags)
    print(
        len(ratings.judgments),
        "distinct displays",
        len(ratings.checks),
        "reader checks",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("pilot", "dev", "test"))
    parser.add_argument("action", choices=("prepare", "status", "collect", "score"))
    parser.add_argument("--sources", action="store_true")
    args = parser.parse_args()
    run(args.mode, args.action, sources=args.sources)
