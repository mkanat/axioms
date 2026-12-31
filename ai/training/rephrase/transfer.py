"""Check new positions and spelling transfers in full open rewrites."""

from __future__ import annotations

import argparse
import hashlib
import sys
from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.rephrase.exchanges import DATA, OUT, TRAIN, read
from ai.training.rephrase.optional import slots
from ai.training.rephrase.run import capitals, choice

if TYPE_CHECKING:
    from ai.training.rephrase.exchanges import Words

RULES = ("guard", "licensed", "mirror", "spelling", "sibling_count", "placed", "unseen")


class Offer(NamedTuple):
    """Rank a direct or borrowed exchange, retaining its literal support."""

    share: float
    frames: int
    target: Words
    direct: int


def load() -> tuple[dict[Words, list[Offer]], dict[Words, list[Offer]]]:
    """Order intervals with literal frame evidence separately from siblings."""
    direct: dict[Words, list[Offer]] = defaultdict(list)
    families: dict[Words, list[Offer]] = defaultdict(list)
    with TRAIN.open(encoding="utf-8") as stream:
        upper = capitals(stream)
    for pair in read():
        c = choice(pair, upper, 0)
        if not c.capital or c.retains:
            for a, b in ((pair.x, pair.y), (pair.y, pair.x)):
                direct[a].append(Offer(c.share, c.frames, b, c.frames))
    with (OUT / "family.tsv").open(encoding="utf-8") as stream:
        for line in stream:
            x, y, _, frames, share, observed = line.split("\t")
            first, second = tuple(x.split()), tuple(y.split())
            for a, b in ((first, second), (second, first)):
                families[a].append(Offer(float(share), int(frames), b, int(observed)))
    for table in (direct, families):
        for values in table.values():
            values.sort(key=lambda item: (-item.share, -item.frames, item.target))
    return direct, families


class Table:
    """Hold the destination positions separately from any source frequency."""

    def __init__(self) -> None:
        """Load observed placements and keep the first available alternative."""
        self.direct, self.family = load()
        self.where: dict[Words, set[tuple[str, str]]] = defaultdict(set)
        self.best: dict[tuple[Words, tuple[str, str]], Offer | None] = {}
        with (OUT / "recipient.tsv").open(encoding="utf-8") as stream:
            for line in stream:
                name, left, right = line.rstrip("\n").split("\t")
                self.where[tuple(name.split())].add(
                    (sys.intern(left), sys.intern(right))
                )

    def allowed(self, part: Words, ends: tuple[str, str]) -> Offer | None:
        """Find the strongest partner observed in this particular slot."""
        key = part, ends
        if key not in self.best:
            self.best[key] = next(
                (c for c in self.direct[part] if ends in self.where[c.target]), None
            )
        return self.best[key]

    def propose(self, row: Words) -> dict[str, str]:
        """Choose an actual interval without knowing whether a change is linked."""
        scores: dict[str, tuple[float, int]] = {}
        answers: dict[str, str] = {}

        def add(name: str, i: int, n: int, offer: Offer) -> None:
            score = offer.share, offer.frames
            if name == "sibling_count":
                score = float(offer.frames), 0
            if name not in scores or score > scores[name]:
                scores[name] = score
                answers[name] = (
                    f"{i},{n},{offer.direct},{offer.frames},{' '.join(offer.target)}"
                )

        for i, (a, part, b) in slots(row):
            n = len(part)
            pair = a, b
            items = self.direct.get(part)
            if items:
                for name, requested in (("licensed", pair), ("mirror", (b, a))):
                    match = self.allowed(part, requested)
                    if match:
                        add(name, i, n, match)
                        if name == "licensed" and match == items[0]:
                            add("guard", i, n, match)
            for item in self.family.get(part, ()):
                add("spelling", i, n, item)
                add("sibling_count", i, n, item)
                if not item.direct:
                    add("unseen", i, n, item)
                if pair in self.where[item.target]:
                    add("placed", i, n, item)
        return answers


def generate(panel: str) -> None:
    """Store positions and complete alternatives before scoring against links."""
    table = Table()
    file = OUT / f"{panel}.families"
    with (
        (DATA / f"{panel}.txt").open(encoding="utf-8") as texts,
        file.open("w", encoding="utf-8") as f,
    ):
        print(*RULES, sep="\t", file=f)
        for i, line in enumerate(texts, 1):
            answers = table.propose(tuple(line.casefold().split()))
            print(*(answers.get(k, "-") for k in RULES), sep="\t", file=f)
            if i % 20000 == 0:
                print(i, flush=True)
    with file.open("rb") as stream:
        print(file, hashlib.file_digest(stream, "sha256").hexdigest())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panel", choices=["dev", "test"])
    generate(parser.parse_args().panel)
