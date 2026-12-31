"""Repeat full-row matching directly and check the reported long passages in text."""

from __future__ import annotations

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.corpus.articles.lookup import Articles
from ai.training.corpus.articles.overlap import LIMIT, OUT, read
from ai.training.corpus.articles.prepare import DEST

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.corpus.articles.overlap import Match

HOLDOUTS = ("dev", "test")


def lines(split: str) -> Iterator[str]:
    """Read exactly one original paragraph, folding case and keeping punctuation."""
    with (DEST / f"{split}.txt").open(encoding="utf-8") as stream:
        for line in stream:
            yield line.casefold()


def literal() -> None:
    """Check exact occurrences anywhere in training with a plain dictionary."""
    counted = {
        line: False for split in HOLDOUTS for line in lines(split) if line != "\n"
    }
    for line in lines("train"):
        if line in counted:
            counted[line] = True
    for split in HOLDOUTS:
        bits = bytes(int(counted.get(line, False)) for line in lines(split))
        with TemporaryDirectory(dir=DEST) as tmp:
            stage = Path(tmp) / f"{split}.literal"
            stage.write_bytes(bits)
            stage.replace(DEST / stage.name)
        print(split, len(bits), "rows", sum(bits), "repeats", flush=True)


def validate(a: Articles, query: str, match: Match) -> None:
    """Check both ends against a second source of row boundaries."""
    page = a.by_row(match.train_row)
    raw = a.paragraphs(page)[match.train_row - page.first].casefold().split()
    words = query.split()
    left = words[match.start : match.start + match.width]
    right = raw[match.train_start : match.train_start + match.width]
    extends_left = (
        match.start
        and match.train_start
        and words[match.start - 1] == raw[match.train_start - 1]
    )
    extends_right = (
        match.start + match.width < len(words)
        and match.train_start + match.width < len(raw)
        and words[match.start + match.width] == raw[match.train_start + match.width]
    )
    if len(left) != match.width or left != right or (words == raw) != match.whole:
        raise ValueError(f"Changed span in training row {match.train_row}")
    if extends_left or extends_right:
        raise ValueError(f"Incomplete span in training row {match.train_row}")


def verify(split: str) -> None:
    """Check every full-row decision and the coordinates of each long witness."""
    training = Articles("train")
    matches = read(OUT / f"{split}.tsv")
    more = next(matches, None)
    bits = (DEST / f"{split}.literal").read_bytes()
    total = 0
    for i, (line, seen) in enumerate(zip(lines(split), bits, strict=True)):
        hit = more[1] if more and more[0] == i else None
        if bool(seen) != bool(hit and hit.whole):
            raise ValueError(f"Unexpected full-row decision in {split} row {i}")
        if hit:
            if hit.width >= LIMIT:
                validate(training, line, hit)
                total += 1
            more = next(matches, None)
    if more is not None:
        raise ValueError("Unmatched rows")
    print(split, len(bits), "full-row decisions", total, "long witnesses checked")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", choices=("literal", "spans", "both"), default="both")
    option = parser.parse_args().only
    if option != "spans":
        literal()
    if option != "literal":
        for split in HOLDOUTS:
            verify(split)
