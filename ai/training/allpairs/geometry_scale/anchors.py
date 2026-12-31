"""Write the article number and all anchor occurrences of each paragraph."""

from __future__ import annotations

from collections import Counter
from pathlib import Path

TRAIN = Path("tmp/symbols/wiki/train.txt")


def main() -> None:
    """Encode each selected occurrence as 16 times its position plus its Mass ID."""
    counts: Counter[str] = Counter()
    with TRAIN.open(encoding="utf-8") as source:
        for line in source:
            counts.update(line.casefold().split())
    names = sorted(counts, key=lambda w: (-counts[w], w))[:16]
    ids = {w: i for i, w in enumerate(names)}
    articles: dict[str, int] = {}
    with (
        TRAIN.open(encoding="utf-8") as source,
        TRAIN.with_suffix(".ids").open(encoding="utf-8") as labels,
    ):
        for line, label in zip(source, labels, strict=True):
            document = articles.setdefault(label, len(articles))
            encoded = [
                16 * i + ids[w]
                for i, w in enumerate(line.casefold().split())
                if w in ids
            ]
            print(document, len(encoded), *encoded)


if __name__ == "__main__":
    main()
