"""Prepare four direct searches after removing different parts of Mass."""

from __future__ import annotations

import csv
from typing import TYPE_CHECKING

from ai.training.recurrence.checks.exposure.prepare import OUT, ROOT

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

type Words = tuple[str, ...]


def calls(split: str) -> Iterator[dict[str, str]]:
    """Yield transfers, including those where the reply ended early."""
    with (OUT / f"{split}.calls").open(encoding="utf-8") as stream:
        yield from csv.DictReader(stream, delimiter="\t", quoting=csv.QUOTE_NONE)


def strip(word: str) -> str:
    """Keep the letters and numbers within a spelling, ignoring all marks."""
    return word if word.isalnum() else "".join(c for c in word if c.isalnum())


def plain(words: Words) -> Words:
    """Keep nonempty words with punctuation removed."""
    return tuple(clean for word in words if (clean := strip(word)))


def letters(words: Words) -> Words:
    """Keep only original tokens that consist entirely of letters."""
    return tuple(w for w in words if w.isalpha())


def requests() -> list[Words]:
    """Include every six-position transfer, before knowing whether it worked."""
    return sorted(
        {
            tuple(t["reply"].split())
            for split in ("dev", "test")
            for t in calls(split)
            if len(t["reply"].split()) == 6
        }
    )


def convert(index: Path, seen: set[str], needed: set[str]) -> None:
    """Generate the same two projections for each shard's complete vocabulary."""
    counts = memoryview((index / "counts").read_bytes()).cast("I")
    with (
        (index / "words").open(encoding="utf-8") as words,
        (OUT / f"{index.name}.clean").open("w", encoding="utf-8") as dest,
    ):
        for i, token in zip(range(len(counts) - 1), words, strict=True):
            w = token.rstrip("\n")
            if i and counts[i + 1] <= counts[i]:
                raise ValueError("Unused vocabulary entry")
            if w in needed:
                seen.add(w)
            dest.write(("1" if w.isalpha() else "0") + strip(w) + "\n")
    print(index.name, len(counts) - 2, "spellings", flush=True)


def run() -> None:
    """Keep a separate inventory of exact individual spellings."""
    targets = requests()
    with (OUT / "targets").open("w", encoding="utf-8") as f:
        for words in targets:
            a, b = plain(words), letters(words)
            print(len(a), *a, len(b), *b, file=f)
    seen: set[str] = set()
    needed = {w for output in targets for w in output}
    for index in sorted((ROOT / "articles/index").glob("[0-9][0-9]")):
        convert(index, seen, needed)
    (OUT / "known").write_text(
        "".join(w + "\n" for w in sorted(seen)), encoding="utf-8"
    )
    print(len(targets), "distinct answers", len(seen), "known tokens of", len(needed))


if __name__ == "__main__":
    run()
