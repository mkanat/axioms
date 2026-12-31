"""After issuance, reconstruct the common openings from the original paragraph strings."""

from __future__ import annotations

import argparse
from collections import Counter
from contextlib import ExitStack
from hashlib import sha256
from typing import TYPE_CHECKING

from ai.training.corpus.articles.lookup import mapped
from ai.training.prose.run import home
from ai.training.prose.scale.checks.cohort import page_stream

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path
    from typing import TextIO

PARTS = ("main", "dense", "wide", "free")


def number(domain: str, key: int) -> int:
    """Use the hexadecimal integer for a specific source page and draw."""
    return int(
        sha256(
            b"scale.prose." + domain.encode() + b"." + str(key).encode()
        ).hexdigest(),
        16,
    )


def requests(
    key: int, widths: list[int]
) -> Iterator[tuple[int, int, int, tuple[str, ...]]]:
    """Return article-local position, row, visible length and corresponding ledgers."""
    size = sum(widths)
    if not size:
        return
    anchor = number("cut", key) % size
    take_free = number("free", key) & 7 == 0
    indices = {anchor}
    if number("dense", key) & 15 == 0:
        for i in range(1, 12):
            p = (12 * anchor + i * size) // 12
            indices.add(p if p < size else p - size)
    start = row = 0
    for j in sorted(indices):
        while j >= start + widths[row]:
            start += widths[row]
            row += 1
        labels = ("wide", "dense")
        if j == anchor:
            labels = ("wide", "main", "free") if take_free else ("wide", "main")
        yield j, row, j - start + 1, labels


def used(base: Path, split: str, text: memoryview[int]) -> dict[int, str]:
    """Decode every spelling in the evaluation texts, retaining only used IDs."""
    root = base / "prose" / split
    exact = set(text)
    spells = (root / "new").read_text(encoding="utf-8").splitlines()
    novel = set(spells)
    if len(novel) != len(spells) or "" in novel:
        raise ValueError("Bad extension vocabulary")
    labels = (root / "letters").read_bytes()
    found = {}
    known = 0
    with (base / "links" / "index" / "words").open(encoding="utf-8") as f:
        for i, line in enumerate(f):
            word = line.rstrip("\n")
            if word in novel:
                raise ValueError("A new spelling is already present")
            if i in exact:
                found[i] = word
            known += 1
    found.update(enumerate(spells, known))
    if found.keys() != exact or found[0] != "" or len(labels) != known + len(spells):
        raise ValueError("Unassigned spelling")
    if any(labels[i] != word.isalpha() for i, word in found.items()):
        raise ValueError("Inconsistent alphabet flag")
    return found


class Decode:
    """Read original text, independent IDs and the encoded query rows in parallel."""

    def __init__(self, stack: ExitStack, base: Path, split: str) -> None:
        """Read the fully visible source only after all writer outputs have been sealed."""
        folder = base / "prose" / split
        self.text = memoryview(mapped(folder / "text")).cast("I")
        self.starts = memoryview(mapped(folder / "starts")).cast("I")
        self.pages = memoryview(mapped(folder / "pages")).cast("I")
        self.terms = used(base, split, self.text)
        self.words = stack.enter_context(
            (base / "links" / f"{split}.txt").open(encoding="utf-8")
        )
        self.ids = stack.enter_context(
            (base / "links" / f"{split}.ids").open(encoding="ascii")
        )
        if tuple(self.text[:2]) != (0, 0):
            raise ValueError("Missing initial boundary")
        self.n = 0
        self.rows = 0

    def check(self, ordinal: int, page_id: int) -> int:
        """Reconstruct one paragraph from spellings, including punctuation and End."""
        i = self.rows
        if self.pages[i] != ordinal or int(self.ids.readline()) != page_id:
            raise ValueError((i, "Different article in the encoded sequence"))
        expected = self.words.readline().casefold().split()
        start = self.n + i + 2
        length = len(expected)
        if not length or self.starts[i] != start or self.text[start + length] != 0:
            raise ValueError((i, "Bad row boundary"))
        actual = [self.terms[w] for w in self.text[start : start + length]]
        if actual != expected:
            raise ValueError((i, "Unexpected paragraph"))
        self.n += length
        self.rows += 1
        return length

    def end(self) -> None:
        """Reject trailing input and require all requests to be real."""
        if any(
            (
                len(self.starts) != self.rows + 1,
                len(self.pages) != self.rows,
                self.starts[-1] != len(self.text),
                len(self.text) != self.n + self.rows + 2,
                self.ids.read(1),
                self.words.read(1),
            )
        ):
            raise ValueError("Trailing paragraphs")


def paths(stack: ExitStack, base: Path, split: str) -> dict[str, TextIO]:
    """Find all four original opening ledgers for this split."""
    result: dict[str, TextIO] = {}
    for part in PARTS:
        suffix = "" if part == "main" else "." + part
        path = base / "prose" / "scale" / f"{split}{suffix}.tsv"
        result[part] = stack.enter_context(path.open(encoding="ascii"))
    return result


def verify(base: Path, split: str) -> Counter[str]:
    """Check opening addresses without using the published sampling or encoding code."""
    tally: Counter[str] = Counter()
    with ExitStack() as stack:
        source = Decode(stack, base, split)
        ledgers = paths(stack, base, split)
        for p in page_stream(base, split):
            tally["articles"] += 1
            if p.length == 0:
                tally["empty"] += 1
                continue
            first = source.n
            widths = [source.check(p.ordinal, p.page_id) for _ in range(p.length)]
            for j, r, cut, parts in requests(p.page_id, widths):
                expected = [first + j, p.ordinal, p.first + r, cut]
                for name in parts:
                    raw = ledgers[name].readline()
                    if [int(v) for v in raw.split()] != expected:
                        raise ValueError(("Opening", name, p.page_id, expected, raw))
                    tally[name] += 1
        source.end()
        if any(f.read(1) for f in ledgers.values()):
            raise ValueError("Surplus opening")
        tally["tokens"] = source.n
        tally["paragraphs"] = source.rows
        tally["spellings"] = len(source.terms) - 1
    return tally


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    counts = verify(home(pilot=args.pilot), args.split)
    print(
        "split",
        "articles",
        "empty",
        "paragraphs",
        "tokens",
        "spellings",
        *PARTS,
        sep="\t",
    )
    print(
        args.split,
        counts["articles"],
        counts["empty"],
        counts["paragraphs"],
        counts["tokens"],
        counts["spellings"],
        *(counts[q] for q in PARTS),
        sep="\t",
    )
