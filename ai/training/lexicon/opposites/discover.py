"""Discover an initial letter addition and the positions its pairs often share."""

from __future__ import annotations

from collections import Counter, defaultdict
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.tables import PG
from ai.training.lexicon.opposites.screen import OUT

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

    from ai.training.lexicon.opposites.inventory import Pair

INTERVAL = Struct("=12I")
type Form = tuple[str, str]
type Forms = dict[int, list[Form]]


class Anchor(NamedTuple):
    """A short Collection before the first word, and the entire gap."""

    left: tuple[int, ...]
    gap: tuple[int, ...]

    def display(self, words: Sequence[str]) -> str:
        """Fill only fixed positions."""
        return " ".join(
            [
                *(words[i] or "<" for i in self.left),
                "X",
                *(words[i] for i in self.gap),
                "Y",
            ]
        )


class Witness(NamedTuple):
    """One occurrence in the books, in observed order."""

    tag: int
    book: int
    position: int
    previous: int
    before: int
    following: int
    after: int
    a: int
    b: int
    c: int
    d: int
    e: int

    @property
    def number(self) -> int:
        """Use the same identifier for both orders."""
        return self.tag >> 4

    @property
    def gap(self) -> tuple[int, ...]:
        """Keep all of the positions between endpoints."""
        return (self.a, self.b, self.c, self.d, self.e)[: (self.tag & 7) - 1]

    def anchors(self, words: Sequence[str]) -> Iterator[Anchor]:
        """Permit zero, one or two earlier positions up to and including Start."""
        middle = self.gap
        if not any(words[i].isalpha() for i in middle):
            return
        yield Anchor((), middle)
        yield Anchor((self.previous,), middle)
        if self.previous:
            yield Anchor((self.before, self.previous), middle)


def pair_ids(words: Sequence[str]) -> dict[Pair, int]:
    """Map both inventories to the IDs recorded by the counter."""
    answer = {}
    with (OUT / "pairs").open() as f:
        for i, line in enumerate(f, 1):
            a, b = map(int, line.split())
            answer[(words[a], words[b])] = i
    return answer


def inventory(ids: dict[Pair, int]) -> Forms:
    """Remove all the Tatoeba slotmates from marker discovery, including direct additions."""
    forms: Forms = defaultdict(list)
    with (OUT / "letters").open() as f:
        for line in f:
            x, y, side, addition = line.split()
            a, b = sorted([x, y])
            forms[ids[(a, b)]].append((side, addition))
    before = len(forms)
    with (OUT / "slots").open() as f, (OUT / "occupants").open("w") as out:
        for line in f:
            x, y, n, k = line.split()
            i = ids[(x, y)]
            forms.pop(i, None)
            print(i, x, y, n, k, file=out)
    print(before - len(forms), "letter pairs set aside")
    return forms


def separate(forms: Forms, count: int) -> None:
    """Keep a small copy of the discovery occurrences."""
    keep = bytearray(count + 1)
    for i in forms:
        keep[i] = 1
    with (OUT / "intervals").open("rb") as f, (OUT / "discovery").open("wb") as out:
        while buf := f.read(65536 * INTERVAL.size):
            if len(buf) % INTERVAL.size:
                raise ValueError("Truncated interval")
            data = memoryview(buf)
            for j, tag in enumerate(data.cast("I")[::12]):
                if keep[tag >> 4]:
                    out.write(data[j * INTERVAL.size : (j + 1) * INTERVAL.size])


def records() -> Iterator[Witness]:
    """Read actual intervals with their book and token addresses."""
    with (OUT / "discovery").open("rb") as f:
        while buf := f.read(65536 * INTERVAL.size):
            for values in INTERVAL.iter_unpack(buf):
                yield Witness(*values)


def additions(forms: Forms, words: Sequence[str]) -> tuple[Form, Form, Form]:
    """Count distinct pairs with a single alphabetic word in the middle."""
    found = {w.number for w in records() if w.tag & 7 == 2 and words[w.a].isalpha()}
    eligible = Counter(form for p in forms.values() for form in p)
    observed = Counter(form for i in found for form in forms[i])
    order = sorted(observed, key=lambda k: (-observed[k], k))
    with (OUT / "additions").open("w") as f:
        for k in order:
            print(*k, observed[k], eligible[k], file=f)
    a, b = [k for k in order if k[0] == "initial"][:2]
    c = next(k for k in order if k[0] == "final")
    return a, b, c


def markers(forms: Forms, words: Sequence[str], seeds: tuple[Form, Form, Form]) -> None:
    """Count shared positions of the three largest groups and all eligible pairs."""
    groups = [{i for i, a in forms.items() if k in a} for k in seeds]
    candidates = set().union(*groups)
    # Count a spelling pair once per anchor. Keep only anchors with support.
    seen: list[dict[Anchor, set[int]]] = [defaultdict(set) for _ in groups]
    books: list[dict[Anchor, set[int]]] = [defaultdict(set) for _ in groups]
    for w in records():
        if w.number in candidates:
            for i, group in enumerate(groups):
                if w.number in group:
                    for key in w.anchors(words):
                        seen[i][key].add(w.number)
                        books[i][key].add(w.book)
    active: dict[Anchor, set[int]] = {
        key: set() for group in seen for key, s in group.items() if len(s) >= 3
    }
    for w in records():
        for key in w.anchors(words):
            if key in active:
                active[key].add(w.number)
    print("marker inventory", len(active))
    with (OUT / "signs").open("w") as f:
        for s, group in zip(seeds, groups, strict=True):
            print(
                *s,
                len(group),
                len({i for a in active.values() for i in group.intersection(a)}),
            )
            print(*s, *sorted(group), file=f)
    with (OUT / "book_support").open("w") as f:
        for i, key in enumerate(sorted(active), 1):
            print(i, *(len(table.get(key, ())) for table in books), file=f)
    with (OUT / "anchors").open("w") as f:
        for i, key in enumerate(sorted(active), 1):
            print(
                i,
                *(len(table.get(key, ())) for table in seen),
                len(active[key]),
                len(key.left),
                *key.left,
                *key.gap,
                file=f,
            )


def run() -> None:
    """Find the spelling exchange signs and measure their positions in the books."""
    words = (PG / "index" / "words").read_text().splitlines()
    ids = pair_ids(words)
    forms = inventory(ids)
    separate(forms, len(ids))
    seeds = additions(forms, words)
    markers(forms, words, seeds)


if __name__ == "__main__":
    run()
