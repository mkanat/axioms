"""Check full membership and a fixed stratified sample of repeated-origin votes."""

from __future__ import annotations

import argparse
from array import array
from bisect import bisect_right
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.prose.joint.exchange.check.votes import RECORD
from ai.training.prose.joint.gap.check.replay import PILOT
from ai.training.prose.joint.gap.check.sample import table
from ai.training.prose.joint.recur.check.reader import sampled
from ai.training.prose.joint.recur.check.sample import Reader

from .replay import LEDGER, NAMES, ROOT, Opening, count, coverage, inserted, rebuild
from .retained import audit

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.joint.gap.check.replay import Words

BANDS = 32


class Population:
    """Recover all opening identities from article membership and accepted marks."""

    def __init__(self, base: Path, label: str, radix: int) -> None:
        """Load paragraph positions and find each page's first whole transfer."""
        directory = base / "prose" / "dev"
        self.label = label
        self.text = table(directory / "text")
        self.pages = table(directory / "pages")
        self.bounds = [s - 2 - r for r, s in enumerate(table(directory / "starts"))]
        self.radix = radix
        self.generated = self.transfers(ROOT.parent / "exchange" / label)

    def transfers(self, directory: Path) -> dict[int, tuple[int, int]]:
        """Require the earlier writer's supported offers and replies to agree."""
        first: dict[int, tuple[int, int]] = {}
        pages: set[int] = set()
        records = table(directory / "whole")
        written = table(directory / "whole.replies")
        offset = 0
        for move in RECORD.iter_unpack(records):
            if move[15] != 3:
                continue
            i, mask, x = move[0], move[5], move[6]
            n = (mask & -mask).bit_length()
            if not n or written[offset] != i or written[offset + n] != x:
                raise ValueError("Inconsistent whole transfers")
            page = self.pages[bisect_right(self.bounds, i) - 1]
            if page not in pages:
                pages.add(page)
                first[i] = (n, x)
            offset += 7
        if offset != len(written):
            raise ValueError("Extra accepted whole transfers")
        return first

    def identities(self) -> Iterator[Words]:
        """Enumerate the overlapping populations before consulting their ledger."""
        for r, page in enumerate(self.pages):
            keep = self.label == "pilot" or sampled(page, 6)
            for i in range(self.bounds[r], self.bounds[r + 1]):
                x = self.text[i + r + 2]
                flags = int(keep) + 2 * (x >= self.radix)
                if flags:
                    yield i, 0, flags, x
                if i in self.generated:
                    n, x = self.generated[i]
                    yield i, n, 4, x

    def opening(self, number: int, flags: int) -> Opening:
        """Provide only the positions preceding the next requested Mass."""
        r = bisect_right(self.bounds, number) - 1
        q = tuple(self.text[self.bounds[r] + r + 2 : number + r + 3])
        return Opening(number, 0, flags, q)


def draw(
    cases: Population, data: memoryview[int], tally: Counter[str]
) -> list[tuple[int, bool]]:
    """Check all ledger identities and choose midpoints within each group."""
    populations = (*NAMES, "additional")
    strata = [array("I") for _ in populations]
    for k, (expected, actual) in enumerate(
        zip(cases.identities(), LEDGER.iter_unpack(data), strict=True)
    ):
        if actual[:4] != expected:
            raise ValueError(f"Wrong membership at row {k}")
        count(tally, actual)
        tally["membership"] += 1
        for bit in range(3):
            if actual[2] & (1 << bit):
                strata[bit].append(k)
        if actual[43]:
            strata[-1].append(k)
    coverage(tally, ROOT / cases.label)
    chosen: set[int] = set()
    shifted: set[int] = set()
    for key, group in zip(populations, strata, strict=True):
        n = min(BANDS, len(group))
        tally[f"draws.{key}"] = n
        picked = {group[(2 * j + 1) * len(group) // (2 * n)] for j in range(n)}
        if key == "generated":
            shifted = picked
        chosen.update(picked)
    return [(k, k in shifted) for k in sorted(chosen)]


def verify(
    source: Reader, cases: Population, actual: Words, tally: Counter[str]
) -> None:
    """Rebuild each sampled proposal, including the earlier writer if needed."""
    source.provenance.clear()
    source.cache.clear()
    original = cases.opening(actual[0], actual[2])
    opening = original
    if actual[1]:
        move = source.ask(original.q).whole
        if move is None:
            raise ValueError("No marked transfer")
        opening = inserted(source, original, move, tally)
    record, _ = rebuild(source, opening, source.literal_ballot(opening.q))
    if record.fields() != actual:
        raise ValueError(f"Wrong ballot on {actual[:4]}")
    tally.update(source.provenance.values())
    tally["replayed"] += 1
    tally["fully_recounted"] += "catalog_shared" not in source.provenance.values()
    tally["replayed_linked"] += bool(actual[23])
    tally["replayed_other"] += bool(actual[43])


def run(*, pilot: bool) -> None:
    """Restrict larger execution to the separately authorized development sample."""
    label = "pilot" if pilot else "dev"
    base = PILOT if pilot else PILOT.parent.parent
    source = Reader(base)
    cases = Population(base, label, source.radix)
    tally: Counter[str] = Counter()
    retained: Counter[str] = Counter()
    data = table(ROOT / label / "ledger")
    for k, shifted in draw(cases, data, tally):
        record = LEDGER.unpack_from(data, k * LEDGER.size)
        verify(source, cases, record, tally)
        if shifted:
            audit(source, cases.opening(record[0], 0).q, retained)
    for key, n in sorted(tally.items()):
        print(key, n)
    for key, n in sorted(retained.items()):
        print(f"retained.{key}", n)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("partition", choices=("pilot", "dev"))
    run(pilot=parser.parse_args().partition == "pilot")
