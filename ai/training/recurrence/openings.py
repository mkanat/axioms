"""Select all writing positions from training support and the visible text."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT
from ai.training.recurrence.survey import DIRECTORY

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path


class Frame(NamedTuple):
    """The first two Masses after X, and the last three visible ones."""

    first: int
    second: int
    a: int
    b: int
    c: int


class Vocab:
    """Assign new IDs after the complete training vocabulary for unknown Masses."""

    def __init__(self, index: Path) -> None:
        """Count every training use once."""
        self.words = (index / "words").read_text(encoding="utf-8").splitlines()
        self.ids = {word: i for i, word in enumerate(self.words)}
        self.counts = memoryview((index / "counts").read_bytes()).cast("I")
        self.first_new = len(self.words)

    def encode(self, raw: str) -> list[int]:
        """Assign unknown spellings IDs that carry zero observations."""
        out = []
        for w in raw.casefold().split():
            k = self.ids.setdefault(w, len(self.words))
            if k == len(self.words):
                self.words.append(w)
            out.append(k)
        return out

    def widths(self, prefix: list[int]) -> Iterator[int]:
        """Require two letter edges and some letter Mass used under 100,000 times."""
        if len(prefix) < 6 or not self.words[prefix[0]].isalpha():
            return
        distinctive = False
        for w in range(1, min(5, len(prefix) - 5) + 1):
            y = prefix[w - 1]
            if self.words[y].isalpha():
                if y >= self.first_new or self.counts[y + 1] - self.counts[y] < 100000:
                    distinctive = True
                if distinctive:
                    yield w


def read_frames(path: Path) -> dict[Frame, int]:
    """Return only the five positions and the ordinal in the training table."""
    with path.open(encoding="utf-8") as f:
        return {Frame(*map(int, line.split()[:5])): i for i, line in enumerate(f)}


def eligible(
    v: Vocab, frames: dict[Frame, int], line: list[int]
) -> Iterator[tuple[int, list[tuple[int, int]]]]:
    """Each cut sees only its left positions, including at the last real Mass."""
    widths = list(v.widths(line))
    if not widths:
        return
    for q in range(widths[0] + 5, len(line) + 1):
        matches = []
        a, b, c = line[q - 3 : q]
        for w in widths:
            if w + 5 > q:
                break
            key = Frame(line[w], line[w + 1], a, b, c)
            f = frames.get(key)
            if f is not None:
                matches.append((w, f))
        if matches:
            yield q, matches


def write(
    source: Iterable[str], v: Vocab, frames: dict[Frame, int], out: Path, split: str
) -> None:
    """Pass only prefixes to the writers. The answers are read separately."""
    n = queried = sites = rows = 0
    with (
        (out / f"{split}.cuts").open("w", encoding="utf-8") as cuts,
        (out / f"{split}.requests").open("w", encoding="utf-8") as queries,
    ):
        for r, raw in enumerate(source):
            line = v.encode(raw)
            n += len(line)
            used = False
            for q, matches in eligible(v, frames, line):
                used = True
                queried += 1
                sites += len(matches)
                print(r, q, sep="\t", file=cuts)
                pairs = [x for pair in matches for x in pair]
                print(r, q, *line[:q], len(matches), *pairs, file=queries)
            rows += used
    print(
        split,
        n,
        "positions after first token,",
        queried,
        "used on",
        rows,
        "rows,",
        sites,
        "alignments",
    )
    (out / f"{split}.new").write_text(
        "".join(w + "\n" for w in v.words[v.first_new :]), encoding="utf-8"
    )


def run(name: str, split: str) -> None:
    """Write every eligible opening, in file order."""
    folder = ROOT / name
    out = DIRECTORY / name
    v = Vocab(folder / "index")
    frames = read_frames(out / "frames")
    with (folder / f"{split}.txt").open(encoding="utf-8") as source:
        write(source, v, frames, out, split)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("name", default="encyclopedia", nargs="?")
    args = parser.parse_args()
    run(args.name, args.split)
