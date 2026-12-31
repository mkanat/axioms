"""Study recorded departures from literal writing, alongside their fallbacks."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.prose.overlap.audit import Records, numbers
from ai.training.prose.overlap.pairs.audit import FIELDS, read
from ai.training.prose.overlap.pairs.prepare import (
    CUT,
    EXCHANGE,
    SIX,
    literals,
)
from ai.training.prose.overlap.replies import pieces
from ai.training.prose.overlap.replies.exposure import Ledger, collect, sample
from ai.training.prose.overlap.replies.report import audit, report
from ai.training.prose.overlap.run import compile_scan

if TYPE_CHECKING:
    from ai.training.prose.overlap.pairs.prepare import Opening

SOURCES = {
    "returns": ("returns", "primary", "one_whole"),
    "columns": ("returns", "columns", "one_column"),
    "history": ("history", "change", ""),
    "opening": ("opening", "primary", "one_whole"),
    "partners": ("partners", "replies", "one_column"),
    "novel": ("partners", "novel", "one_column"),
}


def ledger(base: Path, split: str, name: str, history: str) -> Ledger:
    """Identify each sealed reply source and its corresponding literal default."""
    folder, ending, fallback = SOURCES[name]
    if not fallback and not history:
        raise ValueError("Choose the established history fallback")
    return Ledger(name, base / folder / f"{split}.{ending}", fallback or history)


def join(stage: Path, sources: list[Ledger]) -> None:
    """Use one training pass across independent panels without mixing partners."""
    for table in ("cuts", "author", "emitted"):
        with (stage / table).open("wb") as out:
            for source in sources:
                out.write((stage / source.name / table).read_bytes())
    total = 0
    with (
        (stage / "exchanges").open("wb") as pairs,
        (stage / "fallback").open("wb") as fallbacks,
    ):
        for source in sources:
            work = stage / source.name
            n = (work / "cuts").stat().st_size // CUT.size
            for k, i, j, unique in read(EXCHANGE, work / "exchanges"):
                pairs.write(EXCHANGE.pack(k, total + i, total + j, unique))
            for item, width in (
                ("one.widths", 28),
                ("three.widths", 4),
                (source.fallback, SIX.size),
            ):
                with (stage / item).open("rb") as stream:
                    stream.seek(total * width)
                    part = stream.read(n * width)
                (work / item).write_bytes(part)
                if item == source.fallback:
                    fallbacks.write(part)
            total += n


def separate(stage: Path, sources: list[Ledger]) -> None:
    """Give each panel its own recorded cells and original ledger indices."""
    for name in ("author", "emitted", "fallback"):
        for suffix, table, unit in (
            (".cells", "cuts", CUT.size),
            (".exchanges", "exchanges", EXCHANGE.size),
        ):
            with (stage / (name + suffix)).open("rb") as stream:
                for source in sources:
                    work = stage / source.name
                    count = (work / table).stat().st_size // unit
                    filename = source.fallback if name == "fallback" else name
                    portion = stream.read(count * FIELDS.size)
                    if len(portion) != count * FIELDS.size:
                        raise ValueError("Incomplete comparison records")
                    (work / (filename + suffix)).write_bytes(portion)
                if stream.read(1):
                    raise ValueError("Extra cell records")


def observe(data: Records, sources: list[Ledger], stage: Path) -> None:
    """Retrieve six-position witnesses, then make all signed comparisons."""
    collect(data, sources, stage)
    evidence = iter(numbers(stage / "positions"))
    cuts: list[Opening] = []
    for source in sources:
        cuts.extend(sample(data, source, stage / source.name, evidence))
    if next(evidence, None) is not None:
        raise ValueError("Unassigned evidence")
    literals(data, stage, cuts)
    join(stage, sources)
    (stage / "pairs").mkdir()
    subprocess.run(
        [
            compile_scan("pairs/observe", stage),
            data.train / "text",
            stage,
            "author",
            "emitted",
            "fallback",
        ],
        check=True,
    )
    separate(stage, sources)


def run(data: Records, sources: list[Ledger], work: Path) -> None:
    """Publish only the compact outputs of a completed search."""
    work.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=work) as temp:
        stage = Path(temp)
        observe(data, sources, stage)
        for source in sources:
            folder = work / source.name
            folder.mkdir(exist_ok=True)
            for file in (stage / source.name).iterdir():
                file.replace(folder / file.name)
        for table in ("positions", "witnesses"):
            (stage / table).replace(work / table)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("run", "audit", "report", "pieces"))
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("sources", choices=tuple(SOURCES), nargs="+")
    parser.add_argument("--history", choices=("one_column", "three_column"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("The pilot includes only development pages")
    if len(set(args.sources)) != len(args.sources):
        parser.error("Each ledger should be included once")
    root = ROOT / "prose" / "pilot" if args.pilot else ROOT
    base = root / "prose"
    inputs = [ledger(base, args.split, name, args.history) for name in args.sources]
    dest: Path = base / "overlap" / "replies" / args.split / "-".join(args.sources)
    if args.action == "run":
        run(Records(root, args.split), inputs, dest)
    elif args.action == "pieces":
        pieces.report(Records(root, args.split), inputs, dest)
    elif args.action == "audit":
        audit(root, inputs, dest, pilot=args.pilot)
    else:
        report(inputs, dest)
