"""Recognize a possible insertion while reading unscreened paragraph text."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.prefix.index import HERE
from ai.training.completion.index import Index
from ai.training.discover_movements.discovery import observe
from ai.training.discover_movements.mine import DATA
from ai.training.discover_movements.write import Writer, majority

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.discover_movements.mine import Aligned, Words

type Open = tuple[str, Words]
type Follow = dict[Open, Counter[Words]]


class Evidence(NamedTuple):
    """The potential earlier origin, the new role and the missing position."""

    origins: dict[str, str]
    first: set[Words]
    second: dict[Words, Counter[str]]

    @classmethod
    def build(cls) -> Evidence:
        """Keep only the most specific repeated origin from movement discovery."""
        moves, rows = observe()
        items = rows["insert"]
        learner = Writer(moves["insert"].rule, items)
        if learner.order[0] != 1 or learner.rule.after != (1, 3, 0, 2, 4):
            raise ValueError("The discovered order changed")
        return observed(items)


def verbal(words: Words) -> bool:
    """Keep Collections in which every Mass begins with a letter."""
    return all(w[0].isalpha() for w in words)


def observed(rows: Iterable[Aligned]) -> Evidence:
    """Extract the words only from the learned geometry."""
    tally: dict[str, Counter[str]] = defaultdict(Counter)
    first = set()
    second: dict[Words, Counter[str]] = defaultdict(Counter)
    for sample in rows:
        a, b, c, _ = sample.pieces
        token = sample.order.add
        tally[a[-1]][token] += 1
        if verbal(b):
            first.add(b)
        if verbal(c):
            second[c][token] += 1
    origins = {
        k: majority(counts)
        for k, counts in tally.items()
        if k[0].isalpha() and len(counts) == 1 and counts.total() >= 2
    }
    return Evidence(origins, first, dict(second))


class Tree:
    """A forward index of just the absolute spellings used in the movement."""

    def __init__(self) -> None:
        """Allocate an empty collection of paths."""
        self.nodes: dict[int, Tree] = {}
        self.word: Words = ()

    @classmethod
    def build(cls, idx: Index, words: Iterable[Words]) -> Tree:
        """Require literal Masses in the given order, through the whole interval."""
        root = cls()
        for w in words:
            node = root
            for code in idx.encode(w):
                node = node.nodes.setdefault(code, cls())
            node.word = w
        return root

    def read(self, text: memoryview[int], at: int) -> Iterator[Words]:
        """Yield each end as soon as reached, including those inside a longer match."""
        node = self
        while at < len(text):
            code = text[at]
            if not code or code not in node.nodes:
                break
            node = node.nodes[code]
            if node.word:
                yield node.word
            at += 1


class Positions:
    """Observe ordered suffixes of every paragraph opening of a book."""

    def __init__(self, index: Index, learned: Evidence) -> None:
        """Make the same probes in each source."""
        self.index = index
        self.learned = learned
        self.before = Tree.build(index, learned.first)
        self.after = Tree.build(index, learned.second)

    def starts(self, minimum: int = 0) -> Iterator[tuple[str, int]]:
        """Look everywhere in the requested range for a qualifying earlier word."""
        for a in sorted(self.learned.origins):
            for i in self.index.witnesses(self.index.encode([a]), 1):
                if i >= minimum:
                    yield a, i

    def passages(self) -> tuple[Follow, dict[Open, Counter[str]]]:
        """Count both orders before examining the remaining books."""
        former: Follow = defaultdict(Counter)
        direct: dict[Open, Counter[str]] = defaultdict(Counter)
        text = self.index.text
        for a, i in self.starts():
            for b in self.before.read(text, i + 1):
                for c in self.after.read(text, i + 1 + len(b)):
                    former[(a, c)][b] += 1
            for c in self.after.read(text, i + 1):
                following = self.index.words[text[i + 1 + len(c)]]
                direct[(a, c)][following] += 1
        return dict(former), dict(direct)

    def visible(self, minimum: int) -> dict[int, Open]:
        """Keep the longest recognized ending visible at each potential cut."""
        idx = self.index
        tests: dict[int, Open] = {}
        for a in sorted(self.learned.origins):
            for c in self.learned.second:
                if len(c) < 2:
                    continue
                prompt = idx.encode([a, *c])
                match = (a, c)
                for pos in idx.witnesses(prompt[:3], 3):
                    if pos - 2 < minimum:
                        continue
                    cut = pos + len(c) - 2
                    if cut >= len(idx.text) or (
                        len(c) > 2 and list(idx.text[pos + 1 : cut + 1]) != prompt[3:]
                    ):
                        continue
                    if cut not in tests or len(c) > len(tests[cut][1]):
                        tests[cut] = match
        return tests


if __name__ == "__main__":
    language = Evidence.build()
    print(
        "origins",
        len(language.origins),
        "B",
        len(language.first),
        "C",
        len(language.second),
    )
    first_orders, first_seen = Positions(Index(DATA / "index"), language).passages()
    earlier, seen = Positions(Index(HERE), language).passages()
    for label, records in (
        ("T_ac", first_seen),
        ("T_abc", first_orders),
        ("B_ac", seen),
        ("B_abc", earlier),
    ):
        print(label, len(records), sum(m.total() for m in records.values()))
    for length in (1, 2):
        buckets: dict[tuple[bool, bool, bool], Counter[str]] = defaultdict(Counter)
        for key, t in seen.items():
            a, c = key
            x = language.origins[a]
            if min(len(c), 2) != length:
                continue
            status = (key in first_seen, language.second[c][x] > 0, key in first_orders)
            counts = buckets[status]
            counts["keys"] += 1
            counts["book"] += t.total()
            counts["correct"] += t[x]
            counts["majority"] += majority(t) == x
        for tag, bucket in sorted(buckets.items()):
            print(length, tag, dict(bucket))
