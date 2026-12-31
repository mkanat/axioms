"""Check the complete projection and every selected contrast after freezing choices."""

from __future__ import annotations

import argparse
from array import array
from contextlib import ExitStack
from itertools import pairwise
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.descriptions.lookup import DEST
from ai.training.descriptions.order.prepare import WORK

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path
    from typing import TextIO


def duplicates(path: Path) -> set[str]:
    """Sort identifiers in disjoint buckets to find all repeated entity IDs."""
    buckets = [array("I") for _ in range(128)]
    with path.open(encoding="utf-8") as metadata:
        for line in metadata:
            key = line.split()[-1]
            if key != "-":
                number = int(key[1:])
                buckets[number % len(buckets)].append(number)
    return {
        f"Q{a}" for bucket in buckets for a, b in pairwise(sorted(bucket)) if a == b
    }


class Record(NamedTuple):
    """An independently computed reference and projected row."""

    ordinal: int
    words: tuple[str, ...]
    coordinates: tuple[tuple[int, int], ...]

    def visible(self) -> str:
        """Sort the words WITH their already determined locations."""
        pairs = sorted(zip(self.words, self.coordinates, strict=True))
        return Record(
            self.ordinal, tuple(w for w, _ in pairs), tuple(k for _, k in pairs)
        ).training()

    def training(self) -> str:
        """Write locations in target order, as observed during training."""
        digits = " ".join(str(x) for pair in self.coordinates for x in pair)
        return f"{' '.join(self.words)}\t{digits}\n"

    def allowed(self) -> bool:
        """Retain only descriptions that admit at least two distinct orders."""
        return 2 <= len(self.words) <= 7 and len(set(self.words)) > 1


def projected(first: str, short: str, i: int) -> Record:
    """Find the outer occurrences by searching from both ends of the paragraph."""
    tokens = first.casefold().split()
    reverse = tokens[::-1]
    words = tuple(short.casefold().split())
    coordinates = tuple(
        (tokens.index(w) + 1, len(tokens) - reverse.index(w)) if w in tokens else (0, 0)
        for w in words
    )
    return Record(i, words, coordinates)


def train(source: Path, folder: Path) -> tuple[int, int, int]:
    """Compare all training rows and check reserve membership from original ordinals."""
    metadata = source / "train.entities"
    repeated = duplicates(metadata)
    with (
        metadata.open(encoding="utf-8") as ids,
        (source / "train.first.txt").open(encoding="utf-8") as first,
        (source / "train.clean.txt").open(encoding="utf-8") as short,
        (folder / "teach").open(encoding="utf-8") as regular,
        (folder / "extra").open(encoding="utf-8") as other,
        (folder / "reserved").open(encoding="utf-8") as reserved,
    ):
        primary = additional = eligible = 0
        for i, (longer, label, row) in enumerate(zip(first, short, ids, strict=True)):
            if longer == "\n" or label == "\n":
                continue
            expected = projected(longer, label, i)
            duplicate = row.split()[-1] in repeated
            withheld = (i % 5 == 0) or duplicate
            file = other if withheld else regular
            projected_text = expected.training()
            if file.readline() != projected_text:
                raise ValueError(f"Teaching projection differs at training ordinal {i}")
            primary += not withheld
            additional += withheld
            if withheld and not duplicate and expected.allowed():
                if reserved.readline() != f"{i}\t{projected_text}":
                    raise ValueError(f"Reserved row differs at training ordinal {i}")
                eligible += 1
        if any(file.readline() for file in (regular, other, reserved)):
            raise ValueError("Extra teaching records")
        return primary, additional, eligible


def records(split: str, source: Path, folder: Path) -> Iterator[Record]:
    """Read original paired text, or the separately verified reserve projection."""
    if split == "reserve":
        with (folder / "reserved").open(encoding="utf-8") as stream:
            for line in stream:
                ordinal, text, points = line.split("\t")
                numbers = list(map(int, points.split()))
                coordinates = tuple(zip(numbers[::2], numbers[1::2], strict=True))
                yield Record(int(ordinal), tuple(text.split()), coordinates)
    else:
        with (
            (source / f"{split}.first.txt").open(encoding="utf-8") as first,
            (source / f"{split}.clean.txt").open(encoding="utf-8") as short,
        ):
            for i, (a, b) in enumerate(zip(first, short, strict=True)):
                if a != "\n" and b != "\n":
                    yield projected(a, b, i)


class Questions:
    """Check all reference files without consulting any responses."""

    def __init__(self, stack: ExitStack, folder: Path, prefix: str) -> None:
        """Open each expected generated file once."""

        def reader(suffix: str) -> TextIO:
            path = folder / f"{prefix}.{suffix}"
            return stack.enter_context(path.open(encoding="utf-8"))

        self.labels = reader("gold")
        self.inputs = reader("asks")
        self.options = reader("rivals")
        self.count = 0

    def check(self, question: str, answer: str, options: str = "") -> None:
        """Check each supplied order and both alternatives independently."""
        if self.inputs.readline() != question or self.labels.readline() != answer:
            raise ValueError("Mismatched question or answer")
        if options and self.options.readline() != options:
            raise ValueError("Mismatched alternatives")
        self.count += 1

    def finish(self) -> None:
        """Fail on extra rows as well as missing ones."""
        if self.labels.readline() or self.inputs.readline() or self.options.readline():
            raise ValueError("Extra questions, labels or options")


def verify(split: str, source: Path, folder: Path) -> tuple[int, int]:
    """Keep only the first distinct alternative for each generated multiset."""
    with ExitStack() as stack:
        complete = None if split == "reserve" else Questions(stack, folder, split)
        pairs = Questions(stack, folder, split + ".paired")
        initial: dict[str, str] = {}
        complete_bags: set[str] = set()
        n = 0
        for item in records(split, source, folder):
            if not item.allowed():
                continue
            n += 1
            visible = item.visible()
            key = visible.split("\t")[0]
            target = " ".join(item.words)
            label = f"{item.ordinal}\t{target}\n"
            if complete:
                complete.check(visible, label)
            if key in complete_bags:
                continue
            if key not in initial:
                initial[key] = label + visible
                continue
            first, prev = initial[key].split("\n", 1)
            earlier = first.split("\t")[1]
            if earlier == target:
                continue
            choices = sorted((target.split(), earlier.split()))
            pair = "\t".join(" ".join(words) for words in choices) + "\n"
            pairs.check(prev, first + "\n", pair)
            pairs.check(visible, label, pair)
            complete_bags.add(key)
            del initial[key]
        if complete:
            complete.finish()
        pairs.finish()
        return n, pairs.count // 2


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("train", "dev", "reserve", "test"))
    chosen = parser.parse_args().split
    if chosen == "train":
        main, extra, held = train(DEST, WORK)
        print("verified", main, "main", extra, "extra", held, "eligible reserve")
    else:
        requests, matches = verify(chosen, DEST, WORK)
        print(chosen, "verified", requests, "eligible", matches, "contrasts")
