"""Check all memberships and a fixed 128-opening sample of trajectories."""

from __future__ import annotations

import argparse
from bisect import bisect_left, bisect_right
from collections import Counter
from typing import TYPE_CHECKING, override

from ai.training.prose.joint.gap.check.replay import PILOT, Decision, Site, decide
from ai.training.prose.joint.gap.check.sample import table

from .interval import TRACE, comparisons, trace
from .reader import PILOT_BITS, Archive, Origin, generate, sampled
from .replay import REPLY, ROOT, observe

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.joint.gap.check.replay import Words

    from .reader import Reading

LIMIT = 1024
BANDS = 128
ENTRY = 18
DEVELOPMENT_BITS = 10


class Reader(Archive):
    """Recount small alignments and borrow the largest literal ballots."""

    def __init__(self, root: Path) -> None:
        """Map training-only catalog data and reject unexpected dimensions."""
        super().__init__(root)
        base = root / "prose" / "literal" / "catalog"
        self.entries = table(base / "entries")
        self.sorted = table(base / "sites")
        version, threshold, words, vocabulary, sites, _, entries, size = table(
            base / "info"
        )
        expected = (
            1,
            len(self.text),
            self.radix,
            len(self.sites),
            len(self.entries),
            len(self.sorted),
        )
        given = (version, words, vocabulary, sites, entries * ENTRY, size)
        if expected != given or not 1 <= threshold <= LIMIT:
            raise ValueError("Incompatible training catalog")
        self.provenance: dict[Words, str] = {}

    def entry(self, i: int) -> memoryview[int]:
        """Return a single common ending."""
        return self.entries[ENTRY * i : ENTRY * (i + 1)]

    def nodes(self, node: int, x: int) -> int:
        """Test whether a common ending also has a common left extension."""
        _, start, count = self.entry(node)[:3]
        matches = range(start, start + count)
        k = bisect_left(matches, x, key=lambda t: self.entry(t)[0])
        if k == count or self.entry(matches[k])[0] != x:
            return 0
        return matches[k]

    def aligned(self, node: int) -> memoryview[int]:
        """Read the occurrence addresses with the preceding Mass in order."""
        begin, _, width, size = self.entry(node)[3:7]
        spans = self.sorted if width >= 3 else self.sites
        return spans[begin : begin + size]

    def recount(
        self, q: Words, n: int, positions: memoryview[int]
    ) -> tuple[Decision, int]:
        """Check each small suffix and extend it without any search-width ceiling."""
        witnesses: list[Site] = []
        if len(positions) > LIMIT:
            raise ValueError("Incomplete extension range")
        for p in sorted(positions):
            w = n
            if tuple(self.text[p + 1 - n : p + 1]) != q[-n:]:
                raise ValueError("Wrong literal suffix")
            while w < len(q) and self.text[p - w] == q[-w - 1]:
                w += 1
            witnesses.append(Site(p, w, 0))
        depth = max(s.length for s in witnesses)
        best = [s for s in witnesses if s.length == depth]
        self.provenance[q] = "catalog_recount"
        return decide(self, best), len({self.page(s.p) for s in best})

    def common(self, q: Words, node: int) -> tuple[Decision, int]:
        """Check the two elected occurrences before accepting a large ballot."""
        w, n, pages, whole, nw, col, nc, flags = self.entry(node)[5:13]
        if n <= LIMIT:
            return self.recount(q, w, self.aligned(node))
        if any(tuple(self.text[p + 1 - w : p + 1]) != q[-w:] for p in (whole, col)):
            raise ValueError("Catalog winner has the wrong suffix")
        self.provenance[q] = "catalog_shared"
        return Decision(w, 0, col, whole, n, nc, nw, flags), pages

    @override
    def literal_ballot(self, q: Words) -> tuple[Decision, int]:
        """Use only training text and postings when the ordinary list is short."""
        if not q:
            raise ValueError("Need a visible prefix")
        for n in range(min(3, len(q)), 0, -1):
            if self.occurrences(q[-n:]):
                break
        if len(self.occurrences(q[-n:])) <= LIMIT:
            self.provenance[q] = "ordinary_recount"
            return super().literal_ballot(q)
        node = 0
        for w, x in enumerate(reversed(q)):
            child = self.nodes(node, x)
            if child:
                node = child
                continue
            if not node:
                raise ValueError("Missing frequent Mass")
            positions = self.aligned(node)
            lo = bisect_left(positions, x, key=lambda p, w=w: self.text[p - w])
            hi = bisect_right(positions, x, lo, key=lambda p, w=w: self.text[p - w])
            if lo < hi:
                return self.recount(q, w + 1, positions[lo:hi])
            break
        return self.common(q, node)


