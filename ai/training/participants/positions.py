"""Find spelling, endpoint and outside positions associated with an exchange."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from ai.training.participants.discover import read_orders
from ai.training.participants.extract import OUT, ROOT, intervals

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.participants.discover import Order
    from ai.training.participants.extract import Interval

type Triple = tuple[bytes, bytes, bytes]
type Flanks = tuple[bytes, bytes]
type Witness = tuple[int, Triple, int, Triple]
START, END = b"<S>", b"<E>"


def unordered(a: bytes, b: bytes) -> bytes:
    """Preserve both endpoint spellings but drop their order."""
    return a + b"\t" + b if a < b else b + b"\t" + a


def observations(path: Path) -> Iterator[tuple[int, Triple]]:
    """Read intervals without interpreting their character positions."""
    with path.open("rb") as stream:
        for line in stream:
            row, _, _, left, mid, right = line.rstrip(b"\n").split(b"\t")
            yield int(row), (left, mid, right)


def flanks(text: bytes, part: Interval) -> Flanks:
    """Return the two Masses just outside this Collection."""
    before = text[: part.start].split()
    after = text[part.stop :].split()
    return before[-1] if before else START, after[0] if after else END


@dataclass
class Edges:
    """Compare the same outside column before and after exchanging the ends."""

    short: Counter[bytes] = field(default_factory=Counter)
    long: Counter[bytes] = field(default_factory=Counter)
    same: Counter[bytes] = field(default_factory=Counter)

    def add(self, a: bytes, b: bytes) -> None:
        """Record each observed margin once per pair."""
        self.short[a] += 1
        self.long[b] += 1
        if a == b:
            self.same[a] += 1

    def both(self, word: bytes) -> bool:
        """Ask whether this particular Mass occurred in both arrangements."""
        return word in self.short and word in self.long


def examples(winner: Order) -> list[Witness]:
    """Recover the first pair of observations for each distinct exchange."""
    wanted: list[Witness] = []
    with (OUT / "wiki-joins.tsv").open("rb") as stream:
        for line in stream:
            first, second, sign, p, s, x, word, y = line.rstrip(b"\n").split(b"\t")
            if sign == b"-" and (p, s) == (winner.before, winner.after):
                wanted.append(
                    (int(first), (x, word, y), int(second), (y, winner.long(word), x))
                )
    return wanted


def margins(winner: Order) -> tuple[Edges, Edges]:
    """Compare the first witness in each direction for each distinct exchange."""
    wanted = examples(winner)
    indices = {i for i, _, _, _ in wanted} | {j for _, _, j, _ in wanted}
    observed: dict[tuple[int, Triple], Flanks] = {}
    docs: dict[int, bytes] = {}
    with (ROOT / "wiki/train.txt").open("rb") as rows:
        for i, text in enumerate(rows):
            if i in indices:
                for part in intervals(text):
                    triple = (part.left, part.inside, part.right)
                    observed.setdefault((i, triple), flanks(text, part))
    with (ROOT / "wiki/train.ids").open("rb") as names:
        docs = {n: name.strip() for n, name in enumerate(names) if n in indices}
    left, right = Edges(), Edges()
    for i, a, j, b in wanted:
        x, y = observed[(i, a)]
        u, v = observed[(j, b)]
        left.add(x, u)
        right.add(y, v)
    print(
        "Witnesses",
        len(wanted),
        "different paragraph",
        sum(i != j for i, _, j, _ in wanted),
        "different article",
        sum(docs[i] != docs[j] for i, _, j, _ in wanted),
    )
    return left, right


@dataclass
class Positions:
    """Keep only observed evidence from WikiText, before any transfer trial."""

    order: Order
    ending: bytes
    before: Edges
    after: Edges
    left: Counter[bytes] = field(default_factory=Counter)
    right: Counter[bytes] = field(default_factory=Counter)
    narrow: Counter[bytes] = field(default_factory=Counter)
    wide: Counter[bytes] = field(default_factory=Counter)
    pairs: set[bytes] = field(default_factory=set)

    def blocked(self, word: bytes, factor: int = 2) -> bool:
        """Reject moving an overwhelmingly left endpoint to the right."""
        return self.left[word] >= 2 and self.left[word] > self.right[word] * factor

    def group(self, word: bytes) -> str:
        """Separate literal evidence, independent positions and ending only."""
        if word in self.order.exchanged:
            return "linked"
        if word in self.narrow and word in self.wide:
            return "separate"
        if word.endswith(self.ending):
            return "letters"
        return "other"

    def origin(self, words: bytes) -> tuple[bool, bytes] | None:
        """Identify a short origin or the discovered expanded positions."""
        if b" " not in words:
            return False, words
        if words.startswith(self.order.before + b" ") and words.endswith(
            b" " + self.order.after
        ):
            mid = words[len(self.order.before) + 1 : -len(self.order.after) - 1]
            if mid and b" " not in mid:
                return True, mid
        return None

    def observe(self, triple: Triple) -> None:
        """Count endpoint roles even when the words between them do not match."""
        x, words, y = triple
        self.pairs.add(unordered(x, y))
        self.left[x] += 1
        self.right[y] += 1
        parsed = self.origin(words)
        if parsed is not None:
            wide, word = parsed
            (self.wide if wide else self.narrow)[word] += 1


def learn() -> Positions:
    """Use the most diverse exchange and the most frequent final two letters."""
    winner = read_orders(OUT / "wiki-joins.tsv")[0]
    if not winner.before or not winner.after:
        raise ValueError("The transfer trial expects evidence on both sides")
    ends = Counter(m[-2:] for m in winner.exchanged if len(m) >= 2)
    last = max(ends, key=lambda w: (ends[w], w))
    model = Positions(winner, last, *margins(winner))
    for _, triple in observations(OUT / "wiki-train.tsv"):
        model.observe(triple)
    return model


if __name__ == "__main__":
    p = learn()
    print(p.order.display(), p.ending, len(p.pairs), "unordered pairs")
    print(len(p.narrow), len(p.wide), "distinct middles")
    for label, words in (
        ("short", p.narrow),
        ("long", p.wide),
        ("both", p.narrow & p.wide),
        ("exchanged", p.order.exchanged),
    ):
        print(label, len(words), sum(w.endswith(p.ending) for w in words))
    for edge in p.before, p.after:
        print("Both", (edge.short & edge.long).most_common())
        print("Same", edge.same.most_common())
    print("First positions", p.left.most_common(12))
