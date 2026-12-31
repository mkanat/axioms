"""Re-align statements after learning which Masses can move to Start."""

from __future__ import annotations

import argparse
from collections import defaultdict
from typing import TYPE_CHECKING

from ai.training.questions.discover import PREFIX, VARIANTS, rows
from ai.training.questions.panel import WORK
from ai.training.questions.run import Observations

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.questions.panel import Words


def expand(variant: str, firsts: set[str]) -> Iterator[tuple[str, ...]]:
    """Find A X T . and A K Y T . where a Mass at Start can begin K."""
    indirect: dict[tuple[Words, Words], list[tuple[str, ...]]] = defaultdict(list)
    for words, uid in rows(".", variant):
        for i in range(1, min(len(words) - 2, PREFIX + 1)):
            k, y = words[i : i + 2]
            if not y.isalpha():
                continue
            first = max((h for h in firsts if k.startswith(h)), key=len, default="")
            if first:
                indirect[(words[:i], words[i + 2 :])].append((k, first, y, uid))
    for words, left in rows(".", variant):
        for i in range(1, min(len(words) - 1, PREFIX + 1)):
            x = words[i]
            if not x.isalpha():
                continue
            for k, first, y, right in indirect.get((words[:i], words[i + 1 :]), ()):
                if x != y:
                    yield x, k, first, y, left, right


def contractions(variant: str, movers: set[str]) -> Iterator[tuple[str, ...]]:
    """Align a moving Mass with an attached ending in another statement."""
    attached: dict[Words, list[tuple[int, str, str]]] = defaultdict(list)
    for words, uid in rows(".", variant):
        for i, word in enumerate(words[:PREFIX]):
            if not word.endswith("'") and "'" in word and i < len(words) - 1:
                root, _, letters = word.partition("'")
                key = (*words[:i], root, *words[i + 1 :])
                attached[key].append((i + 1, "'" + letters, uid))
    for words, left in rows(".", variant):
        for i in range(1, min(len(words) - 1, PREFIX + 1)):
            h = words[i]
            if h not in movers:
                continue
            for boundary, v, right in attached.get(words[:i] + words[i + 1 :], ()):
                if boundary == i:
                    yield v, h, words[i + 1], left, right


def check(variant: str) -> None:
    """Collect the matched rows without using any labels or test material."""
    current = Observations(variant)
    folder = WORK / variant
    total = 0
    with (folder / "expanded.tsv").open("w", encoding="utf-8") as out:
        for row in expand(variant, current.ends):
            out.write("\t".join(row) + "\n")
            total += 1
    with (folder / "attached.tsv").open("w", encoding="utf-8") as out:
        for row in contractions(variant, current.mobile):
            out.write("\t".join(row) + "\n")
    print(variant, "realigned", total, "using", sorted(current.ends), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("variants", choices=VARIANTS, nargs="+")
    for v in parser.parse_args().variants:
        check(v)
