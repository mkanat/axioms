"""Interpret permutation ranks and join sealed answers to recorded short orders."""

from __future__ import annotations

from collections import Counter
from itertools import batched
from math import factorial, prod
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.order.prepare import MAXIMUM, WORK
from ai.training.descriptions.order.write import data

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence
    from pathlib import Path

    from ai.training.descriptions.order.prepare import Order

type Ranks = tuple[int, ...] | range
type Positions = tuple[tuple[int, int], ...]
RULES = (
    "short",
    "joint",
    "mirror",
    "unsigned",
    "sign",
    "present",
    "source",
    "direct",
    "early",
    "literal",
)


def position(order: Order) -> tuple[int, int]:
    """Count distinct possibilities and preceding possibilities without enumeration."""
    counts = Counter(order)
    total = factorial(len(order)) // prod(factorial(n) for n in counts.values())
    remaining = total
    rank = 0
    for i, word in enumerate(order):
        size = len(order) - i
        lower = sum(n for other, n in counts.items() if other < word)
        rank += remaining * lower // size
        remaining = remaining * counts[word] // size
        counts[word] -= 1
    return total, rank


def permutation(bag: Order, rank: int) -> Order:
    """Return the requested order in the lexicographic list of different orders."""
    counts = Counter(sorted(bag))
    size = len(bag)
    remaining = position(bag)[0]
    if not 0 <= rank < remaining:
        raise ValueError("Permutation rank outside the bag")
    words: list[str] = []
    while size:
        for word, n in counts.items():
            group = remaining * n // size
            if rank < group:
                remaining = group
                size -= 1
                counts[word] -= 1
                words.append(word)
                break
            rank -= group
    return tuple(words)


def unpack(field: str, size: int) -> Ranks:
    """Recognize all, none or an increasing list of permutation ranks."""
    if field == "*":
        return range(size)
    if field == "-":
        return ()
    result = tuple(map(int, field.split(",")))
    if min(result) < 0 or max(result) >= size or sorted(set(result)) != list(result):
        raise ValueError("Expected valid and distinct increasing ranks")
    return result


def choices(text: str, bag: Order) -> tuple[int, int]:
    """Check two candidate controls for ordering and the supplied bag."""
    a, b = (tuple(sequence.split()) for sequence in text.split("\t"))
    if a >= b or any(tuple(sorted(order)) != bag for order in (a, b)):
        raise ValueError("Expected two different sorted alternatives with the same bag")
    return position(a)[1], position(b)[1]


def endpoints(fields: str) -> Positions:
    """Read first and last positions, with a zero pair if a word was absent."""
    values = list(map(int, fields.split()))
    if len(values) % 2:
        raise ValueError("Expected first and last positions")
    return tuple((a, b) for a, b in batched(values, 2))


class Answer(NamedTuple):
    """The reader can now see both the requests and hidden answers."""

    ordinal: int
    target: Order
    bag: Order
    points: Positions
    total: int
    truth: int
    seen: Ranks
    winners: dict[str, Ranks]
    pair: tuple[int, int] | None

    def credit(self, key: str, rival: int | None = None) -> float:
        """Share credit among the best distinct orders."""
        options = self.winners[key]
        return (
            1 / len(options)
            if (self.truth if rival is None else rival) in options
            else 0
        )

    def category(self) -> str:
        """Separate unknown complete bags, unknown orders and observed orders."""
        if not self.seen:
            return "new"
        return "observed" if self.truth in self.seen else "different"

    def reconstructed(self) -> str:
        """Reconstruct a line in the request file, without using its order."""
        fields = " ".join(str(k) for pair in self.points for k in pair)
        return f"{' '.join(self.bag)}\t{fields}\n"


def reference(question: str, label: str) -> tuple[int, Order, Order, Positions]:
    """Check visibility and ensure the supplied Masses match the answer."""
    supplied, fields = question.split("\t")
    bag = tuple(supplied.split())
    first_last = endpoints(fields)
    index, hidden = label.split("\t")
    target = tuple(hidden.split())
    if (
        len(first_last) != len(bag)
        or tuple(sorted(target)) != bag
        or not 2 <= len(target) <= MAXIMUM
    ):
        raise ValueError("Question and reference disagree")
    return int(index), target, bag, first_last


def answer(raw: Sequence[str], *, restricted: bool) -> Answer:
    """Check candidate accounting before any scoring."""
    index, target, bag, first_last = reference(raw[0], raw[1])
    total, truth = position(target)
    requested = choices(raw[3], bag) if restricted else None
    n, seen, *fields_out = raw[2].rstrip("\n").split("\t")
    if int(n) != total or total < 2 or (requested and truth not in requested):
        raise ValueError("Invalid set of orders")
    winners = {
        rule: unpack(text, total) for rule, text in zip(RULES, fields_out, strict=True)
    }
    if any(
        not ranks or (requested and set(ranks).difference(requested))
        for ranks in winners.values()
    ):
        raise ValueError("No winner or invalid choice")
    return Answer(
        index,
        target,
        bag,
        first_last,
        total,
        truth,
        unpack(seen, total),
        winners,
        requested,
    )


def answers(
    study: str, *, paired: bool = False, restricted: bool = False, folder: Path = WORK
) -> Iterator[Answer]:
    """Read complete files in parallel, failing on any difference in length."""
    suffix = ".paired" if paired else ""
    base = data(study) + suffix
    kind = "two" if restricted else "open"
    if restricted and not paired:
        raise ValueError("Two choices are only available on matched pairs")
    with (
        (folder / f"{base}.asks").open(encoding="utf-8") as queries,
        (folder / f"{base}.gold").open(encoding="utf-8") as labels,
        (folder / f"{study}{suffix}.{kind}").open(encoding="utf-8") as output,
    ):
        columns = next(output).rstrip("\n").split("\t")
        if columns != ["count", "observed", *RULES]:
            raise ValueError("Unexpected response fields")
        if restricted:
            with (folder / f"{base}.rivals").open(encoding="utf-8") as rivals:
                for values in zip(queries, labels, output, rivals, strict=True):
                    yield answer(values, restricted=True)
        else:
            for values in zip(queries, labels, output, strict=True):
                yield answer(values, restricted=False)
