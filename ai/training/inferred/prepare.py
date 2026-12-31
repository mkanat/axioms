"""Fill the two existing title interfaces with cuts from training leads only."""

from __future__ import annotations

from contextlib import ExitStack
from itertools import islice
from typing import TYPE_CHECKING

from ai.training.boundaries.run import (
    LIMIT,
    SOURCE,
    Boundary,
    Positions,
    Span,
    capitals,
    sample,
)
from ai.training.completion.index import ROOT, Index

if TYPE_CHECKING:
    from pathlib import Path

OUT = ROOT / "inferred"
CUTS = ("edge", "eight", "case", "first", "fixed2")
CONDITIONS = (*CUTS, "rotated")


def openings(words: list[str], four: Boundary, eight: Boundary) -> dict[str, str]:
    """Apply the same candidate cuts as the held-out boundary experiment."""
    folded = [w.casefold() for w in words]
    start = four.begin(folded)
    return {
        "edge": four.find(folded).text(words),
        "eight": eight.find(folded).text(words),
        "case": capitals(words, start).text(words),
        "first": words[0],
        "fixed2": Span(start, start + 2).text(words),
    }


def headings(source: Path, folder: Path) -> Path:
    """Share the original text and index. Only the title files change."""
    folder.mkdir(parents=True, exist_ok=True)
    for item in ("index", "train.txt", "interior"):
        target = (source / item).resolve(strict=True)
        link = folder / item
        if not link.exists():
            link.symlink_to(target)
        elif link.resolve() != target:
            raise ValueError(f"Unrelated input at {link}")
    path = folder / "train.titles"
    if path.is_symlink():
        raise ValueError(f"Expected a local file at {path}")
    return path


def rotate(source: Path, dest: Path, size: int) -> None:
    """Keep exactly the four-marker inventory but change its row alignment."""
    path = headings(source, dest / "rotated")
    with (dest / "edge" / "train.titles").open("rb") as names, path.open("wb") as out:
        for _ in islice(names, size // 2):
            pass
        out.writelines(names)
        names.seek(0)
        out.writelines(islice(names, size // 2))


def prepare(source: Path, dest: Path) -> None:
    """Construct one heading for each lead under every rule."""
    index = Index(source / "index")
    table = Positions.observe(sample(index))
    four = Boundary.from_table(table)
    eight = Boundary.from_table(table, 8)
    table.show()
    with ExitStack() as stack:
        outputs = {}
        for cut in CUTS:
            path = headings(source, dest / cut)
            outputs[cut] = stack.enter_context(path.open("w", encoding="utf-8"))
        rows = stack.enter_context((source / "train.txt").open(encoding="utf-8"))
        count = 0
        for count, row in enumerate(rows, 1):
            words = row.split(maxsplit=LIMIT + 2)[: LIMIT + 2]
            for key, value in openings(words, four, eight).items():
                outputs[key].write(value + "\n")
            if count % 1_000_000 == 0:
                print(count, flush=True)
        if count + 1 != len(index.starts):
            raise ValueError("Lead count changed")
        print(count, "abstracts")
    rotate(source, dest, count)


if __name__ == "__main__":
    prepare(SOURCE, OUT)
