"""Match candidates on every original group and sign available to either."""

from __future__ import annotations

from bisect import bisect_right
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import batched, product, starmap
from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.compare import partner
from ai.training.bridges.frames import TATOEBA
from ai.training.bridges.further.checks import wider
from ai.training.bridges.further.discover import WORK, exclude
from ai.training.bridges.further.longer.rows import forbidden, observations
from ai.training.bridges.prefix.index import HERE
from ai.training.bridges.sets import read
from ai.training.bridges.tables import PG, Books
from ai.training.completion.index import Index

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator, Sequence

    from ai.training.bridges.sets import Link, Pair, Words

DIR = WORK / "joint"
MAINS = ("many", "two")
PANELS = (*MAINS, "many-strict", "two-strict")
type Names = tuple[str, str, str]
type Positions = dict[Link, int]
type Times = tuple[tuple[int, int], ...]


class Exchange(NamedTuple):
    """A signed original position for the anchor and two candidates."""

    group: int
    sign: int
    anchor: int
    selected: int
    other: int
    x: int
    y: int
    z: int

    def differs(self) -> bool:
        """Ask whether this exchange changes the choice."""
        return self.selected != self.other


class Triple(NamedTuple):
    """An anchor and two proposed partners with separate witnessed positions."""

    words: Names
    origins: tuple[Exchange, ...]

    def order(self) -> tuple[int, bytes, Names]:
        """Put more opportunities first, then the digest without the assignments."""
        return (
            -len(self.origins),
            sha256(" ".join(sorted(self.words)).encode()).digest(),
            self.words,
        )


class Inventory(NamedTuple):
    """Exclusive signed observations and the two direct evidence screens."""

    members: dict[str, Positions]
    groups: dict[Link, list[list[str]]]
    size: dict[str, int]
    roots: list[Words]
    avoid: set[Pair]


def inventory(t: Index) -> Inventory:
    """File each signed observation under the new word and the original group."""
    members: dict[str, Positions] = defaultdict(dict)
    groups: dict[Link, list[list[str]]] = {}
    for h, words in observations().items():
        groups[h] = [[] for _ in range(4)]
        for w, (i, _, _, _) in words.items():
            members[w][h] = i
            groups[h][i].append(w)
    size = {w: t.frequency(t.ids[w]) for w in members}
    return Inventory(members, groups, size, read(), exclude(t, set(members)))


def opportunities(x: str, source: Inventory) -> dict[tuple[Link, ...], list[str]]:
    """Compare the entire intersection, excluding even one shared member."""
    available: Counter[str] = Counter()
    first = source.members[x]
    for h, i in first.items():
        for j, cell in enumerate(source.groups[h]):
            if j != i:
                available.update(cell)
    pool: dict[tuple[Link, ...], list[str]] = defaultdict(list)
    for w, n in available.items():
        if n < 2:
            continue
        common = first.keys() & source.members[w].keys()
        if (
            len(common) != n
            or len({g for g, _ in common}) != n
            or forbidden(x, w, source.avoid)
        ):
            continue
        pool[tuple(sorted(common))].append(w)
    return pool


def similar(a: int, b: int) -> bool:
    """Keep the two exposures within a factor of two."""
    return max(a, b) <= 2 * min(a, b)


def candidates(x: str, source: Inventory) -> Iterator[tuple[Names, tuple[Link, ...]]]:
    """Require all changes to agree on one side and a specified conflict on the other."""
    obs = source.members
    if len(obs[x]) < 2:
        return
    for keys, words in opportunities(x, source).items():
        if len(words) < 2:
            continue
        paired = [partner(source.roots[h[0]].winner, obs[x][h]) for h in keys]
        yes = []
        no = []
        for w in words:
            count = sum(obs[w][h] == p for h, p in zip(keys, paired, strict=True))
            if count == len(keys):
                yes.append(w)
            elif len(keys) > 2 or not count:
                no.append(w)
        for y, z in product(yes, no):
            if (
                similar(source.size[y], source.size[z])
                and similar(len(obs[y]), len(obs[z]))
                and not forbidden(y, z, source.avoid)
            ):
                yield (x, y, z), keys


