"""Locate whole turns and long passages re-used from the speech train split."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING

from ai.training.completion.index import Index
from ai.training.corpus.articles.overlap import LIMIT, search
from ai.training.corpus.speech.prepare import DEST

if TYPE_CHECKING:
    from pathlib import Path


def scan(index: Index, split: str, destination: Path = DEST) -> None:
    """Save a training witness for every repeated turn or run of 32+ tokens."""
    totals: Counter[str] = Counter()
    with (
        (destination / f"{split}.txt").open(encoding="utf-8") as rows,
        (destination / f"{split}.overlap.tsv").open("w", encoding="utf-8") as matches,
    ):
        for i, line in enumerate(rows):
            totals["turns"] += 1
            match = search(index, 0, line)
            if match is None:
                continue
            matches.write(f"{i}\t{match.label()}\n")
            totals["any"] += 1
            totals["whole"] += match.whole
            totals["long"] += match.width >= LIMIT
            totals["long_whole"] += match.whole and match.width >= LIMIT
            totals["longest"] = max(totals["longest"], match.width)
    print(split, dict(totals), flush=True)


if __name__ == "__main__":
    train = Index(DEST / "index")
    for part in ("dev", "test"):
        scan(train, part)
