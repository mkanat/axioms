"""Replay small ledgers directly from the training paragraphs, without postings."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path

RECORD = Struct("<8I")
type Words = tuple[int, ...]
HORIZON = 6
WITNESS_LIMIT = 256
MIN_WIDTH = 3


class Reply(NamedTuple):
    """One recorded decision, including the final survivor after six columns."""

    width: int
    sites: int
    pages: int
    whole: int
    votes: int
    column: int
    first_votes: int
    flags: int

    @property
    def compact(self) -> bool:
        """Tell whether a separate occurrence list must accompany this reply."""
        return self.width >= MIN_WIDTH and self.sites <= WITNESS_LIMIT


class Decision(NamedTuple):
    """Exact reply with all eligible sites in original corpus order."""

    choice: Reply
    sites: Words


SILENT = Decision(Reply(0, 0, 0, 0, 0, 0, 0, 0), ())


def binary(path: Path) -> memoryview[int]:
    """Use native unsigned integers on little-endian machines."""
    return memoryview(path.read_bytes()).cast("I")


def mode[T](keys: Sequence[T]) -> tuple[int, int, bool]:
    """Decide a column from the first appearance of every candidate."""
    counts = Counter(keys)
    n = max(counts.values())
    i = next(k for k, x in enumerate(keys) if counts[x] == n)
    return i, n, sum(x == n for x in counts.values()) > 1


def count(text: Sequence[int], sites: Words, width: int, pages: int) -> Reply:
    """Count the complete replies literally, then vote on consecutive positions."""

    def ending(p: int) -> Words:
        left = tuple(text[p + 1 : p + HORIZON + 1])
        return left[: left.index(0) + 1] if 0 in left else left

    i, n, tied = mode([ending(s) for s in sites])
    live = sites
    first = 0
    flags = int(tied)
    for d in range(1, HORIZON + 1):
        column = [text[p + d] for p in live]
        k, n_support, tie = mode(column)
        if tie:
            flags |= 2
        if d == 1:
            first = n_support
            flags |= 4 if tie else 0
        live = tuple(p for p in live if text[p + d] == column[k])
        if not column[k]:
            break
    return Reply(width, len(sites), pages, sites[i], n, live[0], first, flags)


@dataclass
class Direct:
    """Index requested suffixes by forward scans of raw integer paragraphs."""

    text: Sequence[int]
    page: Sequence[int]
    table: dict[Words, Words]
    results: dict[Words, Decision] = field(default_factory=dict)

    @classmethod
    def prepare(cls, base: Path) -> Direct:
        """Keep short ending positions in physical order, regardless of page."""
        train = base / "links" / "index"
        text = binary(train / "text")
        starts = binary(train / "starts")
        pages = binary(base / "prose" / "train" / "pages")
        page_by_position = [0] * len(text)
        tables: dict[Words, list[int]] = defaultdict(list)
        for r, article in enumerate(pages):
            for p in range(starts[r], starts[r + 1] - 1):
                page_by_position[p] = article
                for w in range(1, min(p - starts[r] + 1, MIN_WIDTH) + 1):
                    tables[tuple(text[p - w + 1 : p + 1])].append(p)
        return cls(text, page_by_position, {k: tuple(v) for k, v in tables.items()})

    def search(self, suffix: Words) -> Words:
        """Reconstruct all matches, including consecutive occurrences on one page."""
        if len(suffix) <= MIN_WIDTH:
            return self.table.get(suffix, ())
        return tuple(
            p
            for p in self.table.get(suffix[-MIN_WIDTH:], ())
            if p + 1 >= len(suffix)
            and tuple(self.text[p - len(suffix) + 1 : p + 1]) == suffix
        )

    def verify(self, prefix: Words, r: Reply, threshold: int) -> Words:
        """Check that the chosen width qualifies and one more position cannot."""
        if r.width > len(prefix):
            raise ValueError("Origin beyond Start")
        if r.width < len(prefix):
            longer = self.search(prefix[-r.width - 1 :])
            seen: set[int] = set()
            for p in longer:
                seen.add(self.page[p])
                if len(seen) >= threshold:
                    raise ValueError(("Longer suffix qualifies", prefix, r, threshold))
        if not r.width:
            result = SILENT
        else:
            w = prefix[-r.width :]
            if w not in self.results:
                origins = self.search(w)
                pages = len({self.page[p] for p in origins})
                if not pages:
                    raise ValueError("Unsupported origin")
                self.results[w] = Decision(
                    count(self.text, origins, len(w), pages), origins
                )
            result = self.results[w]
            if result.choice.pages < threshold:
                raise ValueError("Selected origin lacks page support")
        if r != result.choice:
            raise ValueError(("Wrong decision", prefix, r, result.choice))
        return result.sites if r.compact else ()


def run(base: Path, limit: int = 0) -> None:
    """Check both complete ledgers, regardless of how workers split the input."""
    direct = Direct.prepare(base)
    path = base / "prose" / "dev"
    text = binary(path / "text")
    starts = binary(path / "starts")
    for name, threshold in (("one", 1), ("three", 3)):
        label = f"dev.{limit}.{name}" if limit else f"dev.{name}"
        choices = (base / "prose" / "literal" / label).read_bytes()
        witnesses = binary(base / "prose" / "literal" / f"{label}.witnesses")
        i = offset = 0
        for row, start in enumerate(starts[:-1]):
            for cut in range(start + 1, starts[row + 1]):
                if limit and i >= limit:
                    break
                r = Reply._make(RECORD.unpack_from(choices, i * RECORD.size))
                expected = direct.verify(tuple(text[start:cut]), r, threshold)
                if expected != tuple(witnesses[offset : offset + len(expected)]):
                    raise ValueError(("Incorrect witnesses", i))
                offset += len(expected)
                i += 1
        if i * RECORD.size != len(choices) or offset != len(witnesses):
            raise ValueError("Unexpected extra decisions or witnesses")
        print(name, i, "reproduced decisions,", offset, "compact witnesses")


if __name__ == "__main__":
    run(ROOT / "prose" / "pilot")
