"""Place the same two Masses on opposite sides of a common origin."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.corpus.prepare import ROOT
from ai.training.logical.run import HERE, assignment, index, read_row, stats

if TYPE_CHECKING:
    from typing import BinaryIO

    from ai.training.logical.run import Index


def order(
    stream: BinaryIO, data: Index, x: str, origin: str, y: str
) -> tuple[int, int, int]:
    """Compare signed placements and unseen placements via substitute origins."""
    hits = data.hits
    adjacent: list[int] = []
    nearby: list[int] = []
    others: list[set[str]] = []
    for word, d, alternative in ((x, -1, y), (y, 1, x), (x, 1, y), (y, -1, x)):
        distances: list[int] = []
        for offset in hits[word] & hits[origin]:
            row = read_row(stream, offset)
            gaps = (
                gap
                for i, w in enumerate(row)
                if w == origin
                for gap in range(1, 5)
                if 0 <= i + gap * d < len(row) and row[i + gap * d] == word
            )
            distances.append(min(gaps, default=5))
        adjacent.append(distances.count(1))
        nearby.append(sum(n <= 4 for n in distances))
        substitutes: set[str] = set()
        for offset in hits[word] - hits[origin] - hits[alternative]:
            row = read_row(stream, offset)
            substitutes.update(
                row[j - d]
                for j, t in enumerate(row)
                if t == word and 0 <= j - d < len(row) and row[j - d] != word
            )
        others.append(substitutes)
    forward = len(others[0] & others[1])
    backward = len(others[2] & others[3])
    return (
        assignment(adjacent),
        assignment(nearby),
        (forward > backward) - (forward < backward),
    )


def main() -> None:
    """Report wins, losses and ties against deliberate reversal."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", choices=("brown", "books", "wiki"))
    args = parser.parse_args()
    corpus = ROOT / args.corpus / "train.txt"
    triples = [
        s.split()
        for s in (HERE / "direction.txt").read_text(encoding="utf-8").splitlines()
    ]
    data = index(corpus, {w for triple in triples for w in triple})
    with corpus.open("rb") as stream:
        results = [order(stream, data, x, origin, y) for x, origin, y in triples]
    print("Method, all, first 20, last 20")
    for method, decisions in zip(
        ("adjacent", "within four", "substitute"),
        zip(*results, strict=True),
        strict=True,
    ):
        print(method, stats(decisions), stats(decisions[:20]), stats(decisions[20:]))


if __name__ == "__main__":
    main()
