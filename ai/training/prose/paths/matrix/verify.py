"""Recompute arbitrary signed displacements from raw pilot rows."""

from __future__ import annotations

from collections import Counter
from itertools import combinations_with_replacement, product
from typing import TYPE_CHECKING

from ai.training.prose.paths.finite import rights
from ai.training.prose.paths.matrix.measure import Decision, decisions, read
from ai.training.prose.paths.sample import MISSING, claims, committed, numbers, visible
from ai.training.prose.paths.verify import Direct

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.paths.matrix.measure import Opening
    from ai.training.prose.paths.sample import Claim, Words


def binary_cases() -> Counter[tuple[bool, bool, bool]]:
    """Verify projection, availability and the adjacency equivalence."""
    words = ["".join(z) for n in range(1, 4) for z in product("ab", repeat=n)]
    counts: Counter[tuple[bool, bool, bool]] = Counter()
    for rows in combinations_with_replacement(words, 3):
        literal = set(rights(rows))
        matrix = {
            (a, b, i - j)
            for row in rows
            for i, a in enumerate(row)
            for j, b in enumerate(row)
        }
        pairs = {
            s
            for s in words
            if all(
                (a, b, i - j) in matrix
                for i, a in enumerate(s)
                for j, b in enumerate(s)
            )
        }
        for q, r in product(words, repeat=2):
            w, g = (
                max((i for i in range(1, len(q) + 1) if q[-i:] in allowed), default=0)
                for allowed in (literal, pairs)
            )
            if not w:
                continue
            final = q + r
            after = max(
                (i for i in range(1, len(final) + 1) if final[-i:] in pairs), default=0
            )
            site = q[-w:] + r in literal
            fixed = q[-w:] + r in pairs
            full = q[-g:] + r in pairs
            if g < w or after > g + len(r) or (site and not fixed):
                raise ValueError("Projection or witness failure")
            if (
                fixed != (after >= w + len(r))
                or full != (after == g + len(r))
                or ((final[-2:] in literal) != (after >= 2))
            ):
                raise ValueError("Invalid matrix criterion")
            counts[(site, fixed, full)] += 1
    return counts


class Raw:
    """Scan the occurrence of one fixed Mass and read the signed column."""

    def __init__(self, base: Path) -> None:
        """Use direct pilot lists, independent of the shared posting index."""
        self.source = Direct(base)
        starts = numbers(base / "links" / "index" / "starts")
        self.rows = [-1] * len(self.source.text)
        for i in range(len(starts) - 1):
            for p in range(starts[i], starts[i + 1] - 1):
                self.rows[p] = i
        self.cache: dict[tuple[int, int], set[int]] = {}
        self.present: dict[tuple[int, int, int], bool] = {}

    def has(self, right: int, left: int, offset: int) -> bool:
        """Check a negative offset from all sites of the later spelling."""
        key = right, left, offset
        if key not in self.present:
            text = self.source.text
            self.present[key] = any(
                p >= offset
                and text[p - offset] == left
                and self.rows[p - offset] == self.rows[p]
                for p in self.source.sites[right]
            )
        return self.present[key]

    def column(self, mass: int, distance: int) -> set[int]:
        """Require both positions in a single row."""
        key = mass, distance
        if key not in self.cache:
            text = self.source.text
            values = set()
            for p in self.source.sites[mass]:
                q = p + distance
                if 0 <= q < len(text) and self.rows[q] == self.rows[p]:
                    values.add(text[q])
            self.cache[key] = values
        return self.cache[key]

    def width(self, s: Words) -> int:
        """Add prior positions to all later ones until an offset is missing."""
        for i in range(len(s) - 1, -1, -1):
            if not self.source.sites[s[i]] or any(
                not self.has(s[j], s[i], j - i) for j in range(i + 1, len(s))
            ):
                return len(s) - 1 - i
        return len(s)

    def force(self, i: int, q: Words) -> Decision:
        """Find the last nonempty column intersection growing backwards."""
        width = self.width(q)
        pool: set[int] = set()
        for d in range(1, width + 1):
            choices = self.column(q[-d], d)
            remaining = pool & choices if d > 1 else choices
            if not remaining:
                return Decision(
                    i,
                    width,
                    d - 1,
                    min(len(pool), 2),
                    next(iter(pool)) if len(pool) == 1 else MISSING,
                )
            pool = remaining
        return Decision(
            i,
            width,
            width,
            min(len(pool), 2),
            next(iter(pool)) if len(pool) == 1 else MISSING,
        )

    def alternatives(self, s: Words, h: int) -> int:
        """Intersect entire sets independently at each open position."""
        total = 0
        for slot in range(len(s) - h, len(s)):
            possible = set.intersection(
                *(self.column(a, slot - i) for i, a in enumerate(s) if i != slot)
            )
            possible.remove(s[slot])
            total += len(possible)
        return min(total, 8)

    def check(self, item: Opening, claim: Claim, q: Words, real: Words) -> None:
        """Check widths, choices at first admission and exact substitutions."""
        if self.width(q) != item.matrix:
            raise ValueError("Opening width differs")
        generated = tuple(committed(trace) for trace in claim.trace)
        for j, (a, r) in enumerate(
            zip(item.answers, (real[:1], real, *generated), strict=True)
        ):
            h = 1 if not j else 6
            if len(r) < h or 0 in r or MISSING in r:
                if a.matrix != MISSING:
                    raise ValueError("Unexpected answer")
                continue
            if self.width(q + r) != a.matrix:
                raise ValueError("Final width differs")
            if j >= 2 or a.matrix <= h:
                continue
            start = q[-(a.matrix - h) :]
            options = (
                (*claim.whole, *generated)
                if j
                else tuple((x,) for x in claim.next_word)
            )
            offers = {x for x in options if x != r and 0 not in x and MISSING not in x}
            admitted = sum(self.width(start + x) == a.matrix for x in offers)
            if a.offered != len(offers) or a.admitted != admitted:
                raise ValueError("Alternative count differs")
            if a.changes != MISSING and a.changes != self.alternatives(start + r, h):
                raise ValueError("Substitution count differs")
        if len(self.cache) > 150:
            self.cache.clear()


def audit(base: Path, out: Path) -> int:
    """Check fixed pilot openings and include cases with full intersections."""
    raw = Raw(base)
    forced = {d.number: d for d in decisions(out / "forced")}
    starts, text = (
        numbers(base / "prose" / "dev" / name) for name in ("starts", "text")
    )
    row = checked = 0
    groups: Counter[tuple[int, bool]] = Counter()
    for item, claim in zip(read(out / "matrix"), claims(out / "claims"), strict=True):
        if item.number != claim.i:
            raise ValueError("Claim order changed")
        keep = item.number % 5003 == 0
        for j, a in enumerate(item.answers[:2]):
            key = j, bool(a.changes)
            if a.changes != MISSING and groups[key] < 3:
                groups[key] += 1
                keep = True
        if not keep:
            continue
        row, p = visible(starts, claim, row)
        q = tuple(text[starts[row] : p + 1])
        real = tuple(text[p + 1 : min(starts[row + 1] - 1, p + 7)])
        raw.check(item, claim, q, real)
        if item.number in forced and raw.force(item.number, q) != forced[item.number]:
            raise ValueError("Forced candidate differs")
        checked += 1
    return checked


if __name__ == "__main__":
    print(binary_cases())