def spread(options: Sequence[Times]) -> tuple[int, ...] | None:
    """Find a distinct book per observation, moving earlier choices if necessary."""
    assigned: dict[int, tuple[int, int]] = {}

    def free(i: int, seen: set[int]) -> bool:
        for book, pos in options[i]:
            if book in seen:
                continue
            seen.add(book)
            if book not in assigned or free(assigned[book][0], seen):
                assigned[book] = i, pos
                return True
        return False

    for i in sorted(range(len(options)), key=lambda j: len(options[j])):
        if not free(i, set()):
            return None
    return tuple(p for _, p in sorted(assigned.values()))


class Lookup:
    """Recover separate book witnesses and screen broad literal frames."""

    def __init__(self, b: Index, s: Inventory) -> None:
        """Open only A, B and the book limits."""
        self.b = b
        self.a = Index(TATOEBA / "index")
        self.s = s
        books = Books.find(Index(PG / "index"))
        self.starts = books.starts[: books.cut + 1]
        self.where = lru_cache(maxsize=20000)(self._where)
        self.contexts = lru_cache(maxsize=512)(self._contexts)

    def _where(self, w: str, h: Link) -> Times:
        n, d = h
        t = self.b
        member = self.s.members[w][h]
        old = t.ids[self.s.roots[n].words[member]]
        fresh = t.ids[w]
        ids = [old, fresh] if d == 1 else [fresh, old]
        by_book = {}
        for end in t.witnesses(ids, 2):
            p = end if d == 1 else end - 1
            book = bisect_right(self.starts, p) - 1
            by_book[book] = min(p, by_book.get(book, p))
        return tuple(sorted(by_book.items()))

    def _contexts(self, w: str) -> set[Pair]:
        return wider(self.a, w) | wider(self.b, w)

    def separate(self, names: Names, keys: tuple[Link, ...]) -> Triple | None:
        """Reserve one actual use per word and signed original."""
        places = spread([self.where(w, h) for h in keys for w in names])
        if places is None:
            return None
        evidence = []
        for h, at in zip(keys, batched(places, 3), strict=True):
            i, j, k = (self.s.members[w][h] for w in names)
            evidence.append(Exchange(*h, i, j, k, *at))
        return Triple(names, tuple(evidence))

    def strict(self, t: Triple) -> bool:
        """Exclude every direct immediate frame connecting the anchor to a choice."""
        x, y, z = t.words
        literal = self.contexts(x)
        return literal.isdisjoint(self.contexts(y)) and literal.isdisjoint(
            self.contexts(z)
        )


def disjoint(pool: Iterable[Triple]) -> list[Triple]:
    """Give each of the three spellings only one use within its panel."""
    used = set()
    result = []
    for t in sorted(pool, key=Triple.order):
        if used.isdisjoint(t.words):
            used.update(t.words)
            result.append(t)
    return result


def write(name: str, rows: list[Triple]) -> None:
    """Save all supporting positions, including those common to both candidates."""
    with (DIR / f"{name}.tsv").open("w", encoding="utf-8") as out:
        for row in rows:
            print(*row.words, *(i for e in row.origins for i in e), sep="\t", file=out)


def load(name: str) -> list[Triple]:
    """Restore the disjoint comparisons in their selected order."""
    result = []
    with (DIR / f"{name}.tsv").open(encoding="utf-8") as f:
        for line in f:
            x, y, z, *evidence = line.split()
            result.append(
                Triple(
                    (x, y, z),
                    tuple(starmap(Exchange, batched(map(int, evidence), 8))),
                )
            )
    return result


def run() -> None:
    """Build all panels before any use of later positions."""
    DIR.mkdir(exist_ok=True)
    t = Index(HERE)
    source = inventory(t)
    lookup = Lookup(t, source)
    pools: dict[str, list[Triple]] = defaultdict(list)
    lost = Counter()
    for x in sorted(source.members):
        for names, keys in candidates(x, source):
            panel = "many" if len(keys) >= 3 else "two"
            case = lookup.separate(names, keys)
            if case is None:
                lost[panel] += 1
                continue
            pools[panel].append(case)
            if lookup.strict(case):
                pools[f"{panel}-strict"].append(case)
    print("failed distinct books", dict(lost))
    for name in PANELS:
        rows = disjoint(pools[name])
        write(name, rows)
        types = Counter(
            (len(g.origins), sum(e.differs() for e in g.origins)) for g in rows
        )
        origins = Counter(e.group for g in rows for e in g.origins if e.differs())
        print(
            name,
            len(pools[name]),
            len(rows),
            types,
            len(origins),
            origins.most_common(5),
        )


if __name__ == "__main__":
    run()
