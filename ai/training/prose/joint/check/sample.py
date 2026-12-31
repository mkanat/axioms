"""Replay the sampled primary ballots from independently scanned training intervals."""

from __future__ import annotations

import argparse
from array import array
from collections import defaultdict
from itertools import takewhile

from ai.training.prose.joint.check.collect import Corpus, words
from ai.training.prose.joint.check.replay import LIMIT, Audit, Entry, offers

RECORD = 22


def observation(context: memoryview[int]) -> Entry:
    """Clip a retained interval at the first paragraph boundary in each direction."""
    left = tuple(takewhile(bool, reversed(context[1:8])))
    right = tuple(takewhile(bool, context[8:]))
    paragraph = tuple(map(str, (*reversed(left), *right)))
    return Entry(paragraph, len(left), context[0] - len(left))


class Inventory:
    """Check that the retained positions came from the expected prior Masses."""

    def __init__(self, data: Corpus) -> None:
        """Take all occurrences, with no voting threshold or posting index."""
        self.frequencies = words(data.work / "frequency")
        self.context = words(data.work / "contexts")
        self.offsets: dict[int, array[int]] = defaultdict(lambda: array("I"))
        for k in range(0, len(self.context), RECORD):
            self.offsets[self.context[k + 8]].append(k)

    def choose(self, prefix: tuple[int, ...], width: int) -> int:
        """Recompute the anchor from every spelling's measured frequency."""
        possible = []
        for d, x in enumerate(reversed(prefix), 1):
            if d <= width + 1 or x >= len(self.frequencies):
                continue
            n = self.frequencies[x]
            if 0 < n <= LIMIT:
                possible.append((n, d))
        return min(possible)[1] if possible else 0

    def sites(self, x: int) -> list[Entry]:
        """Verify completeness and chronology before reading the source intervals."""
        offsets = self.offsets[x]
        if len(offsets) != self.frequencies[x] or not offsets:
            raise ValueError(f"Missing occurrences for {x}")
        sites = [observation(self.context[k : k + RECORD]) for k in offsets]
        addresses = [e.index + e.start for e in sites]
        if sorted(set(addresses)) != addresses:
            raise ValueError("Duplicate or unsorted occurrences")
        return sites


def replay(data: Corpus) -> None:
    """Use independently scanned frequencies and all ten Python voting rules."""
    inventory = Inventory(data)
    records = words(data.ledger / f"{data.split}.rows")
    widths = (data.work / "widths").read_bytes()
    sample = words(data.work / "sample")
    groups: dict[int, list[tuple[int, int, int]]] = defaultdict(list)
    for index in range(len(sample) // 2):
        n, row = sample[2 * index : 2 * index + 2]
        prefix, _ = data.opening(n)
        width = widths[index]
        if width != min(7, data.one[8 * n]):
            raise ValueError(f"Wrong width at cut {n}")
        d = inventory.choose(prefix, width)
        if bool(d) != bool(row):
            raise ValueError(f"Wrong opening at cut {n}")
        if d:
            groups[prefix[-d]].append((n, row, d))
    aligned = placements = 0
    if set(groups) != set(inventory.offsets):
        raise ValueError("Different origin spellings")
    for x, requests in groups.items():
        entries = inventory.sites(x)
        for n, row, d in requests:
            prefix, _ = data.opening(n)
            answers = list(offers(tuple(map(str, prefix)), d, entries))
            expected = records[32 * (row - 1) : 32 * row].tobytes()
            Audit(cuts=n).compare(expected, d, answers)
            aligned += 1
            placements += len(answers)
    print(
        len(sample) // 2,
        "samples,",
        aligned,
        "with anchors,",
        len(groups),
        "different origins,",
        placements,
        "placements",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", choices=("pilot", "dev", "test"))
    replay(Corpus(parser.parse_args().dataset))