def union(base: Path, label: str, bounds: list[int], bits: int) -> dict[int, int]:
    """Reconstitute all sample flags from the cut count and first accepted transfers."""
    pages = table(base / "prose" / "dev" / "pages")
    flags = dict.fromkeys((i for i in range(bounds[-1]) if sampled(i, bits)), 1)
    for name, bit in (("whole", 2), ("column", 4)):
        ledger = table(ROOT.parent / "exchange" / label / (name + ".replies"))
        seen: set[int] = set()
        for i in ledger[::7]:
            page = pages[bisect_right(bounds, i) - 1]
            if page not in seen:
                flags[i] = flags.get(i, 0) | bit
                seen.add(page)
    return flags


def draw(base: Path, label: str, bits: int, data: bytes) -> list[tuple[int, Origin]]:
    """Verify membership on all requests before drawing the systematic sample."""
    directory = base / "prose" / "dev"
    bounds = [p - r - 2 for r, p in enumerate(table(directory / "starts"))]
    flags = union(base, label, bounds, bits)
    ordered = sorted(flags)
    if len(data) != len(ordered) * REPLY.size or any(
        (r[0], r[1]) != (i, flags[i])
        for i, r in zip(ordered, REPLY.iter_unpack(data), strict=True)
    ):
        raise ValueError("Different selection or membership flags")
    print("membership", len(ordered))
    text = table(directory / "text")
    picked = []
    for j in range(BANDS):
        k = ((2 * j + 1) * len(ordered)) // (2 * BANDS)
        i = ordered[k]
        row = bisect_right(bounds, i) - 1
        q = tuple(text[bounds[row] + row + 2 : i + row + 3])
        picked.append((k, Origin(i, flags[i], q)))
    return picked


def run(*, pilot: bool) -> None:
    """Read the selected split and compare the shifted votes when applicable."""
    base = PILOT if pilot else PILOT.parent.parent
    label = "pilot" if pilot else "dev"
    folder = ROOT / label
    saved = (folder / "replies").read_bytes()
    traces = (folder / "replies.trace").read_bytes()
    chosen = draw(base, label, PILOT_BITS if pilot else DEVELOPMENT_BITS, saved)
    source = Reader(base)
    expected: list[tuple[str, ...]] = []
    tally: Counter[str] = Counter()
    for k, opening in chosen:
        steps: dict[Words, Reading] = {}
        source.provenance.clear()
        row = generate(source, opening, steps)
        actual = trace(opening, row, steps)
        if (
            REPLY.unpack_from(saved, k * REPLY.size) != row
            or TRACE.unpack_from(traces, k * TRACE.size) != actual
        ):
            raise ValueError(f"Different response at {opening.number}")
        observe(tally, row, steps)
        if source.provenance.keys() != steps.keys():
            raise ValueError("Unaccounted literal vote")
        tally.update(source.provenance.values())
        tally["independent_paths"] += "catalog_shared" not in source.provenance.values()
        expected.extend(comparisons(source, opening, row, steps, tally))
    ids = {str(case.number) for _, case in chosen}
    lines = (folder / "intervals").read_text(encoding="utf-8").splitlines()
    observed = [line for line in lines if line.partition("\t")[0] in ids]
    if observed != ["\t".join(row) for row in expected]:
        raise ValueError("Sampled interval mismatch")
    tally["intervals"] = len(observed)
    for key, value in sorted(tally.items()):
        print(key, value)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("partition", choices=("pilot", "dev"))
    run(pilot=parser.parse_args().partition == "pilot")
