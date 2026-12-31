"""After all panels are sealed, measure contiguous support and changes of origin."""

from __future__ import annotations

import argparse
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory

from ai.training.prose.combined.run import stamp
from ai.training.prose.free.sample import GROUPS
from ai.training.prose.free.sources.origins import departures, moves, origins
from ai.training.prose.free.sources.passages import (
    FLAGS,
    Table,
    continuations,
    flags,
    paired,
)
from ai.training.prose.free.sources.records import Book
from ai.training.prose.free.sources.routes import routes
from ai.training.prose.prepare import DATA
from ai.training.prose.run import home

SCRATCH = DATA / "free" / "sources"
HEADINGS = {
    "passages": "group method scope",
    "ends": "group method",
    "windows": "group method scope",
    "pairs": "group left right length",
    "after": "group method length",
    "departures": "group method event via",
    "origins": "group method",
    "moves": "group scope length",
    "shifts": "group measured scope length",
    "routes": "group method scope",
    "route_pairs": "group",
}


def count(book: Book, stage: Path) -> None:
    """Keep panels distinct. Only the transfer check needs a selected move."""
    results = {name: Table(heading) for name, heading in HEADINGS.items()}
    measures = results["passages"], results["ends"], results["windows"]
    with (stage / "flags.tsv").open("w", encoding="ascii") as out:
        print(*FLAGS.split(), sep="\t", file=out)
        for panel, drafts in book.traces(stage):
            g, q = panel.group, panel.opening
            prompt = tuple(book.words[book.starts[q.row] : book.cut(q)])
            continuations(measures, g, prompt, drafts)
            paired(results["pairs"], results["after"], g, drafts, clear=book.clean(q))
            departures(results["departures"], g, drafts)
            moves((results["moves"], results["shifts"]), book, g, q, drafts)
            routes(results["routes"], results["route_pairs"], g, drafts)
            for method, t in drafts.items():
                flags(out, g, q.n, method, t)
                if t.steps:
                    origins(results["origins"].at(g, method), book.training, t)
    for name, table in results.items():
        table.write(stage / f"{name}.tsv")


def run(split: str, *, pilot: bool, publish: bool) -> None:
    """Retain evidence locally and publish only compact tables on request."""
    if pilot and (split != "dev" or publish):
        raise ValueError("Pilot runs are confined to local development")
    book = Book(home(pilot=pilot), split, pilot=pilot)
    target = SCRATCH / ("pilot" if pilot else split)
    target.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=target) as tmp:
        stage = Path(tmp)
        stamp(
            [book.folder / g / "issued.sha256" for g in GROUPS], stage / "inputs.sha256"
        )
        book.align(stage)
        count(book, stage)
        for item in sorted(stage.iterdir()):
            item.replace(target / item.name)
    stamp(
        [target / f"{name}.tsv" for name in (*HEADINGS, "flags")],
        target / "results.sha256",
    )
    if publish:
        folder = Path("ai/training/prose/free/sources") / split
        folder.mkdir(exist_ok=True)
        paths = []
        for name in HEADINGS:
            p = target / f"{name}.tsv"
            paths.append(copyfile(p, folder / p.name))
        stamp(paths, folder / "counts.sha256")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--publish", action="store_true")
    args = parser.parse_args()
    run(args.split, pilot=args.pilot, publish=args.publish)
