"""Make all role decisions from the retained positions before scoring the answers."""

from __future__ import annotations

import argparse
import csv
from collections import Counter
from contextlib import ExitStack
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.reading import number, roles
from ai.training.simple.reading.corpus import DATA, SPLITS

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.simple.reading.roles import (
        Context,
        Inventory,
        Matrix,
        Pair,
        Second,
    )

OUT = DATA / "positions"
RULES = (
    "actual",
    "crossed",
    "ordinal",
    "second",
    "opposite",
    "by_order",
    "revealed",
    "all_correct",
)
HEADER = ("row", "rule", "a", "b", "c", "d")
type Alternatives = dict[str, int]


def literal(a: Context, b: Context) -> Alternatives:
    """Compare left, reflected, unsigned and contiguous matches on the same positions."""
    left = dict(a)
    source = dict(b)
    near = Counter(w for i, w in b if i < 0)
    n = 0
    for i in range(-1, -roles.REACH - 1, -1):
        if i not in left or source.get(i) != left[i]:
            break
        n += 1
    return {
        "signed": sum(source.get(i) == w for i, w in a),
        "mirror": sum(source.get(-i) == w for i, w in a),
        "unordered": sum((Counter(left.values()) & near).values()),
        "continuous": n,
    }


class Request(NamedTuple):
    """Sort the two sources by position and present the two prefixes independently."""

    row: int
    first: Context
    second: Context | None
    candidates: Pair
    starts: Matrix

    @classmethod
    def from_page(cls, q: number.Exchange) -> Request:
        """Use only columns to the left of the open symbol in each Simple prompt."""
        i, j = sorted((q.site.original, q.site.other))
        p = q.site.pivot
        order_one = roles.context(q.simple, p, prefix=True)
        options = (
            roles.context(q.source, i, prefix=False),
            roles.context(q.source, j, prefix=False),
        )
        a, b = 512 - abs(p - i), 512 - abs(p - j)
        if q.simple.count(q.y) != 1:
            return cls(q.who.row, order_one, None, options, (a, b, -1, -1))
        r = q.simple.index(q.y)
        if r <= p:
            raise ValueError("Alternative already visible")
        return cls(
            q.who.row,
            order_one,
            roles.context(q.simple, r, prefix=True),
            options,
            (a, b, 512 - abs(r - i), 512 - abs(r - j)),
        )


def tables(
    first: Context, second: Context | None, b: Pair, data: Inventory, rule: str
) -> Iterator[tuple[str, Matrix]]:
    """Compare two positions and withhold the second task where unavailable."""

    def scores(a: Context, side: Context) -> Alternatives:
        if rule != "actual":
            return {rule: data.count(a, side).total}
        methods = data.variants(a, side)
        methods[rule] = methods.pop("both")
        methods.update(literal(a, side))
        return methods

    one = scores(first, b[0])
    two = scores(first, b[1])
    three = scores(second, b[0]) if second is not None else {}
    four = scores(second, b[1]) if second is not None else {}
    for k, points in one.items():
        yield k, (points, two[k], three.get(k, -1), four.get(k, -1))


def questions(part: str) -> list[Request]:
    """Strip the answer key from each request before evaluating any rule."""
    return [Request.from_page(q) for q in number.cohort(part)]


def givens(items: list[Request]) -> Iterator[tuple[int, str, Matrix]]:
    """Use only the order and distance to Start for the two ordinal controls."""
    for q in items:
        yield q.row, "nearest", q.starts
        yield q.row, "first", (1, 0, 0, 1) if q.second is not None else (1, 0, -1, -1)


def evaluate(
    data: Inventory, training: Second, rule: str
) -> Iterator[tuple[int, str, Matrix, int, int]]:
    """Evaluate order and the four-way preference on B without revealing its values."""
    if rule not in {"actual", "crossed", "ordinal"}:
        raise ValueError(rule)
    for q in training.masked:
        for name, values in tables(q.prompts[0], q.prompts[1], q.sources, data, rule):
            result = roles.reciprocal(values)
            if name == "actual" and result != training.resolved.get(q.who):
                raise ValueError("Inconsistent assignment")
            yield q.who.row, name, values, -1 if result is None else result, q.crossed


def publish(parts: list[str], *, include_training: bool = False) -> None:
    """Use each inventory in turn without reading any stored scores."""
    OUT.mkdir(parents=True, exist_ok=True)
    training = roles.admit(*roles.train())
    opened = {part: questions(part) for part in parts}
    if not opened and not include_training:
        raise ValueError("Select evaluation data or training replay")
    print("Placement counts", list(training.counts()), flush=True)
    print(
        "Target questions",
        {part: len(issues) for part, issues in opened.items()},
        flush=True,
    )
    with ExitStack() as stack:
        output = {}
        for part, items in opened.items():
            handle = stack.enter_context(
                (OUT / f"{part}.partial").open("w", encoding="ascii", newline="")
            )
            stream = csv.writer(handle, delimiter="\t", lineterminator="\n")
            stream.writerow(HEADER)
            output[part] = stream
            stream.writerows((n, key, *values) for n, key, values in givens(items))
        training_file = None
        if include_training:
            f = stack.enter_context(
                (OUT / "training.partial").open("w", encoding="ascii", newline="")
            )
            training_file = csv.writer(f, delimiter="\t", lineterminator="\n")
            training_file.writerow((*HEADER, "decision", "answer"))
        for k in RULES:
            if not opened and k not in {"actual", "crossed", "ordinal"}:
                break
            data = training.inventory(k)
            print(k, len(data.signed), "distinct observations", flush=True)
            if training_file is not None and k in {"actual", "crossed", "ordinal"}:
                training_file.writerows(
                    (n, key, *values, choice, gold)
                    for n, key, values, choice, gold in evaluate(data, training, k)
                )
            for part, items in opened.items():
                output[part].writerows(
                    (q.row, key, *values)
                    for q in items
                    for key, values in tables(q.first, q.second, q.candidates, data, k)
                )
            del data
    for part in [*opened, *(["training"] if include_training else [])]:
        (OUT / f"{part}.partial").replace(OUT / f"{part}.tsv")


def main() -> None:
    """Write targeted decisions with the second-position admissions kept fixed."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parts", choices=SPLITS, nargs="+")
    parser.add_argument(
        "--training", action="store_true", help="also audit the withheld B values"
    )
    args = parser.parse_args()
    publish(args.parts, include_training=args.training)


if __name__ == "__main__":
    main()
