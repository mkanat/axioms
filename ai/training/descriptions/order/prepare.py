"""Project visible placements without sending the short order to the writer."""

from __future__ import annotations

import argparse
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.descriptions.audit import Entities
from ai.training.corpus.descriptions.lookup import DEST
from ai.training.corpus.descriptions.quality import articles

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from typing import TextIO

WORK = DEST / "order"
MAXIMUM = 7
type Order = tuple[str, ...]


class Example(NamedTuple):
    """Store only the two outer occurrences of each target Mass in the paragraph."""

    ordinal: int
    target: Order
    endpoints: dict[str, tuple[int, int]]

    def line(self, *, hidden: bool) -> str:
        """Keep the endpoint fields in exactly the same order as the visible tokens."""
        words = sorted(self.target) if hidden else self.target
        fields = " ".join(str(k) for w in words for k in self.endpoints[w])
        return f"{' '.join(words)}\t{fields}\n"

    def eligible(self) -> bool:
        """Require a nontrivial comparison and allow all permutations."""
        return 2 <= len(self.target) <= MAXIMUM and len(set(self.target)) >= 2


def observed(ordinal: int, first: str, short: str) -> Example:
    """Read the long row once and retain the first and last occurrence of each word."""
    target = tuple(short.split())
    points = dict.fromkeys(target, (0, 0))
    for i, token in enumerate(first.split(), 1):
        if token in points:
            points[token] = (points[token][0] or i, i)
    return Example(ordinal, target, points)


def examples(split: str, folder: Path) -> Iterator[Example]:
    """Use the same case-folded token strings and complete pairs as the quality check."""
    for i, p in enumerate(articles(folder, split)):
        if p.first and p.short:
            yield observed(i, p.first, p.short)


def repeated(source: Path) -> set[str]:
    """Protect all occurrences of any training entity shared with a second page."""
    seen = Entities()
    repeats: set[str] = set()
    with source.open(encoding="utf-8") as records:
        for row in records:
            key = row.rstrip("\n").rsplit("\t", 1)[1]
            if seen.add(key):
                repeats.add(key)
    return repeats


def training(stage: Path, folder: Path) -> None:
    """Isolate teaching text, unexamined reserve and additions for the full comparison."""
    metadata = folder / "train.entities"
    repeats = repeated(metadata)
    n = 0
    with (
        metadata.open(encoding="utf-8") as identities,
        (stage / "teach").open("w", encoding="utf-8") as primary,
        (stage / "extra").open("w", encoding="utf-8") as supplemental,
        (stage / "reserved").open("w", encoding="utf-8") as withheld,
    ):
        for i, (p, metadata_row) in enumerate(
            zip(articles(folder, "train"), identities, strict=True)
        ):
            if not p.first or not p.short:
                continue
            entry = observed(i, p.first, p.short)
            token = metadata_row.rstrip("\n").rsplit("\t", 1)[1]
            duplicate = token in repeats
            line = entry.line(hidden=False)
            if i % 5 and not duplicate:
                primary.write(line)
            else:
                supplemental.write(line)
                if not duplicate and entry.eligible():
                    withheld.write(f"{i}\t{line}")
            n += 1
            if n % 1_000_000 == 0:
                print(n, "pairs projected", flush=True)
    print(n, "complete pairs", len(repeats), "repeated entity IDs", flush=True)


def reserve(source: Path) -> Iterator[Example]:
    """Read the separately set-aside records only after decisions are frozen."""
    with source.open(encoding="utf-8") as records:
        for line in records:
            raw, target, fields = line.split("\t")
            words = tuple(target.split())
            positions = iter(map(int, fields.split()))
            pairs = zip(positions, positions, strict=True)
            info = dict(zip(words, pairs, strict=True))
            item = Example(int(raw), words, info)
            if item.line(hidden=False) != f"{target}\t{fields}" or not item.eligible():
                raise ValueError("Invalid held-out projection")
            yield item


class Questions:
    """Split inputs, answers and rival restrictions into different files."""

    def __init__(self, stack: ExitStack, stage: Path, key: str) -> None:
        """Use only input records in the open writing phase."""

        def output(tail: str) -> TextIO:
            return stack.enter_context(
                (stage / f"{key}.{tail}").open("w", encoding="utf-8")
            )

        self.requests = output("asks")
        self.answers = output("gold")
        self.rivals = output("rivals")
        self.count = 0

    def add(self, item: Example, rival: Order = ()) -> None:
        """Order both rival choices without encoding the answer."""
        self.requests.write(item.line(hidden=True))
        self.answers.write(f"{item.ordinal}\t{' '.join(item.target)}\n")
        if rival:
            first, second = sorted((item.target, rival))
            self.rivals.write(f"{' '.join(first)}\t{' '.join(second)}\n")
        self.count += 1


def prepare(stage: Path, split: str, items: Iterable[Example]) -> None:
    """Use each contrast once, taking the first distinct orders for a complete bag."""
    with ExitStack() as stack:
        all_rows = Questions(stack, stage, split) if split != "reserve" else None
        paired = Questions(stack, stage, f"{split}.paired")
        first: dict[str, Example | None] = {}
        for item in items:
            if not item.eligible():
                continue
            if all_rows:
                all_rows.add(item)
            bag = " ".join(sorted(item.target))
            if bag not in first:
                first[bag] = item
                continue
            other = first[bag]
            if other is None or other.target == item.target:
                continue
            paired.add(other, item.target)
            paired.add(item, other.target)
            first[bag] = None
        print(
            split,
            "requests",
            all_rows.count if all_rows else "paired only",
            "contrasts",
            paired.count // 2,
            flush=True,
        )


def build(split: str) -> None:
    """Publish only complete training or evaluation tables."""
    WORK.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=WORK) as name:
        stage = Path(name)
        if split == "train":
            training(stage, DEST)
        else:
            records = (
                reserve(WORK / "reserved")
                if split == "reserve"
                else examples(split, DEST)
            )
            prepare(stage, split, records)
        for path in stage.iterdir():
            path.replace(WORK / path.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "train", "test", "reserve"))
    build(parser.parse_args().split)
