"""Draw fresh, untargeted uses of the deck spellings for standalone writing."""

from __future__ import annotations

import argparse
import random
from typing import NamedTuple

from ai.training.corpus.articles.lookup import Articles
from ai.training.corpus.links.lookup import Paragraphs
from ai.training.readings.corpus import LINKS, OUT, RADIUS


class Position(NamedTuple):
    """Choose one occurrence per word and source page by independent random priority."""

    priority: float
    row: int
    slot: int


def draw(split: str, seed: int) -> None:
    """Ignore all links. Keep every earlier source page out of this check."""
    prefix = f"{split}.{seed}"
    with (OUT / f"{prefix}.keys").open(encoding="ascii") as f:
        busy = {int(s.split()[0]) for s in f}
    with (OUT / f"{prefix}.text").open(encoding="utf-8") as f:
        pool: dict[str, dict[int, Position]] = {s.split()[RADIUS]: {} for s in f}
    pick = random.Random(f"prose/{seed}")  # ruff: ignore[suspicious-non-cryptographic-random-usage]
    locations = 0
    with (
        (LINKS / f"{split}.txt").open(encoding="utf-8") as text,
        (LINKS / f"{split}.ids").open(encoding="ascii") as pages,
    ):
        for row, (line, label) in enumerate(zip(text, pages, strict=True)):
            page = int(label)
            if page in busy:
                continue
            words = line.split()
            for p in range(RADIUS, len(words) - RADIUS):
                bucket = pool.get(words[p])
                if bucket is None:
                    continue
                locations += 1
                loc = Position(pick.random(), row, p)
                if page not in bucket or loc < bucket[page]:
                    bucket[page] = loc
    sequence = list(pool)
    pick.shuffle(sequence)
    n = 0
    with (
        Paragraphs(split) as source,
        (OUT / f"{prefix}.prose.text").open("w", encoding="utf-8") as deck,
        (OUT / f"{prefix}.prose.positions").open("w", encoding="ascii") as positions,
    ):
        for w in sequence:
            free = [page for page in pool[w] if page not in busy]
            if len(free) < 4:
                continue
            for page in pick.sample(free, 4):
                busy.add(page)
                _, row, p = pool[w][page]
                tokens = source.text(row).split()
                if tokens[p] != w:
                    raise ValueError("Location mismatch")
                print(page, row, p, len(tokens), file=positions)
                print(*tokens[p - RADIUS : p + RADIUS + 1], file=deck)
            n += 1
    if not busy.isdisjoint(Articles("train").ids):
        raise ValueError("A source page was in training")
    print(
        prefix, locations, "occurrences of", len(sequence), "spellings,", n, "quartets"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()
    draw(args.split, args.seed)
