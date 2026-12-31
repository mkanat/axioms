"""Count exact training spellings outside all searched blocks of notes."""

from __future__ import annotations

from collections import Counter

from ai.training.corpus.pg19 import DEST
from ai.training.parallel.revision.errata.collect import OUT, notes, records

PATH = OUT / "frequency.tsv"


def count() -> None:
    """Count all running words and marks before checking any later book."""
    totals: Counter[bytes] = Counter()
    for n, book in enumerate(records(learning=True), 1):
        lines = (DEST / "parts" / book).read_bytes().splitlines()
        blocked = notes(lines)
        for i, row in enumerate(lines):
            if i not in blocked:
                totals.update(row.split())
        if n % 1_000 == 0:
            print(n, len(totals), flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    with PATH.open("wb") as f:
        for token, k in sorted(totals.items()):
            f.write(token + b"\t" + str(k).encode() + b"\n")
    print(len(totals), totals.total())


def counts(keys: set[str]) -> Counter[str]:
    """Read only the spellings in the comparison."""
    result: Counter[str] = Counter()
    with PATH.open(encoding="utf-8") as src:
        for line in src:
            x, n = line.split()
            if x in keys:
                result[x] = int(n)
    return result


if __name__ == "__main__":
    count()
