"""Check complete saved decisions against the external matching and completion keys."""

from __future__ import annotations

from collections import defaultdict
from itertools import batched
from typing import TYPE_CHECKING, NamedTuple

from ai.training.lexicon.examples.draw import MODES, OUT
from ai.training.lexicon.examples.predict import TABLES

if TYPE_CHECKING:
    from collections.abc import Iterator

type Record = dict[str, int]
type Codes = dict[int, Record]
type Ground = dict[int, set[tuple[int, int]]]
type Votes = tuple[int, int]
type Scores = dict[str, Votes]


class Key(NamedTuple):
    """Matching orientation and exposure checks. A zero offer is unavailable."""

    n: int
    mode: str
    match: int
    offer: int
    checked: bool
    source: str
    screen: bool
    strict: bool


class Result(NamedTuple):
    """One spelling contributes at most one unit for each comparison."""

    key: Key
    support: Record
    match: Scores
    ending: Scores


def rows(name: str) -> Iterator[list[int]]:
    """Read an integer ledger without a header."""
    with (OUT / name).open(encoding="ascii") as f:
        for line in f:
            yield list(map(int, line.split()))


def proofs() -> Ground:
    """Keep the original revision and definition for each exact XML match."""
    labels: Ground = defaultdict(set)
    for slot, _, revision, definition, _ in rows("literal.tsv"):
        labels[slot].add((revision, definition))
    return labels


def orientation[T](items: list[T]) -> int:
    """Return +1 for pairing 0 with 2, -1 for 0 with 3 or 0 for another grouping."""
    a, b, c, d = items
    if a != b:
        if (a, b) == (c, d):
            return 1
        if (a, b) == (d, c):
            return -1
    return 0


def markup(labels: Ground, n: int, truth: int) -> str:
    """Keep conflicts separate from incomplete evidence."""
    found = [labels.get(i, set()) for i in range(4 * n - 3, 4 * n + 1)]
    if any(len(s) != 1 for s in found):
        return "partial"
    actual = orientation([next(iter(s)) for s in found])
    if not actual:
        return "different"
    return "agree" if actual == truth else "swapped"


def keys() -> Iterator[Key]:
    """Validate source pairings and align the independent passage overlap screen."""
    offered = {n: 1 - 2 * answer for n, answer in rows("offers.tsv")}
    observed = proofs()
    checks = batched(rows("overlap.tsv"), 4)
    with (OUT / "answers.tsv").open(encoding="ascii") as f:
        for n, (line, batch) in enumerate(zip(f, checks, strict=True), 1):
            raw, mode, answer, checked, *addresses = line.split()
            truth = 1 - 2 * int(answer)
            origins = [tuple(map(int, s.split(","))) for s in addresses]
            if (
                int(raw) != n
                or mode not in MODES
                or truth not in {-1, 1}
                or len({s[0] for s in origins}) != 1
                or orientation([s[1] for s in origins]) != truth
            ):
                raise ValueError(f"Incorrect pairing in question {n}")
            if [slot for slot, *_ in batch] != list(range(4 * n - 3, 4 * n + 1)):
                raise ValueError(f"Incorrect overlap screen in question {n}")
            screen = not any(item[1] for item in batch)
            strict = not any(any(item[1:]) for item in batch)
            yield Key(
                n,
                mode,
                truth,
                offered.pop(n, 0),
                bool(int(checked)),
                markup(observed, n, truth),
                screen,
                strict,
            )
    if offered:
        raise ValueError("Extra continuation offers")


def saved(name: str) -> Codes:
    """Reject repeated decisions or incomplete rows."""
    result: Codes = {}
    with (OUT / name).open(encoding="ascii") as f:
        header = next(f).split()[1:]
        for row in f:
            n, *values = map(int, row.split())
            if n in result or (
                not name.startswith("support.") and set(values) - {0, 1, -1}
            ):
                raise ValueError(f"Unexpected record in {name}")
            result[n] = dict(zip(header, values, strict=True))
    return result


def choice(a: int, b: int, order: int) -> Votes:
    """Evaluate decisions in both assignments when the pairing is unresolved."""
    if not order:
        return a, b
    value = a if order > 0 else b
    return value, value


def score(match: Record, ending: Record, key: Key) -> tuple[Scores, Scores]:
    """Each outcome is recorded twice for half credit over a tied assignment."""
    use = {name: (v * key.match, v * key.match) for name, v in match.items()}
    end: Scores = {}
    if key.offer:
        for name in ("own", "direct", "match"):
            value = ending[name] * (key.match if name == "match" else key.offer)
            end[name] = (value, value)
        for name in ("donor", "sum"):
            a, b = (ending[name + k] * key.offer for k in ("0", "1"))
            end[name] = choice(a, b, ending["match"])
            end[name + "_actual"] = choice(a, b, key.match)
            end[name + "_other"] = choice(a, b, -key.match)
            end[name + "_random"] = choice(a, b, 0)
    return use, end


def results() -> Iterator[Result]:
    """Gather each table's main comparison before averaging any results."""
    support = saved("support.matrix.tsv")
    matches = {t: saved(f"match.{t}.tsv") for t in TABLES}
    endings = {t: saved(f"end.{t}.tsv") for t in TABLES}
    for key in keys():
        terms: Scores = {}
        offers: Scores = {}
        for name in TABLES:
            left, right = score(
                matches[name].pop(key.n),
                endings[name].pop(key.n) if key.offer else {},
                key,
            )
            if name == "matrix":
                terms.update(left)
                offers.update(right)
            else:
                terms[name] = left["signed"]
                if key.offer:
                    for column in ("match", "own", "sum"):
                        offers[name + "_" + column] = right[column]
        yield Result(key, support.pop(key.n), terms, offers)
    if support or any(matches.values()) or any(endings.values()):
        raise ValueError("Unexpected predictions or coverage counts")
