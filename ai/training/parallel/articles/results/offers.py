"""Post hoc, count unfamiliar proposals for the interval controls including errors."""

from __future__ import annotations

import tempfile
from collections import defaultdict
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.corpus.articles.index import shards
from ai.training.corpus.articles.lookup import Articles
from ai.training.parallel.articles.adapt import lexical
from ai.training.parallel.articles.answers import Screening
from ai.training.parallel.articles.evaluate import units
from ai.training.parallel.articles.issued import Counts
from ai.training.parallel.articles.origins import OUT
from ai.training.parallel.articles.tables import DEST, Results
from ai.training.parallel.articles.words.run import scan, verify

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.parallel.align import Row
    from ai.training.parallel.articles.evaluate import Unit

METHODS = (
    "reuse",
    "split",
    "columns",
    "direct",
    "left",
    "right",
    "whole",
    "projected",
    "origin_two",
)
SPLITS = ("dev", "test")


def answers(split: str) -> Iterator[tuple[Unit, str, Row]]:
    """Read only stored forecasts from the same screened positions."""
    screen = Screening.read(split)
    for record in units(split):
        if record.retained(screen):
            for name in METHODS:
                yield record, name, record.short[name]


def search() -> set[str]:
    """Deduplicate literal lookup keys from both splits for a single scan."""
    keys: set[str] = set()
    for split in SPLITS:
        for _, _, sequence in answers(split):
            text = lexical(sequence)
            if len(text) >= 2:
                keys.add(" ".join(text))
    ordered = sorted(keys)
    with tempfile.TemporaryDirectory(dir=OUT) as cache:
        hits = scan(ordered, shards(), Path(cache))
        verify(ordered, hits, Articles("train"))
        with hits.open(encoding="ascii") as f:
            return {word for word, n in zip(ordered, f, strict=True) if int(n) >= 0}


def report() -> None:
    """Check exact recovery against the author query and the overlapping control."""
    seen = search()
    DEST.mkdir(parents=True, exist_ok=True)
    with (DEST / "offers.tsv").open("w", encoding="utf-8") as f:
        fields = tuple(Counts().summary())
        print("split", "method", *fields, sep="\t", file=f)
        for split in SPLITS:
            main = Results.read(split)
            counts: dict[str, Counts] = defaultdict(Counts)
            for record, name, value in answers(split):
                counts[name].add(record, name, value, seen)
            for name in METHODS:
                row = counts[name].summary()
                if row["correct"] != main.groups["novel"]["hits"]["exact"][name]:
                    raise ValueError("Mismatch with main word search")
                if name == "reuse" and row != main.issued[name]:
                    raise ValueError("Mismatch with earlier proposal audit")
                print(split, name, *(row[k] for k in fields), sep="\t", file=f)


if __name__ == "__main__":
    report()
