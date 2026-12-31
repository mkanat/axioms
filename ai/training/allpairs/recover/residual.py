"""Finish from relative counts, then try the same order in absolute coordinates."""

from __future__ import annotations

import argparse
import subprocess
from collections import Counter
from itertools import combinations
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT

from .finish import LEFT, solve, tables
from .invert import observe
from .run import HERE, SCRATCH, build

if TYPE_CHECKING:
    from pathlib import Path

    from .invert import Row

STUDIES = (("brown", 3), ("books", 3), ("wiki", 3), ("tatoeba", 5), ("tatoeba", 4))


def read(path: Path) -> Counter[Row]:
    """Read a compact bag of remaining types, with multiplicity first."""
    result: Counter[Row] = Counter()
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            count, *row = map(int, line.split())
            result[tuple(row)] += count
    return result


def generate(text: Path, k: int, output: Path) -> str:
    """Run the first two kinds of certificate until both are exhausted."""
    return subprocess.run(
        [str(SCRATCH / "extend"), str(text), str(k), str(output)],
        text=True,
        capture_output=True,
        check=True,
    ).stdout


def finish(
    bag: Counter[Row], k: int, *, absolute: bool
) -> tuple[Counter[Row], list[Row], str]:
    """Discard row identity before enumerating and resolving possible rows."""
    data = tables(observe(bag.elements(), k), k)
    if absolute:
        for row, n in bag.items():
            for key in combinations(enumerate(row), k):
                data[(LEFT, key)] += n
    solved, possible, steps = solve(data, k, absolute=absolute)
    if not solved <= bag or not set(bag - solved).issubset(possible):
        raise ValueError("A reported inference contradicted the source")
    report = "".join(f"{p}\t{n}\t{r}\n" for p, n, r in steps)
    return bag - solved, possible, report


def save(name: str, data: str) -> None:
    """Keep the baseline and the proof steps separate."""
    path = HERE / f"{name}.tsv"
    if path.exists() and path.read_text(encoding="utf-8") != data:
        raise ValueError(f"Changed certificate at {name}")
    path.write_text(data, encoding="utf-8")


def study(corpus: str, k: int) -> None:
    """Keep only short summaries and reproducible query instructions in Git."""
    name = f"{corpus}{k}"
    path = SCRATCH / f"{name}.rows"
    report = generate(ROOT / corpus / "index/text", k, path)
    bag = read(path)
    print(name, "after both keys", bag.total(), len(bag), flush=True)
    save(name + "-keys", report)
    if not bag:
        return
    header = "candidates\tforced\tpositive\n"
    left, possible, summary = finish(bag, k, absolute=False)
    print("remaining after relative counts", left.total(), len(possible), flush=True)
    save(name + "-joint", header + summary)
    if left:
        # Absolute counts supply every earlier relative count by translation.
        # We may subtract the exact rows forced so far from these as well.
        unresolved, _, summary = finish(left, k, absolute=True)
        if unresolved:
            raise ValueError(f"{name} has unresolved absolute multiplicities")
        save(name + "-absolute", header + summary)
        print("remaining after absolute counts", unresolved.total(), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", choices=sorted({c for c, _ in STUDIES}))
    args = parser.parse_args()
    build(SCRATCH / "extend", program="extend.cpp")
    for c, order in STUDIES:
        if not args.corpus or args.corpus == c:
            study(c, order)
