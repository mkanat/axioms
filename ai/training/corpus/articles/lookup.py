"""Seek to an article by page ID, position in the original split or paragraph."""

from __future__ import annotations

import argparse
import mmap
import tempfile
from array import array
from bisect import bisect_left, bisect_right
from itertools import islice, pairwise
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus import encyclopedia
from ai.training.corpus.articles.prepare import DEST, SPLITS, leads

if TYPE_CHECKING:
    from collections.abc import Iterator


class Page(NamedTuple):
    """Number articles and paragraphs from zero, with an exclusive stop."""

    number: int
    page: str
    first: int
    stop: int
    title: str
    tokens: int


def mapped(path: Path) -> mmap.mmap:
    """Open a prepared file without copying all of its contents into memory."""
    with path.open("rb") as stream:
        return mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ)


class Articles:
    """Locate the same article across unmodified leads and full paragraphs."""

    def __init__(self, split: str, dest: Path = DEST) -> None:
        """Open the compact tables of row and byte offsets."""
        folder = dest / "locations" / split
        self.ids: memoryview[int] = memoryview(mapped(folder / "ids")).cast("I")
        self.rows: memoryview[int] = memoryview(mapped(folder / "rows")).cast("I")
        self.amount: memoryview[int] = memoryview(mapped(folder / "tokens")).cast("Q")
        self.offsets: memoryview[int] = memoryview(mapped(folder / "text")).cast("Q")
        self.titles: memoryview[int] = memoryview(mapped(folder / "titles")).cast("Q")
        self._text = mapped(dest / f"{split}.txt")
        self._pages = mapped(dest / f"{split}.pages")
        self._runs = [
            int(s) for s in (folder / "runs").read_text(encoding="utf-8").split()
        ]
        if (
            self._runs[0] != 0
            or self._runs[-1] != len(self)
            or self.offsets[-1] != len(self._text)
            or self.titles[-1] != len(self._pages)
            or any(
                len(c) != len(self) + 1
                for c in (self.rows, self.amount, self.offsets, self.titles)
            )
        ):
            raise ValueError("Incomplete article lookup")

    def __len__(self) -> int:
        """Return the number of articles."""
        return len(self.ids)

    def at(self, i: int) -> Page:
        """Read the row at position i of the matching lead corpus."""
        if not 0 <= i < len(self):
            raise IndexError(i)
        line = self._pages[self.titles[i] : self.titles[i + 1]]
        title = line.removesuffix(b"\n").split(b"\t", 3)[3].decode()
        return Page(
            i,
            str(self.ids[i]),
            self.rows[i],
            self.rows[i + 1],
            title,
            self.amount[i + 1] - self.amount[i],
        )

    def by_id(self, page_id: str | int) -> Page:
        """Search each increasing run of IDs, keeping the original article order."""
        value = int(page_id)
        for a, b in pairwise(self._runs):
            i = bisect_left(self.ids, value, a, b)
            if i < b and self.ids[i] == value:
                return self.at(i)
        raise KeyError(page_id)

    def by_row(self, row: int) -> Page:
        """Find the page containing a global paragraph number in this split."""
        return self.at(bisect_right(self.rows, row) - 1)

    def paragraphs(self, page: Page) -> list[str]:
        """Keep original case and positions, including a possible empty token row."""
        i = page.number
        if not 0 <= i < len(self) or str(self.ids[i]) != page.page:
            raise ValueError("Page from another split")
        body = self._text[self.offsets[i] : self.offsets[i + 1]]
        return body.removesuffix(b"\n").decode().split("\n")


def check_rows(page: bytes, lead: bytes, ids: bytes, text: bytes, n: int) -> int:
    """Verify every article's coverage and recover its exact number of positions."""
    if (
        ids != (page + b"\n") * n
        or not text.startswith(lead + b"\n")
        or text.count(b"\n") != n
    ):
        raise ValueError(f"Changed page boundaries for {page!r}")
    empty = sum(not p for p in text[:-1].split(b"\n")) if b"\n\n" in text else 0
    return text.count(b" ") + n - empty


def measured(
    split: str, dest: Path, source: Path
) -> Iterator[tuple[int, int, int, int, int]]:
    """Yield ID, final row, positions and byte lengths for each verified article."""
    start = 0
    with (
        (dest / f"{split}.pages").open("rb") as pages,
        (dest / f"{split}.txt").open("rb") as body,
        (dest / f"{split}.ids").open("rb") as index,
    ):
        for line, ref in zip(pages, leads(source, split), strict=True):
            page, title, lead = ref
            doc, first, stop, heading = line.removesuffix(b"\n").split(b"\t", 3)
            n = int(stop) - int(first)
            if (
                n <= 0
                or start != int(first)
                or (doc, heading) != (page, title)
                or str(int(page)).encode() != page
            ):
                raise ValueError(f"Inconsistent page {page!r}")
            labels = index.read((len(page) + 1) * n)
            block = b"".join(islice(body, n))
            tokens = check_rows(page, lead, labels, block, n)
            start = int(stop)
            yield int(page), start, tokens, len(block), len(line)
        if index.read(1) or body.read(1):
            raise ValueError("Trailing paragraphs")


def build(split: str, dest: Path = DEST, source: Path = encyclopedia.DEST) -> None:
    """Audit the emitted text against the leads, then publish compact offsets."""
    ids: array[int] = array("I")
    rows: array[int] = array("I", [0])
    amount: array[int] = array("Q", [0])
    offsets: array[int] = array("Q", [0])
    titles: array[int] = array("Q", [0])
    runs = [0]
    for page, stop, tokens, characters, header in measured(split, dest, source):
        if ids and ids[-1] >= page:
            runs.append(len(ids))
        ids.append(page)
        rows.append(stop)
        amount.append(amount[-1] + tokens)
        offsets.append(offsets[-1] + characters)
        titles.append(titles[-1] + header)
    if len(set(ids)) != len(ids):
        raise ValueError("Repeated page ID")
    runs.append(len(ids))
    folder = dest / "locations" / split
    folder.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        stage = Path(tmp)
        for name, table in (
            ("ids", ids),
            ("rows", rows),
            ("tokens", amount),
            ("text", offsets),
            ("titles", titles),
        ):
            with (stage / name).open("wb") as out:
                table.tofile(out)
            (stage / name).replace(folder / name)
        (stage / "runs").write_text(" ".join(map(str, runs)) + "\n", encoding="utf-8")
        (stage / "runs").replace(folder / "runs")
    print(
        split,
        len(ids),
        "articles",
        rows[-1],
        "paragraphs",
        amount[-1],
        "tokens",
        len(runs) - 1,
        "runs",
        flush=True,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("splits", nargs="*", default=SPLITS)
    for split in parser.parse_args().splits:
        if split not in SPLITS:
            parser.error("Valid splits are train, dev and test")
        build(split)
