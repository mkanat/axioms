"""Compare the sealed predictions to editorial references of previously unseen books."""

from __future__ import annotations

import argparse
import subprocess
from collections import Counter, defaultdict
from fractions import Fraction
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.editions.lookup import DEST, rows
from ai.training.corpus.editions.overlap import flagged
from ai.training.corpus.prepare import number
from ai.training.editions.discover.common import (
    OUT,
    PRIMARY,
    compile_study,
    lines,
    pair,
    panels,
    project,
    rules,
)
from ai.training.editions.discover.contrasts import save

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence
    from pathlib import Path

    from ai.training.editions.discover.common import Words


class Card(NamedTuple):
    """Restore the canonical address and the position on each unlabelled list."""

    row: int
    right: int
    book: str
    chapter: int
    exact: int
    narrow: int
    clear: bool
    left_size: int
    right_size: int

    def group(self) -> tuple[str, int, int]:
        """Require the same chapter and the same number of offered words."""
        return self.book, self.chapter, self.right_size


def exchange(records: Sequence[Card]) -> list[int]:
    """Assign disjoint pairs within each panel. Leave any unpaired row out."""
    candidates: dict[tuple[str, int, int], list[int]] = defaultdict(list)
    for i, r in enumerate(records):
        candidates[r.group()].append(i)
    rivals = [-1] * len(records)
    for offers in candidates.values():
        offers.sort(key=lambda i: number(f"discover-swap-0 {records[i].row}"))
        for a, b in zip(offers[::2], offers[1::2], strict=False):
            rivals[a], rivals[b] = b, a
    return rivals


def ids(texts: Sequence[Words], path: Path) -> list[int]:
    """Reproduce both independent orders using just the projected words."""
    order = sorted(range(len(texts)), key=texts.__getitem__)
    if [texts[i] for i in order] != lines(path, "full", 0):
        raise ValueError("Text disagrees with sorted passages")
    return order


def broad(x: str, y: str) -> set[str]:
    """Count passages per spelling and separate broad from narrow origins."""
    result: set[str] = set()
    for edition in (x, y):
        data = lines(DEST / f"train.{edition}.txt", "full", 0)
        counts = Counter(w for text in data for w in set(text))
        result.update(w for w, f in counts.items() if 32 * f > len(data))
    return result


def cards(key: str, split: str, panel: str) -> list[Card]:
    """Supply the original right-side row only after forecasts have been written."""
    x, y = pair(key)
    place = OUT / key / split / panel
    labels = list(rows(split, [x, y]))
    a = [project(v.text[x], panel, 0) for v in labels]
    b = [project(v.text[y], panel, 1) for v in labels]
    asked = ids(a, place / (x + ".txt"))
    offered = ids(b, place / (y + ".txt"))
    answer = {j: r for r, j in enumerate(offered)}
    avoid = flagged(split)
    if split == "test":
        avoid.update(flagged(split, "dev"))
    common = broad(x, y)
    result = []
    for i in asked:
        chapter = labels[i].ref
        shared = set(a[i]) & set(b[i])
        small = len(shared - common)
        result.append(
            Card(
                i,
                answer[i],
                chapter.book,
                chapter.chapter,
                len(shared),
                small,
                i not in avoid,
                len(a[i]),
                len(b[i]),
            )
        )
    return result


def references(questions: Sequence[Card], path: Path) -> list[int]:
    """Encode each reference, chapter group and possible exchange partner."""
    chapters: dict[tuple[str, int], int] = {}
    other = exchange(questions)
    with path.open("w", encoding="ascii") as f:
        for i, card in enumerate(questions):
            chapter = chapters.setdefault((card.book, card.chapter), len(chapters))
            print(i, card.right, chapter, other[i], file=f)
    return other


class Rank(NamedTuple):
    """Keep the full ordering at the intended address, the top row and the rival."""

    query: int
    answer: int
    num: int
    den: int
    first: int
    best: int
    total: int
    ahead: int
    equal: int
    near_ahead: int
    near_equal: int
    rival: int
    other: int

    def top(self, n: int = 1) -> float:
        """Take the expected credit within ties."""
        return min(1.0, max(0, n - self.ahead) / self.equal)

    def chapter(self) -> float:
        """Condition the comparison on candidate rows in the same chapter."""
        return 0.0 if self.near_ahead else 1.0 / self.near_equal

    def difference(self) -> Fraction:
        """Subtract the rival's score. The omitted factor two cancels."""
        return Fraction(self.num, self.den) - Fraction(self.rival, self.other)


