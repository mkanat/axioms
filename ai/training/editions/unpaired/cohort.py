"""Select complete books and give each edition its own unlabeled order."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from ai.training.corpus.editions.lookup import (
    DEST,
    EDITIONS,
    Ref,
    Row,
    partition,
)

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

type Words = tuple[str, ...]
type Pair = tuple[Words, Words]
ROOT = DEST / "unpaired"
OUT = ROOT / "cohort"
FRESH = ("one", "two")
PILOT = ("bbe-ylt",)
TEST = ("one-two", "bbe-one", "bbe-two", "ylt-one", "ylt-two")


def reverse(pair: str) -> str:
    """Exchange the two editions."""
    a, b = pair.split("-")
    return f"{b}-{a}"


def directions(pairs: tuple[str, ...]) -> Iterator[str]:
    """Offer both writing directions after a single discovery."""
    for pair in pairs:
        yield pair
        yield reverse(pair)


def folder(edition: str) -> Path:
    """Use the original six renderings or the independently prepared two."""
    if edition in EDITIONS:
        return DEST
    if edition in FRESH:
        return ROOT / "fresh"
    raise ValueError(f"Unknown edition {edition}")


def addresses(root: Path, split: str) -> Iterator[Ref]:
    """Validate book membership and unique canonical order."""
    previous = (-1, 0, 0)
    with (root / f"{split}.ids").open(encoding="utf-8") as f:
        for line in f:
            book, chapter, verse = line.split()
            ref = Ref(book, int(chapter), int(verse))
            if (
                partition(book) != split
                or ref.key() <= previous
                or min(ref.chapter, ref.verse) < 1
            ):
                raise ValueError(f"Out of order or invalid address {ref}")
            previous = ref.key()
            yield ref


def read(path: Path) -> Iterator[Words]:
    """Retain the complete token sequence, including punctuation."""
    with path.open(encoding="utf-8") as f:
        for line in f:
            words = tuple(line.casefold().split())
            if not words or not any(token[0].isalnum() for token in words):
                raise ValueError(f"Empty reading in {path}")
            yield words


def passages(edition: str, split: str, *, restricted: bool) -> Iterator[Words]:
    """Read just one edition, applying a membership mask for old-to-new study."""
    lines = read(folder(edition) / f"{split}.{edition}.txt")
    if not restricted or edition in FRESH:
        yield from lines
        return
    keep = set(addresses(ROOT / "fresh", split))
    for ref, words in zip(addresses(DEST, split), lines, strict=True):
        if ref in keep:
            keep.remove(ref)
            yield words
    if keep:
        raise ValueError("Missing original readings")


def joined(pair: str, split: str) -> Iterator[Row]:
    """Restore editorial pairs for controls, requests and scoring only."""
    a, b = pair.split("-")
    restricted = a in FRESH or b in FRESH
    root = ROOT / "fresh" if restricted else DEST
    for i, (ref, x, y) in enumerate(
        zip(
            addresses(root, split),
            passages(a, split, restricted=restricted),
            passages(b, split, restricted=restricted),
            strict=True,
        )
    ):
        yield Row(i, ref, {a: x, b: y})


def inputs(pair: str, out: Path = OUT) -> None:
    """Strip any input order and pass only the two independent bags of texts."""
    target = out / pair
    target.mkdir(exist_ok=True, parents=True)
    editions = pair.split("-")
    for name, edition in zip(("left", "right"), editions, strict=True):
        inventory = sorted(
            passages(edition, "train", restricted=bool(set(editions) & set(FRESH)))
        )
        with (target / f"{name}.txt").open("w", encoding="utf-8") as f:
            for wording in inventory:
                print(" ".join(wording), file=f)
        print(pair, name, len(inventory), flush=True)
        del inventory


def selection(doc: str | None) -> tuple[str, ...]:
    """Require an explicit stage or unordered pair for each command."""
    parser = argparse.ArgumentParser(description=doc)
    parser.add_argument("scope", choices=("pilot", "test", *PILOT, *TEST))
    args = parser.parse_args()
    return {"pilot": PILOT, "test": TEST}.get(args.scope, (args.scope,))


if __name__ == "__main__":
    for subject in selection(__doc__):
        inputs(subject)
