"""Recompose a draft with selected changes and controls at identical numbers of changes."""

from __future__ import annotations

import hashlib
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.editions.write.reverse.drafts import Back, Draft, Stamp
    from ai.training.editions.write.run import Seq

type Form = tuple[int, int, int, int, int]
type SetOfCuts = frozenset[int]
MATCHED = (
    "share",
    "depth",
    "support",
    "hash",
    "alone_first",
    "draft_first",
    "left_first",
)


def words(x: Seq) -> Seq:
    """Exclude punctuation and the boundary tokens."""
    return tuple(w for w in x if w[0].isalnum())


def shape(s: Stamp, active: frozenset[str]) -> Form:
    """Constrain both lengths, lexical counts and new lexical occurrences."""
    a, b = words(s.x), words(s.y)
    return len(s.x), len(s.y), len(a), len(b), sum(w not in active for w in b)


def tie(row: int, i: int) -> bytes:
    """Order matching sites without using the result."""
    return hashlib.sha256(f"exchange|{row}|{i}".encode()).digest()


@dataclass(frozen=True)
class Plan:
    """Available changes and evidence, independent of the answer."""

    item: Draft
    back: tuple[Back, ...]
    forms: tuple[Form, ...]
    ties: tuple[bytes, ...]

    @classmethod
    def prepare(cls, row: int, item: Draft, back: tuple[Back, ...]) -> Plan:
        """Apply the same definitions of lexical and new to every writer."""
        active = frozenset(item.source)
        if len(item.changes) != len(back):
            raise ValueError("Missing reverse votes")
        return cls(
            item,
            back,
            tuple(shape(c, active) for c in item.changes),
            tuple(tie(row, c.i) for c in item.changes),
        )

    def select(self) -> dict[str, SetOfCuts]:
        """Project the evidence onto the original forward order."""
        methods = {"copy": frozenset[int](), "all": frozenset(range(len(self.back)))}
        for name, j in [("full", 0), ("draft", 1), ("left", 2), ("alone", 3)]:
            methods[name] = frozenset(i for i, b in enumerate(self.back) if b[j])
        methods.update(self.matched(methods["full"]))
        return methods

    def rank(self, i: int) -> dict[str, tuple[Fraction | int | bytes, ...]]:
        """Rank otherwise exchangeable sites by one criterion and a fixed tie break."""
        u = self.item.changes[i]
        t = self.ties[i]
        share = Fraction(u.n, u.sites)
        base = (share, u.n, u.depth, t)
        b = self.back[i]
        return {
            "share": base,
            "depth": (u.depth, share, u.n, t),
            "support": (u.n, share, u.depth, t),
            "hash": (t,),
            "alone_first": (b.alone, *base),
            "draft_first": (b.draft, *base),
            "left_first": (b.left, *base),
        }

    def matched(self, reference: SetOfCuts) -> dict[str, SetOfCuts]:
        """Keep as many of each form in this exact row as Full."""
        groups: dict[Form, list[int]] = defaultdict(list)
        for i, f in enumerate(self.forms):
            groups[f].append(i)
        selected = {name: set[int]() for name in MATCHED}
        for group in groups.values():
            quota = sum(i in reference for i in group)
            if quota == 0:
                continue
            if quota == len(group):
                for result in selected.values():
                    result.update(group)
                continue
            ranks = {i: self.rank(i) for i in group}
            for method, selection in selected.items():
                keys = {i: ranks[i][method] for i in group}
                issued = sorted(group, key=keys.__getitem__, reverse=True)
                selection.update(issued[:quota])
        return {name: frozenset(sel) for name, sel in selected.items()}

    def compose(self, keep: SetOfCuts) -> Seq:
        """Reassemble selected changes at their original cuts without revising others."""
        start = 0
        result = []
        for k in sorted(keep):
            step = self.item.changes[k]
            result.extend(self.item.source[start : step.i])
            result.extend(step.y)
            start = step.i + len(step.x)
        result.extend(self.item.source[start:])
        return tuple(result)

    def answers(self) -> Iterator[tuple[str, SetOfCuts, Seq]]:
        """Associate each selection with its complete rendering."""
        cache: dict[SetOfCuts, Seq] = {}
        for method, cuts in self.select().items():
            if cuts not in cache:
                cache[cuts] = self.compose(cuts)
            result = cache[cuts]
            if method == "all" and result != self.item.written:
                raise ValueError("Original cannot be reconstructed")
            yield method, cuts, result
