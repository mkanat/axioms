"""Count all interior positions under equal-Mass endpoints in linear time."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from itertools import pairwise
from pathlib import Path
from tempfile import TemporaryDirectory
from time import process_time

from ai.training.allpairs.storage.cost import equal, prepare
from ai.training.completion.index import ROOT, Index, build


def sweep(row: list[int]) -> tuple[list[int], Counter[int]]:
    """Count the open intervals crossing each token, and lengths by endpoint."""
    right = Counter(row)
    left: Counter[int] = Counter()
    sums: Counter[int] = Counter()
    endpoints: Counter[int] = Counter()
    inside: list[int] = []
    active = 0
    for i, word in enumerate(row):
        # Remove intervals ending here before recording, then open new ones.
        right[word] -= 1
        active -= left[word]
        inside.append(active)
        endpoints[word] += left[word] * (i - 1) - sums[word]
        sums[word] += i
        left[word] += 1
        active += right[word]
    return inside, endpoints


def expand(row: list[int]) -> tuple[list[int], Counter[int]]:
    """Visit every identical-Mass pair and each of its strict interiors."""
    inside = [0] * len(row)
    endpoints: Counter[int] = Counter()
    for i, word in enumerate(row):
        for j in range(i + 1, len(row)):
            if word == row[j]:
                for k in range(i + 1, j):
                    inside[k] += 1
                    endpoints[word] += 1
    return inside, endpoints


def measure(t: Index, *, check: bool) -> dict[str, int | float]:
    """Check each row independently and pool counts."""
    counts: Counter[int] = Counter()
    covered = triples = 0
    linear = explicit = 0.0
    for lo, hi in pairwise(t.starts):
        row = t.text[lo : hi - 1].tolist()
        start = process_time()
        inside, endpoints = sweep(row)
        linear += process_time() - start
        if check:
            start = process_time()
            expected = expand(row)
            explicit += process_time() - start
            equal((inside, endpoints), expected)
        covered += sum(x > 0 for x in inside)
        triples += sum(inside)
        counts.update(endpoints)
    equal(triples, counts.total())
    report: dict[str, int | float] = {
        "covered": covered,
        "triples": triples,
        "anchors": len(+counts),
        "sweep_s": linear,
    }
    if check:
        report["expand_s"] = explicit
    return report


def main() -> None:
    """Use the same inputs as the storage benchmark."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=["brown", "pg19"])
    case = parser.parse_args().case
    scratch = ROOT / "allpairs/storage"
    scratch.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=scratch) as name:
        folder = Path(name)
        prepare(case, folder / "input")
        build(folder / "input", folder / "index")
        print(json.dumps(measure(Index(folder / "index"), check=case == "brown")))


if __name__ == "__main__":
    main()
