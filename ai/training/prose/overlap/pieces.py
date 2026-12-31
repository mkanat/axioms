"""Find the largest width shared by every consecutive piece of a six-token answer."""

from __future__ import annotations

import argparse
from collections import defaultdict
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.prose.overlap.audit import Records, numbers

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence


def extent(widths: Sequence[int], stop: int) -> int:
    """Use one-site suffix widths for the six answers ending just before stop."""
    minimum = 6
    for k in range(6, 0, -1):
        width = widths[stop - 7 + k]
        minimum = min(minimum, width)
        if minimum >= k:
            return k
    return 0


class Positions:
    """Original vocabulary, supplied Masses and one-site alignments."""

    def __init__(self, data: Records) -> None:
        """Read only plain text index tables and the sealed literal widths."""
        self.data = data
        base = data.root / "prose"
        self.letters = (base / data.split / "letters").read_bytes()
        self.first_unknown = (data.train / "counts").stat().st_size // 4 - 1
        path = base / "literal" / (data.split + ".one")
        self.widths = numbers(path)[::8]
        if path.stat().st_size != 32 * len(data.six):
            raise ValueError("Incomplete suffix table")

    def row(self, r: int) -> Iterator[tuple[int, bool]]:
        """Compute the extent and alphabetic status for every real six in one row."""
        a, b, base_index = self.data.row(r)
        unseen = punctuation = a
        for j in range(a + 1, b):
            code = self.data.text[j]
            if code >= self.first_unknown:
                unseen = j
            if not self.letters[code]:
                punctuation = j
            if j < a + 6:
                continue
            start = j - 5
            i = base_index + j - a - 6
            k = extent(self.widths, i + 7)
            if (k == 0) != (unseen >= start):
                raise ValueError("Individual Mass exposure disagrees")
            if (k == 6) != bool(self.data.six[i]):
                raise ValueError("Whole answer exposure disagrees")
            yield k, punctuation < start


def observed(data: Records) -> dict[str, list[int]]:
    """Count positions separately from pages, preserving punctuation in the index."""
    positions = Positions(data)
    pages = numbers(data.root / "prose" / data.split / "pages")
    totals: dict[str, list[int]] = defaultdict(lambda: [0] * 7)
    all_totals = totals["all"]
    clear_totals = totals["clear"]
    letters_only = totals["alphabetic"]
    first_page = totals["first_page"]
    last = -1
    for r in range(data.count):
        clear = not (data.rows[r * 2] or data.rows[r * 2 + 1])
        for k, alphabetic in positions.row(r):
            all_totals[k] += 1
            if clear:
                clear_totals[k] += 1
            if alphabetic:
                letters_only[k] += 1
            if pages[r] != last:
                first_page[k] += 1
                last = pages[r]
    return totals


def report(data: Records) -> None:
    """Show exact counts with the completely familiar sixes in the last column."""
    print("panel total", *range(7))
    for name, counts in observed(data).items():
        print(name, sum(counts), *counts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("The pilot includes only development pages")
    root = ROOT / "prose" / "pilot" if args.pilot else ROOT
    report(Records(root, args.split))
