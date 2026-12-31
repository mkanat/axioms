"""Count the observed uses and empty positions for optional Collections."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING

from ai.training.corpus.tatoeba import DEST, digest
from ai.training.linked.continuation.panel import OUT
from ai.training.rephrase.optional import evidence

if TYPE_CHECKING:
    from collections.abc import Iterable

    from ai.training.linked.questions import Words

PATH = OUT / "exposure.tsv"


def counts(lines: Iterable[str], probes: set[Words]) -> Counter[Words]:
    """Count every boundary before, between and after the Masses."""
    widths = {len(w) for w in probes}
    result: Counter[Words] = Counter()
    for line in lines:
        row = tuple(line.casefold().split())
        result[()] += len(row) + 1
        for size in widths:
            for i in range(len(row) - size + 1):
                key = row[i : i + size]
                if key in probes:
                    result[key] += 1
    return result


def read() -> dict[Words, int]:
    """Return the usage in the training file, independent of prompt choices."""
    with PATH.open(encoding="utf-8") as data:
        return {
            tuple(x.split()): int(n) for x, n in (line.split("\t") for line in data)
        }


if __name__ == "__main__":
    with (DEST / "train.txt").open(encoding="utf-8") as source:
        uses = counts(source, {x for _, x, _ in evidence()})
    OUT.mkdir(exist_ok=True, parents=True)
    with PATH.open("w", encoding="utf-8") as output:
        for part, n in sorted(uses.items()):
            print(" ".join(part), n, sep="\t", file=output)
    print(uses[()], len(uses), digest(PATH))
