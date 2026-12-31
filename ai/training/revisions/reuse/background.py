"""Collect unrelated articles' first changes, with one vote per relation per page."""

from __future__ import annotations

from collections import Counter
from hashlib import sha256
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT
from ai.training.revisions.reuse.exchange import Passage, changes, tokens

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.revisions.reuse.exchange import Words


PAIRS = ROOT / "revisions"
OUTPUT = PAIRS / "reuse"
TABLE = OUTPUT / "other.tsv"


def reserve(page: int) -> bool:
    """Set aside one fifth of shared training pages for a separate confirmation."""
    digest = sha256(b"revision-reuse\0" + str(page).encode("ascii")).digest()
    return int.from_bytes(digest) % 5 == 0


def split_name(sample: str) -> str:
    """Access the original split before invoking the additional partition."""
    if sample in {"other", "reserve"}:
        return "train"
    if sample not in {"dev", "test"}:
        raise ValueError("Unknown page source")
    return sample


def partition(page: int, sample: str) -> bool:
    """Training observations and extra confirmation never share a page ID."""
    if sample == "other":
        return not reserve(page)
    return sample != "reserve" or reserve(page)


class Pair(NamedTuple):
    """Canonical shared pair, including global row indices for auditing."""

    page: int
    version: int
    old: int
    new: int
    passage: Passage


def rows(sample: str, source: str) -> Iterator[Pair]:
    """Filter by page ID before breaking any text into words."""
    path = PAIRS / f"{split_name(sample)}.{source}.tsv"
    with path.open(encoding="utf-8") as file:
        for line in file:
            pid, revision, i, j, before, after = line.rstrip("\n").split("\t")
            page = int(pid)
            if partition(page, sample):
                yield Pair(
                    page,
                    int(revision),
                    int(i),
                    int(j),
                    Passage(tokens(before), tokens(after)),
                )


def key(x: Words) -> str:
    """Use the corpus's exact, case-sensitive word spacing."""
    return " ".join(x)


def train() -> None:
    """Collect every distinct exchange without observing any later paragraph."""
    OUTPUT.mkdir(parents=True, exist_ok=True)
    counts: Counter[str] = Counter()
    n = at = 0
    for pair in rows("other", "leads"):
        if pair.old < at:
            raise ValueError("Lead order changed")
        at = pair.old + 1
        n += 1
        seen = dict.fromkeys(f"{key(c.x)}\t{key(c.y)}" for c in changes(pair.passage))
        counts.update(seen.keys())
    # Preserve first-use order for breaking ties in the next pass.
    with TABLE.open("w", encoding="utf-8") as stream:
        for pair_text, count in counts.items():
            print(pair_text, count, sep="\t", file=stream)
    print(n, "pages", len(counts), "changes", counts.total(), "page votes")


class Others:
    """Compare with changes to the very same X made on unrelated pages."""

    def __init__(self, path: Path | None = TABLE) -> None:
        """Allow a missing table only in local examples and unit tests."""
        self.count: dict[str, int] = {}
        self.wins: dict[str, tuple[int, str]] = {}
        self.total: Counter[str] = Counter()
        if path is None:
            return
        with path.open(encoding="utf-8") as stream:
            for line in stream:
                x, y, raw = line.rstrip("\n").split("\t")
                value = int(raw)
                if value <= 0 or f"{x}\t{y}" in self.count:
                    raise ValueError("Invalid background count")
                self.count[f"{x}\t{y}"] = value
                self.total[x] += value
                if value > self.wins.get(x, (0, ""))[0]:
                    self.wins[x] = (value, y)

    def evidence(self, x: Words, y: Words) -> tuple[int, int, Words]:
        """Return support for this change, total changes and the most popular result."""
        source = key(x)
        count = self.count.get(source + "\t" + key(y), 0)
        _, earliest = self.wins.get(source, (0, ""))
        return count, self.total[source], tuple(earliest.split())


if __name__ == "__main__":
    train()
