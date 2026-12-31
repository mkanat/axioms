"""Compare the paper's separate signed positions and their actual witnesses."""

from __future__ import annotations

from bisect import bisect_right
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.completion.index import Index
from ai.training.corpus import encyclopedia
from ai.training.corpus.articles.index import shards
from ai.training.corpus.articles.lookup import Articles

if TYPE_CHECKING:
    from collections.abc import Iterable, Sequence
    from pathlib import Path

CANDIDATES = ("cold", "water", "wooden", "into")
ORIGINS = (
    (-3, "jumped"),
    (-1, "the"),
    (2, "."),
    (1, "fence"),
    (-2, "over"),
    (-4, "horse"),
    (-5, "the"),
)


def columns(
    t: Index, word: str, starts: Sequence[int] | None = None, offset: int = 0
) -> Counter[str]:
    """Count each condition separately, then require them in one row around one use."""
    needed = [(i, t.ids.get(w, -1)) for i, w in ORIGINS]
    cases: Counter[str] = Counter()
    pages: dict[str, set[int]] = defaultdict(set)
    for p in t.witnesses(t.encode([word]), 1):
        row = t.row(p)
        start, stop = t.starts[row : row + 2]
        tests = [start <= p + i < stop and t.text[p + i] == w for i, w in needed]
        cases["occurrences"] += 1
        if not any(tests):
            continue
        page = row if starts is None else bisect_right(starts, row + offset) - 1
        for j, (delta, origin) in enumerate(ORIGINS):
            if tests[j]:
                cases[f"{origin}({-delta:+})"] += 1
                pages[f"{origin}({-delta:+})"].add(page)
        for n in range(3, len(needed) + 1):
            if not all(tests[:n]):
                break
            cases[f"together{n}"] += 1
    for label, found in pages.items():
        cases["pages." + label] = len(found)
    return cases


def following(t: Index) -> tuple[Counter[str], Counter[str]]:
    """Read the entire next column with and without the two final Masses."""
    words: Counter[str] = Counter()
    specific: Counter[str] = Counter()
    origin = t.encode(["jumped", "over", "the"])
    fence, period = t.encode(["fence", "."])
    for at in t.witnesses(origin, 3):
        w = t.words[t.text[at + 1]]
        words[w] += 1
        if w and t.text[at + 2] == fence and t.text[at + 3] == period:
            specific[w] += 1
    return words, specific


def count(
    paths: Iterable[tuple[Path, int]], starts: Sequence[int] | None = None
) -> None:
    """Add frequencies by spelling across every relevant index."""
    table = {w: Counter[str]() for w in CANDIDATES}
    total: Counter[str] = Counter()
    specific: Counter[str] = Counter()
    for path, offset in paths:
        print(path, flush=True)
        t = Index(path)
        for w in CANDIDATES:
            table[w].update(columns(t, w, starts, offset))
        all_words, constrained = following(t)
        total.update(all_words)
        specific.update(constrained)
        del t
    cells = [f"{w}({-d:+})" for d, w in ORIGINS]
    names = [
        "occurrences",
        *cells,
        *(f"together{i}" for i in range(3, len(cells) + 1)),
    ]
    print(*names)
    for w in CANDIDATES:
        print(w, *(table[w][k] for k in names))
    print("Distinct articles", *cells)
    for w in CANDIDATES:
        print(w, *(table[w]["pages." + k] for k in cells))
    print("All", total.total(), len(total), total.most_common(10))
    print(
        "With fence and period",
        specific.total(),
        len(specific),
        specific.most_common(10),
    )
    print("Four choices in the next position", [(w, total[w]) for w in CANDIDATES])


if __name__ == "__main__":
    count([(encyclopedia.DEST / "index", 0)])
    count(((s.directory, s.first) for s in shards()), Articles("train").rows)
