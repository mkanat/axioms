"""Test variable-width alignment and exact gap completion on held-out sentences."""

from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass
from math import prod
from pathlib import Path
from statistics import median
from typing import TYPE_CHECKING

from ai.training.collections.align import WIDTHS, Frame, Intervals, Mobility, leaders
from ai.training.collections.order import measure_order

if TYPE_CHECKING:
    from collections.abc import Iterator, Mapping

    from ai.training.collections.align import Row

type Windows = dict[int, Row]


def sentences(path: Path) -> Iterator[Row]:
    """Keep punctuation in the coordinate system and bound it by sentence."""
    with path.open(encoding="utf-8") as source:
        for line in source:
            yield tuple(line.casefold().split())


def windows(path: Path) -> Windows:
    """Choose one seven-word window per eligible sentence, before masking."""
    result: Windows = {}
    for number, row in enumerate(sentences(path)):
        starts = [
            i for i in range(len(row) - 6) if all(w.isalpha() for w in row[i : i + 7])
        ]
        if starts:
            start = starts[number % len(starts)]
            result[number] = row[start : start + 7]
    return result


def frame(row: Row, width: int) -> Frame:
    """Expose only the two symbols immediately to each side of a gap."""
    return Frame(row[0], row[1], row[2 + width], row[3 + width])


def groups(data: Mobility, visible: Frame) -> Iterator[str]:
    """Report separately on endpoints known individually but never together."""
    yield "all"
    if visible.pair not in data.together and all(
        w in data.vocabulary for w in visible.pair
    ):
        yield "novel"


@dataclass
class Distances:
    """Track exact width, gap presence and ties for one true width."""

    n: int = 0
    exact: float = 0
    binary: float = 0
    ties: int = 0

    def add(self, choices: set[int], truth: int) -> None:
        """Split credit uniformly across all winning widths."""
        self.n += 1
        self.exact += (truth in choices) / len(choices)
        zero = (0 in choices) / len(choices)
        self.binary += zero if truth == 0 else 1 - zero
        self.ties += len(choices) > 1


def measure_widths(data: Mobility, cases: Windows) -> None:
    """Balance the adjacent and nonadjacent classes for the binary test."""
    results: defaultdict[tuple[str, str], list[Distances]] = defaultdict(
        lambda: [Distances() for _ in WIDTHS]
    )
    for width in WIDTHS:
        for row in cases.values():
            visible = frame(row, width)
            for method, choices in data.widths(visible).items():
                for group in groups(data, visible):
                    results[(group, method)][width].add(choices, width)
    print("pair method N-by-width exact-by-width% mean% gap-presence% ties")
    for (group, method), widths in results.items():
        counts = [w.n for w in widths]
        if not all(counts):
            continue
        accuracy = [w.exact / w.n for w in widths]
        adjacent, *gaps = [w.binary / w.n for w in widths]
        balanced = (adjacent + sum(gaps) / len(gaps)) / 2
        print(
            group,
            method,
            counts,
            [round(100 * a, 2) for a in accuracy],
            f"{100 * sum(accuracy) / len(widths):.2f}",
            f"{100 * balanced:.2f}",
            sum(w.ties for w in widths),
        )


@dataclass(frozen=True)
class Answer:
    """An answer pool, a top tie and the position of the original text."""

    admitted: bool | None
    count: int
    hit: bool
    pool: int = 0


def evaluate[T, S: (int, tuple[int, ...])](
    candidates: Mapping[T, S], truth: T
) -> Answer:
    """Evaluate success at the candidate and winner stages separately."""
    choices = leaders(candidates)
    return Answer(truth in candidates, len(choices), truth in choices, len(candidates))


def independent(data: Mobility, visible: Frame, truth: Row) -> Answer:
    """Score the Cartesian product implicitly."""
    slots = [
        evaluate(data.column(visible.pair, len(truth), i), word)
        for i, word in enumerate(truth, start=1)
    ]
    return Answer(
        all(a.admitted for a in slots),
        prod(a.count for a in slots),
        all(a.hit for a in slots),
        prod(a.pool for a in slots),
    )


@dataclass
class Fills:
    """Keep abstentions in the denominator and include every unseen answer."""

    n: int = 0
    answered: int = 0
    accepted: int | None = 0
    ties: int = 0
    unique_hits: int = 0
    credit: float = 0
    joint: float = 0
    new: float = 0

    def add(self, answer: Answer, width_credit: float, *, unobserved: bool) -> None:
        """Give zero on abstention and reciprocal credit on top ties."""
        self.n += 1
        self.answered += answer.count > 0
        if answer.admitted is None:
            self.accepted = None
        elif self.accepted is not None:
            self.accepted += answer.admitted
        self.ties += answer.count > 1
        self.unique_hits += answer.hit and answer.count == 1
        if answer.hit:
            self.credit += 1 / answer.count
            self.joint += width_credit / answer.count
            self.new += unobserved / answer.count


