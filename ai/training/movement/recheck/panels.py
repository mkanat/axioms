"""Pair choices of direction within a sentence, then compare equivalent word pairs."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from hashlib import sha256
from typing import TYPE_CHECKING

from ai.training.movement.recheck.find import CASES, Case, Conditions
from ai.training.movement.recheck.read import TEMP, read
from ai.training.movement.run import OUT

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.movement.recheck.find import Change

LEDGER = TEMP / "ledger.tsv"
N = 210
BOTH = (True, True)
ARMS = ((False, False), (True, False), (False, True), BOTH)
type Group = tuple[Case, ...]


def digest(value: str) -> bytes:
    """Fix an order before any judgments and independent of the reading order."""
    return sha256(("choose/" + value).encode()).digest()


def source(item: Case) -> str:
    """Disallow repeated case-folded inputs across comparisons."""
    return " ".join(item.sentence).casefold()


@dataclass
class Used:
    """Give no book or moving spelling more than one comparison."""

    sentences: set[str]
    books: set[str] = field(default_factory=set)
    movers: set[str] = field(default_factory=set)

    def allows(self, row: Case) -> bool:
        """Filter complete sentences and books before selecting another occurrence."""
        return row.book not in self.books and source(row) not in self.sentences

    def accept(self, group: Group) -> None:
        """Reject accidental overlaps or duplicate observations."""
        movers = {c.change()[0] for c in group}
        if len(movers) != 1 or not movers.isdisjoint(self.movers):
            raise ValueError("Duplicate mover or mismatch")
        if not all(self.allows(c) for c in group):
            raise ValueError("Duplicate source")
        self.movers.update(movers)
        self.books.update(c.book for c in group)
        self.sentences.update(map(source, group))


def rows() -> Iterator[Case]:
    """Require no previous observed movement around any pivot."""
    with CASES.open(encoding="utf-8") as f:
        for line in f:
            item = Case.parse(line)
            if not item.moved:
                yield item


def directions(used: Used) -> list[Group]:
    """Compare the two possible directions at exactly the same occurrence."""
    choices = []
    previous = None
    for item in rows():
        if (
            previous
            and previous.direction > 0
            and item.direction < 0
            and (item.book, item.paragraph, item.start, item.at + 1)
            == (previous.book, previous.paragraph, previous.start, previous.at)
        ):
            if previous.sentence != item.sentence:
                raise ValueError("Mismatched sentences")
            if (item.arms() == BOTH) != (previous.arms() == BOTH):
                choices.append((previous, item))
        previous = item
    print(
        "Possible pairs",
        len(choices),
        "different movers",
        len({a.change()[0] for a, _ in choices}),
    )
    result: list[Group] = []
    for right, left in sorted(choices, key=lambda pair: digest(pair[0].key())):
        if right.change()[0] in used.movers or not used.allows(right):
            continue
        order = (right, left) if right.arms() == BOTH else (left, right)
        used.accept(order)
        result.append(order)
        if len(result) >= N:
            break
    return result


def distance(a: Case, b: Case) -> int:
    """Compare the signed observation counts on both edges by powers of two."""
    return abs(a.before.bit_length() - b.before.bit_length()) + abs(
        a.after.bit_length() - b.after.bit_length()
    )


def fit(groups: dict[Conditions, list[Case]], used: Used) -> Group:
    """Start in the smallest cell and prefer closer edge exposures in each other."""
    if set(groups) != set(ARMS):
        return ()
    order = sorted(ARMS, key=lambda k: len(groups[k]))
    for base in sorted(groups[order[0]], key=lambda c: digest(c.key())):
        if not used.allows(base):
            continue
        selected = {base.arms(): base}
        books = {base.book}
        sentences = {source(base)}
        for label in order[1:]:
            options = (
                c
                for c in groups[label]
                if c.book not in books and used.allows(c) and source(c) not in sentences
            )
            chosen = min(
                options,
                key=lambda c: (
                    distance(base, c),
                    abs(len(c.sentence) - len(base.sentence)),
                    digest(c.key()),
                ),
                default=None,
            )
            if chosen is None:
                break
            books.add(chosen.book)
            sentences.add(source(chosen))
            selected[label] = chosen
        if len(selected) == len(ARMS):
            return tuple(selected[k] for k in ARMS)
    return ()


def changes(used: Used) -> list[Group]:
    """Require the very same two words in the very same original order."""
    groups: dict[Change, dict[Conditions, list[Case]]] = defaultdict(
        lambda: defaultdict[(Conditions, list[Case])](list)
    )
    for item in rows():
        name = item.change()
        if name[0] not in used.movers and used.allows(item):
            groups[name][item.arms()].append(item)
    available = [k for k, v in groups.items() if len(v) == len(ARMS)]
    print(
        "All conditions",
        len(available),
        "different movers",
        len({a for a, _, _ in available}),
    )
    result: list[Group] = []
    for k in sorted(available, key=lambda x: digest("/".join(map(str, x)))):
        if k[0] in used.movers:
            continue
        group = fit(groups[k], used)
        if group:
            used.accept(group)
            result.append(group)
            if len(result) >= N:
                break
    return result


def groups() -> Iterator[Group]:
    """Read the selected observations, preserving comparison membership."""
    with LEDGER.open(encoding="utf-8") as f:
        prior = ""
        items: list[Case] = []
        for line in f:
            key, body = line.split("\t", 1)
            if key != prior:
                if items:
                    yield tuple(items)
                items = []
                prior = key
            items.append(Case.parse(body))
        if items:
            yield tuple(items)


def write() -> None:
    """Publish separate selection and display files under the ignored cache."""
    used = Used({e.before.casefold() for e in read(OUT / "test.tsv")})
    pairs = directions(used)
    fours = changes(used)
    print(
        len(pairs),
        "directions",
        len(fours),
        "quartets",
        len(used.books),
        "distinct books",
    )
    print("Paired comparisons", Counter((a.direction, b.arms()) for a, b in pairs))
    print("Quartet pivots", Counter(g[0].change()[1:] for g in fours))
    with (
        LEDGER.open("w", encoding="utf-8") as ledger,
        (TEMP / "contrast.tsv").open("w", encoding="utf-8") as output,
    ):
        for i, group in enumerate(pairs + fours):
            for item in group:
                ledger.write(f"{i}\t{item.line()}\n")
                e = item.display()
                output.write(f"{i}@{e.key}\t{e.before}\t{e.after}\n")
    if list(groups()) != pairs + fours:
        raise ValueError("Changed ledger")


if __name__ == "__main__":
    write()
