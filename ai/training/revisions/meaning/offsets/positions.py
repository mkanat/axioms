"""Forecast new ordinary positions of X through two partners tied on signed agreement."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.meaning.assign import Evidence
from ai.training.revisions.meaning.blind import forbid
from ai.training.revisions.meaning.check_usage import order
from ai.training.revisions.meaning.contexts import Gather, ordinary
from ai.training.revisions.meaning.offsets.contrasts import selected
from ai.training.revisions.meaning.offsets.inventory import DIR, SOURCE
from ai.training.revisions.meaning.positions import ROW
from ai.training.revisions.meaning.requests import numbers

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

    from ai.training.revisions.meaning.blind import Duel
    from ai.training.revisions.meaning.check_matrix import Frame, Visits

type Cells = set[tuple[int, int]]


def occupied(rows: Iterable[Frame]) -> Cells:
    """Count each observed word at each offset only once."""
    return {(j, w) for row in rows for j, w in enumerate(row) if w}


def edits(heads: set[int]) -> dict[int, Cells]:
    """Exclude all positions previously observed around X on either side of an exchange."""
    out: dict[int, Cells] = defaultdict(set)
    with (SOURCE / "edits").open("rb") as f:
        while part := f.read(ROW.size * 65536):
            for _, x, y, a, b, c, d, _, _ in ROW.iter_unpack(part):
                for term in (x, y):
                    if term in heads:
                        out[term].update(enumerate((a, b, c, d)))
    return out


class Forecast(NamedTuple):
    """A pair of position sets and their eligibility for the fresh question."""

    role: str
    x: int
    y: int
    z: int
    n: int
    complete: int
    method: str
    first: Cells
    second: Cells

    def row(self) -> str:
        """Keep predicted columns and terms in a deterministic order."""

        def encode(data: Cells) -> str:
            return " ".join(f"{k},{w}" for k, w in sorted(data))

        return "\t".join(
            (" ".join(map(str, self[:7])), encode(self.first), encode(self.second))
        )

    @classmethod
    def parse(cls, line: str) -> Forecast:
        """Restore the original alternatives after reading held-out observations."""

        def decode(data: str) -> Cells:
            return {
                (int(k), int(w)) for k, w in (tok.split(",") for tok in data.split())
            }

        meta, a, b = line.rstrip("\n").split("\t")
        role, x, y, z, n, complete, method = meta.split()
        return cls(
            role,
            int(x),
            int(y),
            int(z),
            int(n),
            int(complete),
            method,
            decode(a),
            decode(b),
        )


def visits(source: Visits, donor: Visits, signed: int) -> Visits:
    """Remove common pages and verify the exact initial tie in ordinary overlap."""
    uses = {i: donor[i] for i in sorted(donor.keys() - source.keys(), key=order)}
    a = occupied(source[i] for i in source.keys() - donor.keys())
    if len(a & occupied(uses.values())) != signed:
        raise ValueError("Incorrect signed support")
    return uses


def equalize(x: int, a: Cells, b: Cells) -> tuple[Cells, Cells]:
    """Compare equal numbers of nonshared positions in a fixed order."""

    def pick(pool: Cells, n: int) -> Cells:
        def key(cell: tuple[int, int]) -> bytes:
            return sha256(f"cell/{x}/{cell[0]}/{cell[1]}".encode()).digest()

        return set(sorted(pool, key=key)[:n])

    u, v = a - b, b - a
    n = min(len(u), len(v))
    return pick(u, n), pick(v, n)


def excluded_words(
    groups: dict[int, list[Duel]], names: list[str]
) -> dict[int, set[int]]:
    """Omit boundaries and literals that the independent site rules rule out."""
    terms = {
        x: {x, *(j for d in group for j in (d.y, d.z))} for x, group in groups.items()
    }
    single = {names[i] for ids in terms.values() for i in ids if " " not in names[i]}
    with (SOURCE / "forms").open(encoding="utf-8") as f:
        ids = {w: i for i, s in enumerate(f) if (w := s.rstrip("\n")) in single}
    return {
        x: {1, 2, *(ids[names[t]] for t in group if names[t] in ids)}
        for x, group in terms.items()
    }


def offers(rows: Iterable[Frame], blocked: set[int]) -> Cells:
    """Limit donor offers to real words permitted in a held-out paragraph."""
    return {(k, w) for k, w in occupied(rows) if w not in blocked}


def options(
    d: Duel, table: Evidence, observed: Cells, blocked: set[int]
) -> Iterator[Forecast]:
    """Match the donor page counts before predicting previously unobserved positions."""
    x = table.visits(d.x)
    a = visits(x, table.visits(d.y), d.signed_y)
    b = visits(x, table.visits(d.z), d.signed_z)
    n = min(len(a), len(b))
    complete = int(n == 64 and len(x) == 64)

    def create(method: str, u: Cells, v: Cells) -> Forecast:
        return Forecast(d.role, d.x, d.y, d.z, n, complete, method, u, v)

    known = observed | occupied(x.values())
    y, z = offers(a.values(), blocked), offers(b.values(), blocked)
    yield create("all_pages", y - known, z - known)
    y, z = offers(list(a.values())[:n], blocked), offers(list(b.values())[:n], blocked)
    yield create("all_positions", y, z)
    yield create("new", y - known, z - known)
    yield create("equal", *equalize(d.x, y - known, z - known))
    yield create(
        "reflected",
        {(3 - k, w) for k, w in y} - known,
        {(3 - k, w) for k, w in z} - known,
    )

    def any_order(cells: Cells) -> Cells:
        return {(j, w) for _, w in cells for j in range(4)} - known

    yield create("any", any_order(y), any_order(z))


def prepare() -> None:
    """Save every potential occupied column before reading new contexts."""
    groups = selected()
    prior = edits(set(groups))
    table = Evidence(SOURCE)
    blocked = excluded_words(groups, table.lookup.names)
    counts: Counter[str] = Counter()
    with (DIR / "positions").open("w", encoding="ascii") as f:
        for x, duels in groups.items():
            for d in duels:
                for r in options(d, table, prior[x], blocked[x]):
                    if r.method == "new":
                        counts[d.role] += 1
                        counts[d.role + "_eight"] += int(r.n >= 8)
                        counts[d.role + "_full"] += r.complete
                    print(r.row(), file=f)
    print(dict(counts))


def removed(key: Path) -> set[int]:
    """Exclude any article supplied to either blind study."""
    with key.open(encoding="ascii") as f:
        return {int(line.split()[-4]) for line in f}


class Sources(Gather):
    """Supply one lowercase use per page without an observed alternative anywhere nearby."""

    def __init__(self, split: str) -> None:
        """Exclude blind sources and every near position seen at a change of X."""
        groups = selected()
        self.names = (SOURCE / "centers").read_text(encoding="utf-8").splitlines()
        super().__init__(set(groups), self.names)
        self.excluded = removed(DIR / (split + ".panels") / "key") | removed(
            DIR.parent / (split + ".panels") / "key"
        )
        self.positions_seen = forbid(SOURCE, set(groups))
        self.word_ids = numbers(SOURCE / "forms")
        self.rivals = {
            x: {self.names[i] for d in duels for i in (d.y, d.z)}
            for x, duels in groups.items()
        }

    def observe(self, page: int, row: int, text: str, seen: set[int]) -> None:
        """Keep only one literal occurrence in the paragraph without its rivals."""
        full = " " + text.casefold() + " "
        for site in self.positions(page, row, text):
            x = site.x
            if x in seen:
                continue
            near = (
                self.word_ids.get(site.l1.casefold(), 0),
                self.word_ids.get(site.r1.casefold(), 0),
            )
            if near in self.positions_seen[x]:
                continue
            needle = " " + self.names[x] + " "
            if full.find(needle) != full.rfind(needle) or any(
                " " + w + " " in full for w in self.rivals[x]
            ):
                continue
            seen.add(x)
            self.retain(site)

    def save(self, split: str) -> None:
        """Select up to 64 independent pages by hash of article and term."""
        previous = 0
        seen: set[int] = set()
        for page, row, text in ordinary(split):
            if page in self.excluded:
                continue
            if page != previous:
                previous = page
                seen.clear()
            self.observe(page, row, text, seen)
        with (DIR / (split + ".uses")).open("w", encoding="ascii") as f:
            for x, records in sorted(self.uses.items()):
                for _, site in sorted(records):
                    words = site.l2, site.l1, site.r1, site.r2
                    ids = [self.word_ids.get(w.casefold(), 0) for w in words]
                    print(x, site.page, site.row, site.start, *ids, file=f)
        print(split, len(self.uses), sum(map(len, self.uses.values())))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("prepare", "dev", "test"))
    step = parser.parse_args().step
    if step == "prepare":
        prepare()
    else:
        Sources(step).save(step)