def compare(
    data: Mobility,
    intervals: Intervals,
    visible: Frame,
    truth: Row,
) -> dict[str, Answer]:
    """Evaluate each interval rule on the same input."""
    pair = visible.pair
    width = len(truth)
    full = intervals.between[pair]
    joined = intervals.join(pair)
    moved = data.move(pair, width)
    kept = data.move(pair, width, earlier=((), ()))
    choices = leaders({w: (full[w], *score) for w, score in joined.items()}) or moved
    return {
        "common": Answer(
            truth in intervals.all,
            len(intervals.common),
            truth in intervals.common,
            len(intervals.all),
        ),
        "left": evaluate(intervals.after[visible.left], truth),
        "right": evaluate(intervals.before[visible.right], truth),
        "both": evaluate(full, truth),
        "join": evaluate(joined, truth),
        "columns": independent(data, visible, truth),
        "move": Answer(None, len(moved), truth in moved),
        "retain": Answer(None, len(kept), truth in kept),
        "priority": Answer(None, len(choices), truth in choices),
    }


def show(
    index: int, visible: Frame, intervals: Intervals, truth: Row, moved: Answer
) -> None:
    """Print original and recovered spans using zero-based held-out row indices."""
    joined = intervals.join(visible.pair)
    top = leaders(joined)
    left, right = visible.pair
    if len(top) == 1:
        choice = next(iter(top))
        l_count = intervals.after[left][choice]
        r_count = intervals.before[right][choice]
        print(
            f"join {index} {left} [{' '.join(choice)}] {right} ({l_count}, {r_count}), original [{' '.join(truth)}]"
        )
    if moved.hit and truth not in joined:
        new = truth not in intervals.all
        print(
            f"move {index} {left} [{' '.join(truth)}] {right}, {moved.count} winners, new={new}"
        )


def measure_fills(
    data: Mobility, train: Path, cases: Windows, width: int, *, examples: bool
) -> None:
    """Compare words available in entire rows, joined spans and single columns."""
    intervals = Intervals(
        sentences(train), {frame(row, width).pair for row in cases.values()}, width
    )
    results: defaultdict[tuple[str, str], Fills] = defaultdict(Fills)
    unknown = 0
    unobserved = 0
    compatible: list[int] = []
    for index, row in cases.items():
        visible = frame(row, width)
        truth = row[2 : 2 + width]
        unknown += any(word not in data.vocabulary for word in truth)
        new = truth not in intervals.all
        unobserved += new
        labels = list(groups(data, visible))
        widths = data.widths(visible)["nearest"]
        width_credit = (width in widths) / len(widths)

        methods = compare(data, intervals, visible, truth)
        if new and methods["columns"].admitted:
            compatible.append(methods["columns"].pool)
        if (
            examples
            and width > 1
            and ("novel" in labels or (new and methods["move"].hit))
        ):
            show(index, visible, intervals, truth, methods["move"])
        for method, result in methods.items():
            for group in labels:
                results[(group, method)].add(result, width_credit, unobserved=new)

    print(
        f"width {width}, {unknown} gaps containing unknown words, {unobserved} unobserved interiors"
    )
    if compatible:
        print(
            f"columns admit {len(compatible)} new interiors with median {median(compatible)} possible fills"
        )
    print(
        "pair method N answered admitted ties unique-hits credit exact% joint% unseen-credit"
    )
    for (group, method), stats in sorted(results.items()):
        print(
            group,
            method,
            stats.n,
            stats.answered,
            stats.accepted,
            stats.ties,
            stats.unique_hits,
            f"{stats.credit:.2f}",
            f"{100 * stats.credit / stats.n:.2f}",
            f"{100 * stats.joint / stats.n:.2f}",
            f"{stats.new:.2f}",
        )

    if width > 1:
        measure_order(
            data,
            intervals,
            ((frame(row, width).pair, row[2 : 2 + width]) for row in cases.values()),
        )


def main() -> None:
    """Run all widths on a prepared corpus."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", choices=("brown", "books"))
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--examples", action="store_true")
    args = parser.parse_args()
    root = Path("tmp/symbols") / args.corpus
    train = root / "train.txt"
    cases = windows(root / f"{args.split}.txt")
    print(args.corpus, args.split, len(cases), "windows")
    data = Mobility(
        sentences(train),
        {frame(row, width) for row in cases.values() for width in WIDTHS},
    )
    measure_widths(data, cases)
    for width in (1, 2, 3):
        measure_fills(data, train, cases, width, examples=args.examples)


if __name__ == "__main__":
    main()
