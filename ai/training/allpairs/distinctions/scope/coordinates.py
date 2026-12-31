"""Measure what direction, exact displacement and observed zeros preserve."""

from __future__ import annotations

from bisect import bisect_right
from collections import Counter, defaultdict
from itertools import groupby
from random import Random
from typing import TYPE_CHECKING

from ai.training.allpairs.continuing.articles.run import ids
from ai.training.allpairs.distinctions.prepare import LINKS
from ai.training.corpus.links.lookup import Paragraphs

from .other import HOME, REPEATS, measure, members, save

if TYPE_CHECKING:
    from collections.abc import Iterable, Sequence

    from .other import Instance, Trials


def placements(
    rows: list[Instance], docs: Paragraphs, starts: Sequence[int], text: Sequence[int]
) -> Iterable[tuple[int, int, int, int]]:
    """Yield article number, Mass and its two signed offsets."""
    for i, x in enumerate(rows):
        page = docs.page(x.page)
        center = bisect_right(starts, x.position) - 1
        for j in range(page.first, page.stop):
            if j == center:
                continue
            for p in range(starts[j], starts[j + 1] - 1):
                yield i, text[p], j - center, p - x.position


def families(
    observations: Iterable[tuple[int, int, int, int]], n: int
) -> dict[str, set[int]]:
    """Every type of question yields a set of nonempty article sets."""
    article: dict[int, int] = defaultdict(int)
    direction: dict[int, int] = defaultdict(int)
    paragraphs: dict[int, int] = defaultdict(int)
    tokens: dict[int, int] = defaultdict(int)
    for i, w, d, t in observations:
        bit = 1 << i
        article[w] |= bit
        direction[w if d > 0 else -w] |= bit
        paragraphs[(d << 32) + w] |= bit
        tokens[(t << 32) + w] |= bit
    out = {
        name: {col for col in cols.values() if col.bit_count() >= 3}
        for name, cols in [
            ("article", article),
            ("direction", direction),
            ("paragraph", paragraphs),
            ("token", tokens),
        ]
    }
    out["combined"] = set.union(*out.values())
    universe = (1 << n) - 1
    out["balanced"] = {
        v
        for col in out["article"]
        if n - col.bit_count() >= 3
        for v in (col, col ^ universe)
    }
    out["zero"] = out["article"] | {
        col ^ universe for col in article.values() if n - col.bit_count() >= 3
    }
    return out


def groups() -> Iterable[tuple[list[Instance], dict[str, set[int]]]]:
    """Use the same page order and group screen as in the presence audit."""
    starts = ids(LINKS / "index/starts")
    text = ids(LINKS / "index/text")
    with Paragraphs("train") as docs:
        for _, group in groupby(members(), key=lambda r: r.group):
            rows = sorted(group, key=lambda r: r.page)
            if len(rows) != len({r.page for r in rows}):
                continue
            yield rows, families(placements(rows, docs, starts, text), len(rows))


def run() -> None:
    """Compare actual and rearranged destination sets under every coordinate."""
    tests: Trials = defaultdict(Counter)
    rng = Random(20261231)  # ruff: ignore[suspicious-non-cryptographic-random-usage]
    count = 0
    for rows, views in groups():
        count += 1
        truth = [x.target for x in rows]
        for perm in range(REPEATS + 1):
            labels = rng.sample(truth, k=len(truth)) if perm else truth
            for name, columns in views.items():
                measure(columns, labels, tests[(name, perm)])
    original = (HOME / "other.tsv").read_text(encoding="utf-8").splitlines()
    lines = [original[0]]
    fields = lines[0].split("\t")[3:]
    for (name, i), counts in sorted(tests.items()):
        line = "\t".join(
            [name, str(i), str(count), *(str(counts[key]) for key in fields)]
        )
        if name == "article" and line not in original:
            raise ValueError("Different reference calculation")
        lines.append(line)
    save("coordinates.tsv", lines)


if __name__ == "__main__":
    run()
