"""Write position decisions without receiving reference answers."""

from __future__ import annotations

import argparse
from csv import writer
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.inquiries.data import SPLITS
from ai.training.inquiries.issue import digest, publish
from ai.training.inquiries.positions.live import BASE, Candidate, Reader

if TYPE_CHECKING:
    from ai.training.inquiries.data import Prompt, Words


def run(split: str) -> None:
    """Seal every answer, together with the support of the first placement."""
    folder = BASE / split
    folder.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=folder) as tmp, Reader() as reader:
        stage = Path(tmp)
        with (stage / "inventory.tsv").open("w", encoding="utf-8") as f:
            print(*reader.inventory, sep="\t", file=f)
            print(*reader.inventory.values(), sep="\t", file=f)
        print(reader.inventory, flush=True)
        with (stage / "choices.tsv").open("w", encoding="utf-8", newline="") as f:
            out = writer(f, delimiter="\t", lineterminator="\n")
            out.writerow(("opening", "demonstrations", "tied", *Candidate._fields))

            def answer(q: Prompt) -> dict[str, Words]:
                choice = reader.choice(q)
                primary = (
                    choice.ranked[0]
                    if choice.ranked
                    else Candidate(0, 0, 0, 0, 0, 1, 0)
                )
                out.writerow(
                    (choice.opening, choice.demonstrations, choice.tied_sites, *primary)
                )
                return choice.replies(q.passage)

            publish(folder, split, answer)
        with (stage / "sealed.sha256").open("w", encoding="utf-8") as f:
            for name in ("inventory.tsv", "choices.tsv", "written.sha256"):
                if name != "written.sha256":
                    (stage / name).replace(folder / name)
                path = folder / name
                print(digest(path), path, file=f, sep="  ")
        (stage / "sealed.sha256").replace(folder / "sealed.sha256")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("split", choices=SPLITS)
    run(p.parse_args().split)
