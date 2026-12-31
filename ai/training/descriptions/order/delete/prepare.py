"""Omit one instance of a uniformly chosen spelling and hide the short order."""

from __future__ import annotations

import argparse
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.corpus.descriptions.lookup import DEST
from ai.training.corpus.descriptions.quality import articles
from ai.training.descriptions.order.prepare import MAXIMUM, WORK

if TYPE_CHECKING:
    from ai.training.descriptions.order.prepare import Order

DIRECTORY = WORK / "delete"
SEED = 83429


def prompt(words: Order, draw: Random) -> tuple[Order, str]:
    """Choose from sorted unique spellings so that permutations yield one request."""
    chosen = draw.choice(sorted(set(words)))
    have = sorted(words)
    have.remove(chosen)
    return tuple(have), chosen


def project(split: str, destination: Path, source: Path) -> int:
    """Keep the actual removal and the label in a separate file."""
    draw = Random(SEED)  # ruff: ignore[suspicious-non-cryptographic-random-usage]
    n = 0
    with (
        (destination / f"{split}.asks").open("w", encoding="utf-8") as questions,
        (destination / f"{split}.gold").open("w", encoding="utf-8") as answers,
    ):
        for i, item in enumerate(articles(source, split)):
            words = tuple(item.short.split())
            if not item.first or not 2 <= len(words) <= MAXIMUM or len(set(words)) < 2:
                continue
            have, chosen = prompt(words, draw)
            questions.write(f"{' '.join(have)}\t{item.first}\n")
            answers.write(f"{i}\t{chosen}\t{item.short}\n")
            n += 1
    return n


def prepare(split: str) -> None:
    """Publish complete inputs together."""
    DIRECTORY.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=DIRECTORY) as folder:
        stage = Path(folder)
        n = project(split, stage, DEST)
        for path in stage.iterdir():
            path.replace(DIRECTORY / path.name)
    print(split, n, "omissions")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    prepare(parser.parse_args().split)