def read(path: Path, questions: Sequence[Card]) -> list[Rank]:
    """Check shapes and the correspondence of question and answer IDs."""
    with path.open(encoding="ascii") as f:
        result = []
        for i, (row, item) in enumerate(zip(f, questions, strict=True)):
            rank = Rank(*map(int, row.split()))
            if (rank.query, rank.answer) != (i, item.right):
                raise ValueError("Unexpected target row")
            if (
                rank.equal < 1
                or rank.near_equal < 1
                or (rank.first == rank.answer) != (rank.top() == 1)
            ):
                raise ValueError("Inconsistent ranking")
            result.append(rank)
    return result


def groups(questions: Sequence[Card]) -> Iterator[tuple[str, list[int]]]:
    """Identify sets before interpreting the output of any writer."""
    labels: dict[str, list[int]] = defaultdict(list)
    chapters: dict[tuple[str, int], list[int]] = defaultdict(list)
    for i, v in enumerate(questions):
        labels["all"].append(i)
        if not v.exact:
            labels["none"].append(i)
        if v.narrow == 0:
            labels["broad"].append(i)
        if v.clear:
            labels["clear"].append(i)
            if v.narrow == 0:
                labels["broad_clear"].append(i)
        if v.left_size and v.right_size:
            labels["nonempty"].append(i)
        chapters[(v.book, v.chapter)].append(i)
        labels[v.book].append(i)
    labels["per_chapter"] = [
        min(group, key=lambda i: number(f"discover-row {questions[i].row}"))
        for group in chapters.values()
    ]
    yield from labels.items()


def paired(
    ranks: Sequence[Rank], rivals: Sequence[int], sample: Sequence[int]
) -> tuple[int, int, int]:
    """Require both members in the sample. Prefer the larger combined fraction."""
    included = set(sample)
    counts: Counter[int] = Counter()
    for i in sample:
        j = rivals[i]
        if j > i and j in included:
            d = ranks[i].difference() + ranks[j].difference()
            counts[(d > 0) - (d < 0)] += 1
    return counts[1], counts[-1], counts[0]


def summary(
    ranks: Sequence[Rank], rivals: Sequence[int], sample: Sequence[int]
) -> tuple[str, ...]:
    """Count exact first choices before giving fractional credit to ties."""
    n = len(sample)
    unique = sum(ranks[i].first == ranks[i].answer for i in sample)
    whole = sum(ranks[i].top() for i in sample)
    ten = sum(ranks[i].top(10) for i in sample)
    near = sum(ranks[i].chapter() for i in sample)
    positive = sum(ranks[i].num > 0 for i in sample)
    return (
        str(n),
        str(positive),
        str(unique),
        f"{whole:.4f}",
        f"{ten:.4f}",
        f"{near:.4f}",
        *(str(z) for z in paired(ranks, rivals, sample)),
    )


def count(program: Path, key: str, split: str, panel: str) -> None:
    """Evaluate all published answers in one panel."""
    place = OUT / key / split / panel
    methods = rules(key, panel)
    questions = cards(key, split, panel)
    target = place / "references"
    rivals = references(questions, target)
    subprocess.run([program, target, *(place / m for m in methods)], check=True)
    ledger = {m: read(place / (m + ".ranks"), questions) for m in methods}
    with (place / "results.tsv").open("w", encoding="ascii") as f:
        print(
            "group rule n supported alone first ten chapter wins losses ties".replace(
                " ", "\t"
            ),
            file=f,
        )
        for k, sample in groups(questions):
            for m, ranks in ledger.items():
                print(k, m, *summary(ranks, rivals, sample), sep="\t", file=f)
    save(place / "paired.tsv", ledger, groups(questions), questions)
    print(key, split, panel, len(questions), "passages", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("pair", nargs="*", default=[PRIMARY])
    args = parser.parse_args()
    command = compile_study("evaluate")
    for version in args.pair:
        for group in panels(version):
            count(command, version, args.split, group)
