"""Select the visible prompts alone, without subject boundaries or expected answers."""

from __future__ import annotations

import argparse
from pathlib import Path

from ai.training.completion.index import ROOT
from ai.training.definitions.run import Corpus
from ai.training.names.run import HERE as PRIOR
from ai.training.names.run import SOURCES, write
from ai.training.subjects.run import Text

OUT = ROOT / "phrasing"
HERE = Path(__file__).parent
FAMILIES = ("places", "governors", "films", "countries")


def prompts(panel: str) -> list[str]:
    """Select between the earlier development questions and the new prompts."""
    if panel == "dev":
        return [
            line.split("\t")[1]
            for line in (PRIOR / "questions.tsv")
            .read_text(encoding="utf-8")
            .splitlines()
        ]
    if panel != "test":
        raise ValueError("Unknown panel")
    return (HERE / "prompts.tsv").read_text(encoding="utf-8").splitlines()


def names(source: str, panel: str) -> None:
    """Recover the exact original name predictions independently of any new methods."""
    folder = ROOT / source
    book = Corpus(folder)
    text = Text(folder / "train.txt", book)
    OUT.mkdir(parents=True, exist_ok=True)
    write(book, text, OUT / f"{source}-{panel}-prior.tsv", prompts(panel))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", choices=SOURCES)
    parser.add_argument("panel", choices=["dev", "test"])
    args = parser.parse_args()
    names(args.source, args.panel)
