"""Let the learned opening also move a cut or remove one inside a Collection."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, NamedTuple

from ai.training.movement_letters.motions import WORK, Inventory

if TYPE_CHECKING:
    from collections import Counter

    from ai.training.movement_letters.cuts import Cuts
    from ai.training.questions.panel import Words

REVISED = {
    "no_tail": "no_tail",
    "prior": "prior",
    "across": "extend",
    "nested": "extend",
    "positions": "frequent",
}


class Revise(NamedTuple):
    """Known openings, possible followers and evidence for their divisions."""

    roles: Inventory
    join: frozenset[str]
    after: dict[str, int]
    inner: dict[str, Words]

    @classmethod
    def choose(
        cls,
        roles: Inventory,
        counts: Counter[str],
        support: Counter[str],
    ) -> Revise:
        """Record possible nested openings and any repeated second positions."""
        join = frozenset(w for w in roles.openings | roles.heads if counts[w])
        after = {x: k for x, k in support.items() if len(x) >= 3 and k >= 2}
        inner: dict[str, Words] = {}
        for word in roles.openings:
            options = []
            for a in roles.openings:
                for b in roles.openings:
                    if not word.startswith(a) or not word.endswith(b):
                        continue
                    middle = word[len(a) : -len(b)]
                    if counts[middle]:
                        options.append((-counts[middle], (a, middle, b)))
            if options:
                inner[word] = min(options)[1]
        return cls(roles, join, after, inner)

    def save(self, name: str) -> None:
        """Persist just the observations needed to apply the revision."""
        data = [
            sorted(self.roles.openings),
            sorted(self.roles.heads),
            sorted(self.join),
            self.after,
            self.inner,
        ]
        (WORK / f"{name}.json").write_text(
            json.dumps(data, sort_keys=True) + "\n", encoding="ascii"
        )

    @classmethod
    def load(cls, name: str) -> Revise:
        """Recover the same decisions on a new spelling."""
        a, h, join, after, inner = json.loads(
            (WORK / f"{name}.json").read_text(encoding="ascii")
        )
        return cls(
            Inventory(frozenset(a), frozenset(h)),
            frozenset(join),
            after,
            {k: tuple(v) for k, v in inner.items()},
        )

    def opening(self, row: Words, edits: Cuts) -> Words:
        """Reconsider a boundary in the first two units when no split succeeded."""
        first = row[0]
        if i := edits.get(first):
            return (first[:i], first[i:], *row[1:])
        if len(row) == 1 or self.roles.accepts(first, row[1]):
            return row
        text = first + row[1]
        if text in self.join:
            return (text, *row[2:])
        options: list[tuple[bool, int, int]] = []
        for j in range(1, len(text)):
            x, y = text[:j], text[j:]
            direct = self.roles.accepts(x, y)
            if direct or (x in self.roles.openings and y in self.after):
                options.append((direct, self.after.get(y, 0), -j))
        if options:
            j = -max(options)[2]
            if j != len(first) and first not in self.roles.openings:
                return (text[:j], text[j:], *row[2:])
        return row

    def change(self, row: Words, edits: Cuts, *, nested: bool) -> Words:
        """Treat the position after a mover as another possible opening."""
        new = self.opening(row, edits)
        if not nested:
            return new
        index = int(len(new) >= 2 and new[0] in self.roles.heads)
        if index:
            new = (new[0], *self.opening(new[1:], edits))
        core = self.inner.get(new[index])
        if core:
            return (*new[:index], *core, *new[index + 1 :])
        return new
