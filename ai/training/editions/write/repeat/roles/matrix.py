"""Change origins from paired occurrences to local positions and down to letters."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from itertools import pairwise
from typing import TYPE_CHECKING, NamedTuple

from ai.training.editions.write.reverse.local import START
from ai.training.editions.write.run import END, WIDE

if TYPE_CHECKING:
    from ai.training.editions.write.run import Seq

type Index = dict[str, Counter[str]]
type Partners = dict[str, Index]
type Local = dict[tuple[str, str, str], Counter[str]]
type Forms = dict[tuple[str, str], Index]


def leader(c: Counter[str]) -> str:
    """Read a sole winner with two or more observations."""
    best = c.most_common(2)
    if not best or best[0][1] < 2 or (len(best) == 2 and best[0][1] == best[1][1]):
        return ""
    return best[0][0]


def lexical(w: str) -> bool:
    """Use Masses beginning with letters or numbers in the word table."""
    return w[0].isalnum()


class Place(NamedTuple):
    """The second source word, its earlier rendering and two local neighbors."""

    x: str
    earlier: str
    left: str
    right: str


class Pointers(NamedTuple):
    """A proposed word and the number of immediate origins supporting the decision."""

    word: str
    depth: int
    count: int
    sites: int


@dataclass
class Matrix:
    """Count first Masses at aligned starts, including starts of larger Collections."""

    partners: Partners = field(default_factory=dict)
    local: Local = field(default_factory=lambda: defaultdict(Counter))
    forms: Forms = field(default_factory=dict)

    def align(
        self, a: Seq, b: Seq, cuts: list[tuple[int, int]], wanted: set[str]
    ) -> None:
        """Read the first and second occurrences even when an interval skips a site."""
        if cuts[0] != (0, 0) or cuts[-1] != (len(a), len(b)):
            raise ValueError("Missing aligned endpoints")
        sites = {
            i: j for (i, j), (u, v) in pairwise(cuts) if u - i <= WIDE and v - j <= WIDE
        }
        first: dict[str, tuple[int, str]] = {}
        for i, x in enumerate(a[:-1]):
            if x not in wanted:
                continue
            j = sites.get(i)
            y = ""
            if j is not None and lexical(b[j]):
                y = b[j]
                left = b[j - 1] if j else START
                right = a[i + 1]
                for u, v in ((left, right), (left, ""), ("", right)):
                    self.local[(x, u, v)][y] += 1
                if lexical(right) and lexical(b[j + 1]):
                    table = self.forms.setdefault((x, y), {})
                    table.setdefault(right, Counter())[b[j + 1]] += 1
            if x not in first:
                first[x] = (i, y)
                continue
            k, z = first[x]
            if z and y and i - k >= 3:
                table = self.partners.setdefault(x, {})
                table.setdefault(z, Counter())[y] += 1
                if z != y:
                    table.setdefault(y, Counter())[z] += 1
            first[x] = (-1, "")

    def other(self, x: str, y: str) -> str:
        """Require two distinct forms to point to one another at repeated positions."""
        table = self.partners.get(x, {})

        def alternate(z: str) -> str:
            c = table.get(z, Counter()).copy()
            c.pop(z, None)
            return leader(c)

        other = alternate(y)
        if other and alternate(other) == y:
            return other
        return ""

    def pointer(self, p: Place, side: str = "both") -> Pointers:
        """Pool immediate left and right columns when their joint observation is sparse."""
        x, y, before, after = p
        z = self.other(x, y)
        if not z:
            return Pointers("", 0, 0, 0)

        def read(left: str, right: str) -> Counter[str]:
            c = self.local.get((x, left, right), Counter())
            return Counter({y: c[y], z: c[z]})

        a, b = read(before, ""), read("", after)
        joint = read(before, after)
        options = {
            "both": [(2, joint), (1, a + b - joint)],
            "left": [(1, a)],
            "right": [(1, b)],
        }
        for depth, c in options[side]:
            if choice := leader(c):
                return Pointers(choice, depth, c[choice], c.total())
        return Pointers(y, 0, 0, 0)

    def spellings(self, x: str, z: str, w: str) -> Spelling:
        """Read positions after X and its candidate Z, then change the origin to End."""
        data = self.forms.get((x, z), {})
        exact = data.get(w, Counter())
        aligned = Counter({d: n for d, n in exact.items() if common(w, d)})
        direct = leader(aligned)
        analog = analogies(w, data)
        return Spelling(
            leader(exact), direct, analog, analogies(w, data, depth=0).result
        )


def common(w: str, d: str) -> bool:
    """Choose a tentative letter alignment at a shared initial Collection."""
    return d == w or (len(w) >= 2 and w[:2] == d[:2])


class EndChange(NamedTuple):
    """The part after the longest shared beginning on each side."""

    left: str
    right: str

    @classmethod
    def observe(cls, w: str, d: str) -> EndChange:
        """Align at the first Mass of a word until the two sides diverge."""
        j = 0
        while j < min(len(w), len(d)) and w[j] == d[j]:
            j += 1
        return cls(w[j:], d[j:])

    def apply(self, w: str) -> str:
        """Cover the required ending at its observed offset from End."""
        i = len(w) - len(self.left)
        if not w.endswith(self.left) or i < 2:
            return ""
        return w[:i] + self.right


class Extension(NamedTuple):
    """A proposed rendering with witnesses from different source spellings."""

    result: str
    depth: int
    hits: int
    sites: int
    first: str
    second: str


class Spelling(NamedTuple):
    """Readings of the next Mass after a chosen origin."""

    unfiltered: str
    direct: str
    analog: Extension
    pooled: str


def analogies(w: str, data: Index, *, depth: int = WIDE) -> Extension:
    """Vote from other distinct Masses relative to the end of this word."""
    empty = Extension("", 0, 0, 0, "", "")
    if not w.isalpha() or len(w) < 2:
        return empty
    by_depth: list[list[tuple[str, str]]] = [[] for _ in range(depth + 1)]
    for s, forms in data.items():
        if w == s or len(s) < 2 or not s.isalpha():
            continue
        seen = {d for d in forms if common(s, d) and d.isalpha()}
        if len(seen) != 1:
            continue
        d = next(iter(seen))
        out = EndChange.observe(s, d).apply(w)
        if not out:
            continue
        j = 0
        while j < min(depth, len(w), len(s)) and w[-1 - j] == s[-1 - j]:
            j += 1
        by_depth[j].append((s, out))
    c: Counter[str] = Counter()
    witnesses: dict[str, list[str]] = defaultdict(list)
    for j in range(depth, -1, -1):
        for s, out in by_depth[j]:
            c[out] += 1
            witnesses[out].append(s)
        if winner := leader(c):
            u, v = witnesses[winner][:2]
            return Extension(winner, j, c[winner], c.total(), u, v)
    return empty


def observations(line: str) -> list[tuple[int, int]]:
    """Read the indexed cuts of the original paired passage."""
    v = list(map(int, line.split()))
    return list(zip(v[::2], v[1::2], strict=True))


def train(data: str, positions: str, wanted: set[str]) -> Matrix:
    """Keep the passage order identical to that of the cut table."""
    matrix = Matrix()
    for raw, line in zip(data.splitlines(), positions.splitlines(), strict=True):
        a, b = raw.split("\t")
        matrix.align((*a.split(), END), (*b.split(), END), observations(line), wanted)
    return matrix
