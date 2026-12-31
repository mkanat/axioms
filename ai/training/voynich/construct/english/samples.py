"""Five document-disjoint English samples matched folio by folio."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from functools import cache
from hashlib import sha256
from itertools import chain
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.voynich.construct.data import MAIN, SOURCE, read

if TYPE_CHECKING:
    from ai.training.voynich.construct.data import Rows

BROWN = Path("tmp/symbols/brown")
SAMPLES = range(5)


@dataclass(frozen=True, slots=True)
class Excerpt:
    """One document, its source offsets and the two views of its words."""

    folio: str
    fold: int
    doc: str
    first: int
    truncated: bool
    matched: Rows
    sentences: Rows


def documents() -> dict[str, Rows]:
    """Pool the three prepared Brown partitions, retaining sentence boundaries."""
    docs: dict[str, Rows] = defaultdict(list)
    for name in ("train", "dev", "test"):
        with (
            (BROWN / f"{name}.txt").open(encoding="utf-8") as text,
            (BROWN / f"{name}.ids").open(encoding="utf-8") as ids,
        ):
            for key, sentence in zip(ids, text, strict=True):
                row = tuple(w.casefold() for w in sentence.split() if w.isalpha())
                if row:
                    docs[key.strip()].append(row)
    return docs


def excerpt(doc: str, rows: Rows, size: int) -> tuple[int, Rows, bool]:
    """Choose a sentence start with room for the full excerpt."""
    remaining = sum(map(len, rows))
    starts = []
    for i, row in enumerate(rows):
        if remaining < size:
            break
        starts.append(i)
        remaining -= len(row)
    if not starts:
        raise ValueError(f"{doc} too short for {size} words")
    start = starts[int(sha256(doc.encode()).hexdigest(), 16) % len(starts)]
    result: Rows = []
    for row in rows[start:]:
        result.append(row[:size])
        size -= len(row)
        if size <= 0:
            return start, result, size < 0
    raise ValueError("Incomplete excerpt")


@cache
def samples() -> list[list[Excerpt]]:
    """Pair each folio with a separate Brown file and give both row divisions."""
    groups: dict[str, list[int]] = defaultdict(list)
    source = read(SOURCE, split=True)
    folds = {}
    for item in source:
        groups[item.folio].append(len(item.line))
        folds[item.folio] = item.fold
    if [r.folio for r in source] != [f for f, sizes in groups.items() for _ in sizes]:
        raise ValueError("Expected contiguous folios")
    docs = documents()
    if len(docs) != len(groups) * len(SAMPLES):
        raise ValueError("Expected one document per sample and folio")
    keys = iter(sorted(docs, key=lambda k: sha256(f"assign/{k}".encode()).digest()))
    result = []
    for _ in SAMPLES:
        sample = []
        for folio, lengths in groups.items():
            key = next(keys)
            first, natural, truncated = excerpt(key, docs[key], sum(lengths))
            words = tuple(chain.from_iterable(natural))
            offset = 0
            matched = []
            for n in lengths:
                matched.append(words[offset : offset + n])
                offset += n
            if len(words) != offset:
                raise ValueError("Incorrect word count")
            sample.append(
                Excerpt(folio, folds[folio], key, first, truncated, matched, natural)
            )
        result.append(sample)
    return result


def divide(sample: int, panel: str, *, natural: bool = False) -> tuple[Rows, Rows]:
    """Return training and held rows in manuscript order."""
    hidden = MAIN.index(panel)
    train: Rows = []
    held: Rows = []
    for item in samples()[sample]:
        (held if item.fold == hidden else train).extend(
            item.sentences if natural else item.matched
        )
    return train, held
