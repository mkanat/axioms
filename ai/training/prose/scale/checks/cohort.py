"""Check original and projected article boundaries without using the scale builder."""

from __future__ import annotations

import argparse
from bisect import bisect_right
from contextlib import ExitStack
from dataclasses import dataclass
from filecmp import cmp
from hashlib import sha256
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import mapped
from ai.training.prose.run import home

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path
    from typing import BinaryIO


DENOMINATORS = (4096, 512, 64, 8, 2)
TAGS = tuple(f"{side}{d}" for side in "ab" for d in DENOMINATORS)


class Page(NamedTuple):
    """A page as given by the unprojected source."""

    ordinal: int
    page_id: int
    first: int
    stop: int
    fields: list[bytes]

    @property
    def length(self) -> int:
        """Number of nonempty tokenized rows."""
        return self.stop - self.first


def page_stream(base: Path, split: str) -> Iterator[Page]:
    """Check the original partition assignment, uniqueness and complete row ordering."""
    seen = bytearray()
    start = 0
    with (base / "links" / f"{split}.pages").open("rb") as f:
        for ordinal, line in enumerate(f):
            fields = line.split(b"\t", 6)
            if len(fields) != 7 or not line.endswith(b"\n"):
                raise ValueError((ordinal, "Unterminated page"))
            key = int(fields[0])
            if key <= 0 or key >= 2**32 or fields[0] != str(key).encode():
                raise ValueError((ordinal, "Bad page ID"))
            bucket = int(sha256(fields[0]).hexdigest(), 16) % 100
            if {0: "dev", 1: "test"}.get(bucket, "train") != split:
                raise ValueError((ordinal, key, "Partition leakage"))
            block, bit = divmod(key, 8)
            if block >= len(seen):
                seen.extend(bytes(block - len(seen) + 65536))
            if seen[block] & (1 << bit):
                raise ValueError((ordinal, key, "Duplicate ID"))
            seen[block] |= 1 << bit
            first, stop = int(fields[4]), int(fields[5])
            if first != start or stop < first:
                raise ValueError((ordinal, key, "Bad page boundary"))
            yield Page(ordinal, key, first, stop, fields)
            start = stop


def drawn(key: int, *, pilot: bool) -> int:
    """Recover the side from bit 11 and stratum from the remaining low bits."""
    h = sha256(b"scale.prose.train." + str(key).encode()).hexdigest()
    x = int(h[-3:], 16)
    edges = (32, 128, 512, 1024) if pilot else (1, 8, 64, 512)
    return (5 if x & 2048 else 0) + bisect_right(edges, x & 2047)


def members(code: int) -> range:
    """Enumerate all draws containing a page, in order from smallest to largest."""
    if not 0 <= code < 10:
        raise ValueError("Bad assignment")
    return range(code, 5 if code < 5 else 10)


@dataclass(slots=True)
class Projection:
    """Verify metadata, including the unchanged page ID, attribution and revision."""

    tag: str
    stream: BinaryIO
    offsets: memoryview[int]
    original: memoryview[int]
    pages: int = 0
    empty: int = 0
    rows: int = 0
    cursor: int = 0

    @classmethod
    def open(cls, base: Path, tag: str, stack: ExitStack) -> Projection:
        """Open only the projected files, without the writer or any outcomes."""
        root = base / "prose" / "scale" / tag
        for relative in ("links/index/words", "prose/train/letters"):
            a, b = base / relative, root / relative
            if not a.samefile(b) and not cmp(a, b, shallow=False):
                raise ValueError((tag, relative, "Spelling table changed"))
        path = root / "links" / "train.pages"
        index = memoryview(mapped(path.with_suffix(".pages.idx"))).cast("Q")
        original = memoryview(mapped(root / "prose" / "train" / "original")).cast("I")
        if len(index) != len(original) + 1 or index[0] != 0:
            raise ValueError((tag, "Index length"))
        return cls(tag, stack.enter_context(path.open("rb")), index, original)

    def accept(self, page: Page) -> None:
        """Permit just the two paragraph offsets to change."""
        j = self.pages
        if j >= len(self.original) or self.original[j] != page.ordinal:
            raise ValueError((self.tag, j, page.ordinal, "Wrong selection"))
        if not page.length:
            self.empty += 1
        end = self.rows + page.length
        fields = page.fields.copy()
        fields[4:6] = [str(self.rows).encode(), str(end).encode()]
        record = b"\t".join(fields)
        self.cursor += len(record)
        if self.stream.readline() != record or self.offsets[j + 1] != self.cursor:
            raise ValueError((self.tag, j, page.ordinal, "Wrong metadata"))
        self.rows = end
        self.pages += 1

    def end(self) -> None:
        """Reject any excess articles or trailing bytes in a projected draw."""
        if self.pages != len(self.original) or self.stream.read(1):
            raise ValueError((self.tag, "Unused projected pages"))


def training(base: Path, *, pilot: bool) -> list[tuple[str, int, int, int]]:
    """Check every page of both nested draws and the complementary halves."""
    folder = base / "prose" / "scale"
    groups = (folder / "groups").read_bytes()
    raw = memoryview(mapped(base / "prose" / "train" / "pages")).cast("I")
    total = empty = stop = 0
    with ExitStack() as stack:
        parts = [Projection.open(base, k, stack) for k in TAGS]
        for p in page_stream(base, "train"):
            k = drawn(p.page_id, pilot=pilot)
            if p.ordinal >= len(groups) or k != groups[p.ordinal]:
                raise ValueError((p.ordinal, p.page_id, "Wrong stratum"))
            if p.length:
                if raw[p.first] != p.ordinal or raw[p.stop - 1] != p.ordinal:
                    raise ValueError((p.ordinal, "Page endpoint"))
            else:
                empty += 1
            for i in members(k):
                parts[i].accept(p)
            total += 1
            stop = p.stop
        if total != len(groups) or stop != len(raw):
            raise ValueError("Unclaimed training pages or paragraphs")
        for part in parts:
            part.end()
        if any(
            (a + b) != n
            for a, b, n in (
                (parts[4].pages, parts[9].pages, total),
                (parts[4].empty, parts[9].empty, empty),
                (parts[4].rows, parts[9].rows, stop),
            )
        ):
            raise ValueError("Halves do not cover the source")
        return [
            ("full", total, empty, stop),
            *((p.tag, p.pages, p.empty, p.rows) for p in parts),
        ]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    result = training(home(pilot=args.pilot), pilot=args.pilot)
    print("draw\tarticles\tempty\tparagraphs")
    for row in result:
        print(*row, sep="\t")
