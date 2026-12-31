"""Revisit a letter division when the two pieces have exchanged positions."""

from __future__ import annotations

from collections import Counter
from itertools import pairwise
from typing import TYPE_CHECKING, NamedTuple

from ai.training.movement_letters.motions import WORK, Inventory, signs, unique
from ai.training.movement_letters.revise import REVISED, Revise
from ai.training.wordspaces.stream import OUTPUT

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.questions.panel import Words

UNITS = OUTPUT / "tatoeba"
type Cuts = dict[str, int]
BASIC = ("inferred", "given", "mirror", "four")
FIRST = ("seen", "turn", "extend", "frequent", "close", "shift")
METHODS = (*BASIC, *FIRST, "anywhere", *REVISED)


def units(split: str, *, given: bool = False) -> Iterator[Words]:
    """Take words from the original file only in the separate reference runs."""
    suffix = "orig" if given else "txt"
    with (UNITS / f"{split}.{suffix}").open(encoding="ascii") as data:
        for line in data:
            yield tuple(line.lower().split())


class Columns(NamedTuple):
    """Positions of the inferred units at Start or beside one another."""

    occurrences: Counter[str]
    following: Counter[tuple[str, str]]
    initial: set[tuple[str, str]]
    starts: dict[str, Counter[str]]

    @classmethod
    def observe(cls) -> Columns:
        """Count only adjacencies which could reveal a cut inside a known unit."""
        occurrences: Counter[str] = Counter()
        initial: set[tuple[str, str]] = set()
        starts: dict[str, Counter[str]] = {".": Counter(), "?": Counter()}
        for row, mark in zip(units("train"), signs("train"), strict=True):
            occurrences.update(row)
            if len(row) >= 2:
                initial.add((row[0], row[1]))
            if row and mark:
                starts[mark][row[0]] += 1
        following: Counter[tuple[str, str]] = Counter()
        for row in units("train"):
            for x, y in pairwise(row):
                if x + y in occurrences:
                    following[(x, y)] += 1
        return cls(occurrences, following, initial, starts)

    def most(self, mark: str, n: int) -> frozenset[str]:
        """Replace a role with the same number of frequent first inferred units."""
        counts = self.starts[mark]
        ordered = sorted(counts, key=lambda k: (-counts[k], k))
        return frozenset(ordered[:n])

    def after(self, wanted: frozenset[str] | None) -> Counter[str]:
        """Count distinct first Masses observed before each second Mass."""
        return Counter(b for a, b in self.initial if wanted is None or a in wanted)


def divide(
    book: Columns,
    roles: Inventory,
    *,
    extend: bool = True,
    pairs: set[tuple[str, str]] | None = None,
    unrestricted: bool = False,
) -> Cuts:
    """Prefer a reversal, then permit a second Mass from other aligned openings."""
    support = book.after(None if unrestricted else roles.openings)
    mapping: Cuts = {}
    for x, count in book.occurrences.items():
        options: list[tuple[bool, int, int, int]] = []
        for i in range(1, len(x)):
            a, b = x[:i], x[i:]
            primary = roles.accepts(a, b)
            if pairs is not None:
                primary = primary and ((a, b) in pairs or (b, a) in pairs)
            if unrestricted:
                primary = False
            alternative = (
                extend
                and (unrestricted or a in roles.openings)
                and len(b) >= 3
                and book.occurrences[b] >= count
                and support[b] >= 2
                and book.following[(a, b)] > 0
            )
            if primary or alternative:
                options.append((primary, book.following[(a, b)], support[b], -i))
        if options:
            mapping[x] = -max(options)[-1]
    return mapping


def choices(book: Columns, pairs: Counter[tuple[str, str]]) -> dict[str, Cuts]:
    """Fix each comparison from the same unspaced training rows."""
    roles = Inventory.shared(pairs)
    common = Inventory(
        book.most(".", len(roles.openings)), book.most("?", len(roles.heads))
    )
    changed = divide(book, roles)
    turn = divide(book, roles, extend=False)
    return {
        "seen": divide(book, roles, extend=False, pairs=set(pairs)),
        "turn": turn,
        "anywhere": turn,
        "extend": changed,
        "frequent": divide(book, common),
        "close": divide(book, roles, unrestricted=True),
        "shift": {x: i % (len(x) - 1) + 1 for x, i in changed.items()},
    }


def prepare() -> None:
    """Save complete sets of cut decisions for each procedure."""
    book = Columns.observe()
    pairs = Counter((r.opening, r.head) for r in unique())
    roles = Inventory.shared(pairs)
    print("Frequent openings", sorted(book.most(".", len(roles.openings))))
    print("Frequent initial question units", sorted(book.most("?", len(roles.heads))))
    common = Inventory(
        book.most(".", len(roles.openings)), book.most("?", len(roles.heads))
    )
    for key, groups in (("extend", roles), ("frequent", common)):
        revision = Revise.choose(groups, book.occurrences, book.after(groups.openings))
        print(key, "inner", revision.inner)
        revision.save(key)
    for name, edits in choices(book, pairs).items():
        print(name, len(edits), "spelling divisions")
        with (WORK / f"{name}.cuts").open("w", encoding="ascii") as out:
            for word, i in sorted(edits.items()):
                print(word, i, file=out)


class Rule(NamedTuple):
    """A fixed rule for dividing training rows and subsequent inputs."""

    name: str
    edits: Cuts
    revision: Revise | None = None

    @classmethod
    def load(cls, name: str) -> Rule:
        """Read a saved division with no access to test or development."""
        if name not in METHODS:
            raise ValueError(f"Unknown method {name}")
        if name in BASIC:
            return cls(name, {})
        base = REVISED.get(name, name)
        with (WORK / f"{base}.cuts").open(encoding="ascii") as data:
            cuts = {word: int(i) for word, i in map(str.split, data)}
        return cls(name, cuts, Revise.load(base) if name in REVISED else None)

    def apply(self, row: Words) -> Words:
        """Change divisions without adding, reordering or dropping letters."""
        if not row or self.name in {"inferred", "given"}:
            return row
        if self.revision is not None:
            return self.revision.change(row, self.edits, nested=self.name != "across")
        if self.name in {"mirror", "four"}:
            text = "".join(row)
            if self.name == "four":
                return tuple(text[i : i + 4] for i in range(0, len(text), 4))
            words = []
            offset = 0
            for w in reversed(row):
                words.append(text[offset : offset + len(w)])
                offset += len(w)
            return tuple(words)
        if self.name == "anywhere":
            result = []
            for w in row:
                i = self.edits.get(w)
                if i:
                    result.extend((w[:i], w[i:]))
                else:
                    result.append(w)
            return tuple(result)
        first = row[0]
        pos = self.edits.get(first)
        return (first[:pos], first[pos:], *row[1:]) if pos else row

    def rows(self, split: str) -> Iterator[Words]:
        """Take each row separately and retain the letter order."""
        for row in units(split, given=self.name == "given"):
            yield self.apply(row)


if __name__ == "__main__":
    prepare()
