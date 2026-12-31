"""Test what a Mass in another paragraph distinguishes about a repeated use."""

from __future__ import annotations

from bisect import bisect_right
from collections import Counter, defaultdict
from itertools import groupby
from pathlib import Path
from random import Random
from typing import TYPE_CHECKING, NamedTuple

from ai.training.allpairs.continuing.articles.run import ids
from ai.training.allpairs.distinctions.prepare import LINKS, WORK
from ai.training.corpus.links.lookup import Paragraphs, References

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator, Sequence

HOME = Path(__file__).parent
REPEATS = 8


class Instance(NamedTuple):
    """Position and external reference of an observed conflict."""

    group: int
    page: int
    position: int
    offset: int
    target: int


def members() -> Iterator[Instance]:
    """Read every occurrence in every conflicting anchored paragraph."""
    with (WORK / "members.tsv").open(encoding="utf-8") as f:
        next(f)
        for line in f:
            scope, *data = line.split()
            if scope == "paragraph":
                group, page, pos, offset, target = map(int, data)
                yield Instance(group, page, pos, offset, target)


def summarize(rows: list[Instance]) -> list[int]:
    """Count classes with conflicting outcomes, uses affected and minimum errors."""
    y = Counter(r.target for r in rows)
    if len(y) < 2:
        return [0] * 6
    result = [1, len(rows), len(rows) - max(y.values())]
    return result + (result if len({r.page for r in rows}) > 1 else [0] * 3)


def make_columns(articles: Iterable[set[int]]) -> set[int]:
    """Encode every distinct article set, keeping only possible three-way matches."""
    by_word: dict[int, int] = defaultdict(int)
    for i, article in enumerate(articles):
        for w in article:
            by_word[w] |= 1 << i
    return {col for col in by_word.values() if col.bit_count() >= 3}


def alternatives(columns: set[int], labels: list[int]) -> tuple[set[int], int, int]:
    """Return the classes and two bitsets, one for right and one for rival answers."""
    classes: dict[int, int] = defaultdict(int)
    for i, y in enumerate(labels):
        classes[y] |= 1 << i
    good = bad = 0
    for w in columns:
        # A unanimous group covers all its members. A single dissenter can
        # see a unanimous rival among the others. No other group decides.
        first = (w & -w).bit_length() - 1
        rest = w & ~classes[labels[first]]
        if not rest:
            good |= w
        elif rest.bit_count() == 1:
            bad |= rest
        elif (w ^ rest).bit_count() == 1:
            second = (rest & -rest).bit_length() - 1
            if not rest & ~classes[labels[second]]:
                bad |= w ^ rest
    return set(classes.values()), good, bad


def measure(columns: set[int], labels: list[int], counts: Counter[str]) -> None:
    """Solve exact intersection questions and measure external agreement."""
    classes, good, bad = alternatives(columns, labels)
    all_pages = (1 << len(labels)) - 1
    eligible = 0
    for y in classes:
        m = y.bit_count()
        if m >= 3:
            eligible |= y
        least = min(m, len(labels) - m)
        if least < 3:
            continue
        out = all_pages
        for w in columns:
            if w & y == y:
                out &= w
                if out == y:
                    break
        for k in ("3", "10"):
            if least >= int(k):
                counts["classes" + k] += 1
                counts["one" + k] += y in columns
                counts["joint" + k] += out == y
    for prefix, panel in [("all_", all_pages), ("supported_", eligible)]:
        counts[prefix + "n"] += panel.bit_count()
        counts[prefix + "exact"] += (panel & good & ~bad).bit_count()
        counts[prefix + "rivals"] += (panel & good & bad).bit_count()
        counts[prefix + "wrong"] += (panel & bad & ~good).bit_count()
        counts[prefix + "empty"] += (panel & ~(good | bad)).bit_count()


def interior(
    row: int,
    page_first: int,
    page_stop: int,
    starts: Sequence[int],
    text: Sequence[int],
) -> tuple[set[int], set[int]]:
    """Exclude the anchoring paragraph, keeping Mass presence only."""

    def gather(a: int, b: int) -> set[int]:
        return set(text[starts[a] : starts[b]]) - {0}

    adjacent = gather(max(row - 1, page_first), row) | gather(
        row + 1, min(row + 2, page_stop)
    )
    article = gather(page_first, row) | gather(row + 1, page_stop)
    return adjacent, article


