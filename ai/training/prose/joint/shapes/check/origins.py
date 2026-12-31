"""Check opening selection and tied next-Mass origins independently of literal tables."""

from __future__ import annotations

import hashlib
from bisect import bisect_right
from collections import Counter
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path

    from ai.training.prose.joint.shapes.check.openings import Words

LIMIT = 256


class Positions:
    """Address visible positions by request number, using only starts and pages."""

    def __init__(self, folder: Path, *, pilot: bool) -> None:
        """Include all pilot pages or the predeclared one-eighth ordinal sample."""
        self.starts = memoryview((folder / "starts").read_bytes()).cast("I")
        self.pages = memoryview((folder / "pages").read_bytes()).cast("I")
        self.text = folder / "text"
        self.pilot = pilot
        self.n = self.starts[-1] - len(self.starts) - 1
        if (
            self.starts[0] != 2
            or len(self.pages) + 1 != len(self.starts)
            or self.text.stat().st_size != self.starts[-1] * 4
        ):
            raise ValueError("Invalid row directory")

    def row(self, request: int) -> int:
        """Recover the paragraph ordinal by a search on cumulative token counts."""
        if request < 0 or request >= self.n:
            raise ValueError("Out of range request")
        return (
            bisect_right(
                range(len(self.starts)),
                request,
                key=lambda i: self.starts[i] - 2 - i,
            )
            - 1
        )

    def includes(self, page: int) -> bool:
        """Select the same articles as the full experiment."""
        return self.pilot or (page * 11400714819323198485 % (2**64)) < 2**61

    def controls(self, size: int) -> set[int]:
        """Sample positions before consulting the list of eligible ties."""
        selected: set[int] = set()
        for i in range(size * 512):
            digest = hashlib.sha256(f"shape-openings-v1/{i}".encode("ascii")).digest()
            request = int.from_bytes(digest, "big") % self.n
            if self.includes(self.pages[self.row(request)]):
                selected.add(request)
            if len(selected) == size:
                return selected
        raise ValueError("Too few positions in the sample")

    def visible(self, selected: set[int]) -> dict[int, Words]:
        """Read only the last five visible Masses of each submitted prefix."""
        result: dict[int, Words] = {}
        with self.text.open("rb", buffering=0) as f:
            for request in sorted(selected):
                row = self.row(request)
                if not self.includes(self.pages[row]):
                    raise ValueError("Unsampled article")
                stop = request + row + 3
                start = max(stop - 5, self.starts[row])
                f.seek(4 * start)
                result[request] = tuple(
                    memoryview(f.read(4 * (stop - start))).cast("I")
                )
                if len(result[request]) != stop - start or 0 in result[request]:
                    raise ValueError("Invalid opening")
        return result


def ballot(sites: Sequence[Words]) -> tuple[Words, Words]:
    """Take first-column ties and the remaining supporters of later columns."""
    votes = Counter(row[1] for row in sites)
    if not votes:
        return (), ()
    high = max(votes.values())
    ties = tuple(mass for mass in votes if votes[mass] == high)
    if len(ties) < 2:
        return (), ()
    witnesses: list[int] = []
    for y in ties:
        rows = [s for s in sites if s[1] == y]
        for step in range(2, 7):
            if not rows[0][step - 1] or len(rows) == 1:
                break
            totals = Counter(s[step] for s in rows)
            choice = max(totals, key=totals.__getitem__)
            rows = [s for s in rows if s[step] == choice]
        witnesses.append(rows[0][0])
    return ties, tuple(witnesses)


def read_ballots(path: Path) -> dict[int, tuple[Words, Words]]:
    """Rebuild choices for all sampled requests, including ineligible ones."""
    answer: dict[int, tuple[Words, Words]] = {}
    with path.open(encoding="ascii") as f:
        for line in f:
            request, width, n = map(int, line.split())
            if request in answer or not 0 <= width <= 5 or bool(width) != bool(n):
                raise ValueError("Invalid sampled prefix")
            sites = []
            if width < 5 and n <= LIMIT:
                for _ in range(n):
                    record = tuple(map(int, next(f).split()))
                    if len(record) != 7 or (sites and record[0] <= sites[-1][0]):
                        raise ValueError("Out of order training positions")
                    sites.append(record)
            answer[request] = ballot(sites)
    return answer
