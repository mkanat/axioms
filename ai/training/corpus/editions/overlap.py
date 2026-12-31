"""Find shared runs of words across editions, even across changes of punctuation."""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.editions.lookup import DEST, EDITIONS, rows

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

MINIMUM = 8
type Words = tuple[str, ...]


def letters(text: Iterable[str]) -> Words:
    """Case-fold, then drop every token that is not wholly alphabetic."""
    return tuple(w for w in map(str.casefold, text) if w.isalpha())


class Verse(NamedTuple):
    """One spelling of a numbered unit, with punctuation already set aside."""

    row: int
    edition: str
    words: Words


class Match(NamedTuple):
    """One longest match per target edition, at offsets in projected words."""

    row: int
    edition: str
    start: int
    count: int
    source: int
    version: str
    position: int

    def tsv(self) -> str:
        """Render a record for inspection or later screening."""
        return "\t".join(map(str, self))

    @classmethod
    def parse(cls, line: str) -> Match:
        """Read a record without using any text."""
        i, e, j, n, r, v, p = line.split()
        return cls(int(i), e, int(j), int(n), int(r), v, int(p))


def overlaps(split: str, source: str = "train", root: Path = DEST) -> Iterator[Match]:
    """Read all source witnesses. The default screen uses only the earlier training text."""
    if (split, source) not in {
        ("dev", "train"),
        ("test", "train"),
        ("test", "dev"),
        ("dev", "pg19"),
        ("test", "pg19"),
    }:
        raise ValueError(f"No comparison of {split} with {source}")
    with (root / f"{split}.against-{source}.tsv").open(encoding="utf-8") as stream:
        for line in stream:
            yield Match.parse(line)


def flagged(split: str, source: str = "train", root: Path = DEST) -> set[int]:
    """Find rows matching the given source in any of the six editions."""
    return {hit.row for hit in overlaps(split, source, root)}


def projected(
    split: str, root: Path = DEST, *, literal: bool = False
) -> Iterator[Verse]:
    """Preserve original row numbers and reading order."""
    for r in rows(split, root=root):
        for e in EDITIONS:
            original = r.text[e]
            words = tuple(map(str.casefold, original)) if literal else letters(original)
            yield Verse(r.row, e, words)


def windows(words: Words, width: int) -> Iterator[tuple[int, Words]]:
    """Keep windows within one source unit."""
    for i in range(len(words) - width + 1):
        yield i, words[i : i + width]


def matches(targets: Iterable[Verse], source: Iterable[Verse]) -> Iterator[Match]:
    """Locate every matching window, extend right, and keep a longest occurrence."""
    index: dict[Words, list[tuple[Verse, int]]] = defaultdict(list)
    widths: set[int] = set()
    for t in targets:
        w = min(len(t.words), MINIMUM)
        if not w:
            continue
        widths.add(w)
        for i, key in windows(t.words, w):
            index[key].append((t, i))
    chosen: dict[tuple[int, str], Match] = {}
    for u in source:
        for w in sorted(widths):
            for pos, key in windows(u.words, w):
                for t, i in index.get(key, ()):
                    # A run extending left was already tried at its beginning.
                    if i and pos and t.words[i - 1] == u.words[pos - 1]:
                        continue
                    count = w
                    while (
                        i + count < len(t.words)
                        and pos + count < len(u.words)
                        and t.words[i + count] == u.words[pos + count]
                    ):
                        count += 1
                    slot = (t.row, t.edition)
                    if slot not in chosen or count > chosen[slot].count:
                        chosen[slot] = Match(
                            t.row, t.edition, i, count, u.row, u.edition, pos
                        )
    for k in sorted(chosen):
        yield chosen[k]


def record(
    split: str, source: str, evidence: Iterable[Match], root: Path = DEST
) -> None:
    """Store only locations of matches. Report how many rows they affect."""
    out = root / f"{split}.against-{source}.tsv"
    with TemporaryDirectory(dir=root) as stage:
        path = Path(stage) / out.name
        with path.open("w", encoding="utf-8") as f:
            for item in evidence:
                print(item.tsv(), file=f)
        path.replace(out)
    print(split, source, len(flagged(split, source, root)), "rows", flush=True)


def run(root: Path = DEST) -> None:
    """Screen the two held-out splits without assuming an external corpus."""
    for split, source in (("dev", "train"), ("test", "train"), ("test", "dev")):
        found = matches(projected(split, root), projected(source, root))
        record(split, source, found, root)


if __name__ == "__main__":
    run()