def save(name: str, lines: list[str]) -> None:
    """Ensure reruns reproduce the saved numbers."""
    raw = "\n".join(lines) + "\n"
    path = HOME / name
    if path.exists() and path.read_text(encoding="utf-8") != raw:
        raise ValueError(f"Changed measurements for {path}")
    path.write_text(raw, encoding="utf-8")


class Check:
    """Verify every recorded conflict independently before inspecting other text."""

    def __init__(self, docs: Paragraphs, refs: References) -> None:
        """Use the original paragraphs and sparse labels to check the token tables."""
        self.docs = docs
        self.refs = refs
        self.starts = ids(LINKS / "index/starts")
        self.text = ids(LINKS / "index/text")
        self.raw_counts = [[0] * 6 for _ in range(2)]
        self.seen: set[tuple[int, str]] = set()

    def inspect(self, n: int, rows: list[Instance]) -> list[tuple[set[int], set[int]]]:
        """Regroup by original case and verify the original references."""
        usable = len({r.page for r in rows}) == len(rows)
        exact: dict[str, list[Instance]] = defaultdict(list)
        outside = []
        for x in rows:
            row = bisect_right(self.starts, x.position) - 1
            a = self.docs.page(x.page)
            if not a.first <= row < a.stop or self.starts[row] + x.offset != x.position:
                raise ValueError("Bad page or token address")
            if not any(
                r.start == x.offset and r.stop == x.offset + 1 and r.target == x.target
                for r in self.refs.links(row)
            ):
                raise ValueError("Missing annotation")
            raw = self.docs.text(row)
            exact[raw].append(x)
            if usable:
                outside.append(interior(row, a.first, a.stop, self.starts, self.text))
        key = {(x.offset, t.casefold()) for t, items in exact.items() for x in items}
        if (
            n != len(self.seen) + 1
            or len(key) != 1
            or self.seen & key
            or not summarize(rows)[0]
        ):
            raise ValueError("Invalid group")
        self.seen.update(key)
        for j, bags in enumerate(([rows], exact.values())):
            for bag in bags:
                for i, count in enumerate(summarize(bag)):
                    self.raw_counts[j][i] += count
        return outside


type Trials = dict[tuple[str, int], Counter[str]]


def run() -> None:
    """Evaluate the recorded and rearranged annotations against the same columns."""
    tests: Trials = defaultdict(Counter)
    selected = 0
    # A deterministic, non-security-sensitive control for label frequencies.
    rng = Random(20261231)  # ruff: ignore[suspicious-non-cryptographic-random-usage]
    with Paragraphs("train") as docs, References("train") as refs:
        audit = Check(docs, refs)
        for n, group in groupby(members(), key=lambda r: r.group):
            rows = sorted(group, key=lambda r: r.page)
            outside = audit.inspect(n, rows)
            if not outside:
                continue
            selected += 1
            columns = [make_columns(items) for items in zip(*outside, strict=True)]
            truth = [x.target for x in rows]
            for perm in range(REPEATS + 1):
                labels = rng.sample(truth, k=len(truth)) if perm else truth
                for name, cols in zip(("adjacent", "article"), columns, strict=True):
                    measure(cols, labels, tests[(name, perm)])
    write(tests, selected, audit.raw_counts)
    print(len(audit.seen), selected, audit.raw_counts, flush=True)


def write(tests: Trials, selected: int, raw_counts: list[list[int]]) -> None:
    """Bind the two reports to the same observations."""
    save(
        "case.tsv",
        [
            "form\tconflicts\taffected\terrors\tshared_conflicts\tshared_affected\tshared_errors",
            *[
                "\t".join([name, *map(str, values)])
                for name, values in zip(("folded", "original"), raw_counts, strict=True)
            ],
        ],
    )
    fields = sorted(tests[("article", 0)])
    lines = ["\t".join(["other", "permutation", "groups", *fields])]
    for (name, perm), counts in sorted(tests.items()):
        lines.append(
            "\t".join(
                [
                    name,
                    str(perm),
                    str(selected),
                    *(str(counts[item]) for item in fields),
                ]
            )
        )
    save("other.tsv", lines)


if __name__ == "__main__":
    run()
