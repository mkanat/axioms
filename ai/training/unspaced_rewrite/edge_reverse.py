"""Reverse each row before fitting to distinguish text direction from scan order."""

from __future__ import annotations

import argparse

from ai.training.unspaced_rewrite import edge_books, edges
from ai.training.unspaced_rewrite.edge_ranks import Panel
from ai.training.unspaced_rewrite.learn import WORK, Source
from ai.training.wordspaces import stream


def prepare(part: str) -> None:
    """Preserve all row lengths, spellings and boundaries under reversal."""
    folder = WORK / part / "backward"
    inputs = folder / "source"
    inputs.mkdir(parents=True, exist_ok=True)
    for split in stream.SPLITS:
        with (
            Source("given", part).path(split).open("rb") as raw,
            (inputs / f"{split}.txt").open("wb") as out,
        ):
            for row in raw:
                out.write(row.removesuffix(b"\n")[::-1] + b"\n")
    stream.segment(inputs, folder / "projected", folder / "cache")


def score(part: str) -> None:
    """Relearn the same candidate divisions on inferred reversed units."""
    dataset = f"{part}/backward"
    evidence, proposals = edge_books.frequency(Source("inferred", dataset))
    same = edges.filter_cuts(evidence, proposals)["same"]
    for group in ("dev", "test"):
        panel = Panel.measure(dataset, group, proposals)
        print(dataset, group, "initial", f"{200 * panel.hits / panel.size:.4f}")
        panel.compare(evidence, proposals, same)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--books", action="store_true")
    parser.add_argument("step", choices=["prepare", "score"])
    args = parser.parse_args()
    data = edge_books.PART if args.books else edges.PART
    if args.step == "prepare":
        prepare(data)
    else:
        score(data)
