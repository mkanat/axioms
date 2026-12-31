"""Encode whole-article prefixes and prepare separated prompts and labels."""

from __future__ import annotations

import hashlib
from array import array
from itertools import groupby
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.allpairs.condition.run import DATA, VIEWS, check_data, clues

if TYPE_CHECKING:
    from collections.abc import Iterator

HOME = Path(__file__).parent
TMP = DATA / "allpairs/condition_scale"
BASE = DATA / "wiki"
SIZES = ("1M", "10M", "rest")
PANELS = ("held", "test")
LIMIT = 28472 - 1500


def articles(split: str) -> Iterator[tuple[str, Iterator[list[str]]]]:
    """Stream prepared paragraphs, grouped by article."""
    ids, texts = (BASE / f"{split}.{suffix}" for suffix in ("ids", "txt"))
    check_data((ids, texts))
    with ids.open() as names, texts.open() as rows:
        for i, (name, group) in enumerate(
            groupby(zip(names, rows, strict=True), lambda item: item[0].strip()), 1
        ):
            if name != f"{split}{i:05d}":
                raise ValueError(name)
            yield name, (row.casefold().split() for _, row in group)


def train() -> dict[str, int]:
    """Encode corpus order with positive alphabetic IDs. Record nested stops."""
    words: dict[str, int] = {}
    count = alpha = 0
    stops = iter([10**6, 10**7])
    stop = next(stops)
    with (TMP / "train.bin").open("wb") as out, (TMP / "sizes").open("w") as sizes:
        for doc, (_, rows) in enumerate(articles("train"), 1):
            for row in rows:
                codes: list[int] = []
                for w in row:
                    if w not in words:
                        words[w] = (len(words) + 1) * (1 if w.isalpha() else -1)
                    codes.append(words[w])
                count += len(codes)
                alpha += sum(v > 0 for v in codes)
                array("i", [doc, len(codes), *codes]).tofile(out)
            if count >= stop or doc == LIMIT:
                print(doc, count, alpha, len(words), file=sizes)
                stop = next(stops, 10**10)
            if doc == LIMIT:
                break
    return words


def window(name: str, rows: Iterator[list[str]]) -> list[str]:
    """Take a single deterministic internal gap per eligible article."""
    options = [
        (row, i) for row in rows for i in range(8, len(row) - 8) if row[i].isalpha()
    ]
    if not options:
        return []
    digest = hashlib.sha256(name.encode()).digest()
    row, i = options[int.from_bytes(digest, "big") % len(options)]
    return row[i - 8 : i + 9]


def prepare() -> None:
    """Save coded prompts separately from gold IDs."""
    TMP.mkdir(parents=True, exist_ok=True)
    words = train()
    with (TMP / "prompts").open("w") as prompts, (TMP / "gold").open("w") as gold:
        qid = 0
        for split in ("train", "test"):
            for doc, (name, rows) in enumerate(articles(split), 1):
                if split == "train" and doc <= LIMIT:
                    continue
                tokens = window(name, rows)
                if not tokens:
                    continue
                print(name, words.get(tokens[8], -1), file=gold)
                for view in VIEWS:
                    labels = clues(tokens, 8, words, view)
                    print(qid, *(x for pair in labels for x in pair), file=prompts)
                    qid += 1


if __name__ == "__main__":
    prepare()
