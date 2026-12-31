"""One independent position per test article and task, chosen without the result."""

from __future__ import annotations

import hashlib
import operator
import re
from collections import defaultdict
from dataclasses import dataclass
from itertools import groupby
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.allpairs.continuing.articles.run import ids
from ai.training.completion.index import ROOT

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

HOME = Path(__file__).parent
WORK = ROOT / "allpairs/distinctions"
LINKS = ROOT / "links"
TEST = ROOT / "prose/test"
TASKS = ("mass", "mobility", "meaning")
OUTSIDE = re.compile(r"[^a-z]")


@dataclass
class Row:
    """Supply the three views for the chosen test paragraph."""

    number: int
    words: list[int]
    letters: bytes
    cuts: set[int]
    links: list[tuple[int, int]]

    def sizes(self) -> tuple[int, int, int]:
        """Every interior letter gap, displacement 1 or 2, and one-token link."""
        return (
            max(0, len(self.letters) - 1),
            max(0, 2 * len(self.words) - 3),
            len(self.links),
        )

    def extract(self, task: int, j: int) -> tuple[int, ...]:
        """Read two flanks without revealing the answer in their offsets."""
        if task == 0:
            return frame(self.letters, j, j + 1, 2 if j + 1 in self.cuts else 1)
        if task == 1:
            cut = len(self.words) - 1
            i, d = (j, 1) if j < cut else (j - cut, 2)
            return frame(self.words, i, i + d, d)
        i, answer = self.links[j]
        return frame(self.words, i, i, answer)


def frame(words: Sequence[int], i: int, j: int, answer: int) -> tuple[int, ...]:
    """Keep side, distance and missing positions."""
    left = [words[i - t] if i >= t else 0 for t in range(1, 5)]
    right = [words[j + t] if j + t < len(words) else 0 for t in range(1, 5)]
    return words[i], 0 if j == i else words[j], *left, *right, answer


def raw(s: str) -> tuple[bytes, set[int]]:
    """Remove nonletters, observing cuts at the remaining token edges."""
    data = bytearray()
    cuts = set()
    for token in s.casefold().split():
        w = OUTSIDE.sub("", token)
        if w:
            if data:
                cuts.add(len(data))
            data.extend(w.encode("ascii"))
    return bytes(data), cuts


def paragraphs() -> Iterator[tuple[int, Row]]:
    """Read the test text with the previously checked page and overlap tables."""
    skip = set()
    with (LINKS / "test.repeats.tsv").open(encoding="utf-8") as table:
        for line in table:
            i, match, *_ = map(int, line.split())
            if match >= 0:
                skip.add(i)
    links: dict[int, list[tuple[int, int]]] = defaultdict(list)
    with (LINKS / "test.links.tsv").open(encoding="utf-8") as table:
        for line in table:
            row, a, b, target = map(int, line.split()[:4])
            if b == a + 1:
                links[row].append((a, target))
    pages = ids(TEST / "pages")
    starts = ids(TEST / "starts")
    tokens = ids(TEST / "text")
    with (LINKS / "test.txt").open(encoding="utf-8") as table:
        for i, line in enumerate(table):
            if i in skip:
                continue
            words = list(tokens[starts[i] : starts[i + 1] - 1])
            if len(words) != len(line.split()) or not words:
                raise ValueError("Misaligned test text")
            letters, cuts = raw(line)
            yield pages[i], Row(i, words, letters, cuts, links[i])


def select(rows: list[Row], article: int, task: int) -> tuple[int, ...] | None:
    """Select an eligible index by page ordinal, without seeing outcome values."""
    sizes = [r.sizes()[task] for r in rows]
    if not sum(sizes):
        return None
    key = hashlib.sha256(f"{article}/{TASKS[task]}".encode()).digest()
    slot = int.from_bytes(key, "big") % sum(sizes)
    for row, size in zip(rows, sizes, strict=True):
        if slot < size:
            return article, row.number, slot, *row.extract(task, slot)
        slot -= size
    raise ValueError("Out-of-range choice")


def main() -> None:
    """Make one text file per question, with the answer in its last field."""
    WORK.mkdir(parents=True, exist_ok=True)
    files: list[list[str]] = [[] for _ in TASKS]
    for page, group in groupby(paragraphs(), key=operator.itemgetter(0)):
        rows = [r for _, r in group]
        for i, lines in enumerate(files):
            q = select(rows, page, i)
            if q:
                lines.append(" ".join(map(str, q)) + "\n")
    for task, data in zip(TASKS, files, strict=True):
        (WORK / f"{task}.query").write_text("".join(data), encoding="utf-8")
        print(task, len(data))


if __name__ == "__main__":
    main()
