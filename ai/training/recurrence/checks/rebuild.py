"""Rebuild the input counts, indices and query positions from the lead text."""

from __future__ import annotations

import argparse
from array import array
from collections import Counter
from itertools import accumulate
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterator
    from typing import BinaryIO

BASE = Path("tmp/symbols/encyclopedia")
STUDY = Path("tmp/symbols/recurrence/encyclopedia")
BATCH = 50_000


def expect(stream: BinaryIO, data: array[int]) -> None:
    """Compare a batch of token IDs to the original binary stream."""
    if stream.read(len(data) * data.itemsize) != data.tobytes():
        raise ValueError(f"Incorrect batch in {stream.name}")


def source_ids(folder: Path, split: str) -> set[int]:
    """Reject repeated page IDs outright."""
    ids: set[int] = set()
    with (folder / f"{split}.ids").open(encoding="utf-8") as stream:
        for token in stream:
            page = int(token)
            if page in ids:
                raise ValueError("Duplicate page ID")
            ids.add(page)
    return ids


def rebuild_train(root: Path = BASE, study: Path = STUDY) -> None:
    """Compare the complete recurrence inputs against prepared text."""
    pages = len(source_ids(root, "train"))
    index = root / "index"
    ids = {"": 0}
    counts: Counter[int] = Counter()
    size = 2
    starts: array[int] = array("I")
    data: array[int] = array("I", [0, 0])
    with (
        (index / "text").open("rb") as text,
        (root / "train.txt").open(encoding="utf-8") as rows,
    ):
        for raw in rows:
            starts.append(size)
            words = [ids.setdefault(w, len(ids)) for w in raw.casefold().split()]
            counts.update(words)
            data.extend(words)
            data.append(0)
            size += 1 + len(words)
            if len(starts) % BATCH == 0:
                expect(text, data)
                data = array("I")
        expect(text, data)
        if text.read(1) or len(starts) != pages:
            raise ValueError("Wrong number of training positions or rows")
    starts.append(size)
    if starts.tobytes() != (index / "starts").read_bytes():
        raise ValueError("Incorrect row starts")
    check = array("I", accumulate((counts[i] for i in range(len(ids))), initial=0))
    if check.tobytes() != (index / "counts").read_bytes():
        raise ValueError("Incorrect counts")
    if bytes(w.isalpha() for w in ids) != (study / "characters").read_bytes():
        raise ValueError("Wrong alphabetic status")
    with (index / "words").open(encoding="utf-8") as words:
        for i, original in zip(ids, words, strict=True):
            if i + "\n" != original:
                raise ValueError("Different vocabulary order")
    print(
        "Training verified",
        pages,
        "pages",
        len(ids) - 1,
        "Masses",
        counts.total(),
        "tokens",
    )


def openings(
    row: list[int],
    frames: dict[tuple[int, ...], int],
    letters: bytes,
    rare: bytes,
) -> Iterator[tuple[int, list[int]]]:
    """Test the conditions on each possible opening Collection directly."""
    if len(row) < 6 or not letters[row[0]]:
        return
    eligible = []
    for width in range(1, min(len(row) - 5, 5) + 1):
        x = row[:width]
        if letters[x[-1]] and any(rare[token] for token in x):
            eligible.append(width)
    for cut in range(6, len(row) + 1):
        answers = []
        for width in eligible:
            if cut - width < 5:
                continue
            key = (*row[width : width + 2], *row[cut - 3 : cut])
            if key in frames:
                answers.extend((width, frames[key]))
        if answers:
            yield cut, answers


def rebuild_queries(split: str, root: Path = BASE, study: Path = STUDY) -> None:
    """Validate every prefix, cut, width and frame ID in stream order."""
    files = source_ids(root, split)
    if files & source_ids(root, "train"):
        raise ValueError("Split has a page in training")
    index = root / "index"
    with (index / "words").open(encoding="utf-8") as words:
        ids = {s.removesuffix("\n"): i for i, s in enumerate(words)}
    fresh = len(ids)
    with (study / f"{split}.new").open(encoding="utf-8") as extra:
        for s in extra:
            word = s.removesuffix("\n")
            if word in ids:
                raise ValueError("Duplicate extra word")
            ids[word] = len(ids)
    letters = bytes(s.isalpha() for s in ids)
    c = memoryview((index / "counts").read_bytes()).cast("I")
    rare = bytes(
        letters[i] and (i + 1 >= len(c) or c[i + 1] < c[i] + 100_000)
        for i in range(len(ids))
    )
    with (study / "frames").open(encoding="utf-8") as keys:
        frames = {
            tuple(int(n) for n in line.split()[:5]): i for i, line in enumerate(keys)
        }
    pages = prompts = options = 0
    with (
        (root / f"{split}.txt").open(encoding="utf-8") as raw,
        (study / f"{split}.requests").open(encoding="utf-8") as requests,
        (study / f"{split}.cuts").open(encoding="utf-8") as cuts,
    ):
        for r, line in enumerate(raw):
            pages += 1
            row = [ids[w] for w in line.casefold().split()]
            for word in row:
                if word > fresh:
                    raise ValueError("New ID supplied ahead of first appearance")
                fresh += word == fresh
            for cut, pairs in openings(row, frames, letters, rare):
                if list(map(int, cuts.readline().split())) != [r, cut]:
                    raise ValueError(f"Mismatch in cuts at {r}, {cut}")
                expected = [r, cut, *row[:cut], len(pairs) // 2, *pairs]
                if list(map(int, requests.readline().split())) != expected:
                    raise ValueError(f"Mismatch in requests at {r}, {cut}")
                prompts += 1
                options += len(pairs) // 2
        if requests.read(1) or cuts.read(1) or pages != len(files) or fresh != len(ids):
            raise ValueError("Mismatched file lengths")
    print(split, "verified", pages, "pages", prompts, "cuts", options, "options")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("train", "dev", "test"))
    choice = parser.parse_args().split
    if choice == "train":
        rebuild_train()
    else:
        rebuild_queries(choice)
