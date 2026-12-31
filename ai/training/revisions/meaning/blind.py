"""Select meaning checks by unlabelled evidence and draw independent reading packets."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import groupby
from operator import itemgetter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.meaning.evidence import SIZES, ballots
from ai.training.revisions.meaning.labels import repeated
from ai.training.revisions.meaning.positions import DATA, DISTINCT, PAIRS, ROW, distinct
from ai.training.revisions.meaning.requests import numbers

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.revisions.meaning.evidence import Numbers

TARGETS = {"arcs": 128, "pathways": 96}
SIZE = 28
CONTEXT = 14
type Pair = tuple[int, int]


class Duel(NamedTuple):
    """A partner chosen by substitution evidence and one favored by ordinary positions."""

    role: str
    x: int
    y: int
    z: int
    first: int
    second: int
    signed_y: int
    signed_z: int
    pages_y: int
    pages_z: int


class Use(NamedTuple):
    """A lowercase occurrence away from all supplied substitutions."""

    page: int
    row: int
    start: int
    before: str
    after: str


class Card(NamedTuple):
    """An independent judgment request sharing no word or source with another."""

    duel: Duel
    use: Use

    def seed(self, purpose: str) -> bytes:
        """Order questions independently of the partner favored."""
        d, u = self
        return sha256(f"{purpose}/{d.x}/{u.row}/{u.start}".encode()).digest()


def matching(names: list[str], a: int, b: int) -> bool:
    """Require two alternatives with equal word counts and little shared spelling."""
    return names[a].count(" ") == names[b].count(" ") and distinct(names[a], names[b])


def choose(
    role: str, x: int, pool: dict[int, Numbers], names: list[str]
) -> Duel | None:
    """Choose one frequent exchange against a competing ordinary match."""
    if len(pool) < 2:
        return None
    best = max(v[0] for v in pool.values())
    leaders = [y for y, a in pool.items() if a[0] == best]
    if best < 2 or len(leaders) != 1:
        return None
    y = leaders[0]
    a = pool[y]
    if role == "arcs" and a[3] < 2:
        return None
    rivals = []
    for z, r in pool.items():
        lo, hi = sorted((r[-7], a[-7]))
        if r[-6] > a[-6] and hi <= 4 * lo and matching(names, y, z):
            rivals.append(z)
    if not rivals:
        return None
    z = max(rivals, key=lambda i: (pool[i][-6], pool[i][0], -i))
    b = pool[z]
    return Duel(role, x, y, z, a[0], b[0], a[-6], b[-6], a[-7], b[-7])


def challenges(folder: Path, names: list[str]) -> dict[int, list[Duel]]:
    """Use only lower-case variants that are attested at least once."""
    lower = {x for x, _, _, v in ballots(folder, "arcs", "scores") if v[12]}
    out: dict[int, list[Duel]] = defaultdict(list)
    for role in SIZES:
        grouped = groupby(ballots(folder, role, "scores"), key=itemgetter(0))
        for x, choices in grouped:
            if x not in lower:
                continue
            pool = {
                y: v
                for _, y, flags, v in choices
                if flags & DISTINCT
                and y in lower
                and v[-7] >= 8
                and (role != "arcs" or v[12])
            }
            candidate = choose(role, x, pool, names)
            if candidate:
                out[x].append(candidate)
    return out


def forbid(folder: Path, heads: set[int]) -> dict[int, set[Pair]]:
    """Exclude every near frame already seen when the old term was exchanged."""
    result: dict[int, set[Pair]] = defaultdict(set)
    with (folder / "edits").open("rb") as f:
        while part := f.read(ROW.size * 65536):
            for _, x, y, _, l1, r1, _, _, _ in ROW.iter_unpack(part):
                for term in (x, y):
                    if term in heads:
                        result[term].add((l1, r1))
    return result


class Finder:
    """Keep at most one independently drawn row for each potential comparison."""

    def __init__(self, folder: Path) -> None:
        """Load issued claims, then the list of contexts to skip."""
        self.names = (folder / "centers").read_text(encoding="utf-8").splitlines()
        self.duels = challenges(folder, self.names)
        self.stop = forbid(folder, set(self.duels))
        self.sides = numbers(folder / "sides")
        self.start: dict[str, set[int]] = defaultdict(set)
        self.center: dict[str, int] = {}
        for i in self.duels:
            name = self.names[i]
            self.center[name] = i
            self.start[name.split()[0]].add(len(name.split()))
        self.selected: dict[Duel, Card] = {}

    def slots(self, words: list[str]) -> Iterator[tuple[int, int, int]]:
        """Identify each lower-case term seen between four ordinary tokens per side."""
        for a in range(4, len(words) - 4):
            if lengths := self.start.get(words[a]):
                for size in sorted(lengths):
                    b = a + size
                    x = self.center.get(" ".join(words[a:b]))
                    if x and b + 4 <= len(words):
                        sides = (
                            self.sides.get(words[a - 1].casefold(), 0),
                            self.sides.get(words[b].casefold(), 0),
                        )
                        if sides not in self.stop[x]:
                            yield x, a, b

    def observe(self, page: int, row: int, text: str) -> None:
        """Keep one use with no repeated centre or visible alternative."""
        words = text.split()
        for x, a, b in self.slots(words):
            sentence = " " + text.casefold() + " "
            needle = " " + self.names[x] + " "
            if sentence.find(needle) != sentence.rfind(needle):
                continue
            use = Use(
                page,
                row,
                a,
                " ".join(words[max(0, a - CONTEXT) : a]),
                " ".join(words[b : b + CONTEXT]),
            )
            for duel in self.duels[x]:
                if any(" " + self.names[i] + " " in sentence for i in (duel.y, duel.z)):
                    continue
                card = Card(duel, use)
                if duel not in self.selected or card.seed("source") < self.selected[
                    duel
                ].seed("source"):
                    self.selected[duel] = card

    def collect(self, split: str) -> None:
        """Use unchanged rows with no complete shared training paragraph."""
        excluded = repeated(split)
        with (PAIRS / f"{split}.pairs.tsv").open(encoding="utf-8") as f:
            for line in f:
                page, _, _, row, old, new = line.rstrip("\n").split("\t")
                if old == new and int(row) not in excluded:
                    self.observe(int(page), int(row), old)

    def draw(self) -> list[Card]:
        """Forbid reused pages and any reused term, including single words of phrases."""
        pages: set[int] = set()
        used: set[str] = set()
        out: list[Card] = []
        counts: Counter[str] = Counter()
        for role, limit in TARGETS.items():
            for card in sorted(self.selected.values(), key=lambda c: c.seed("order")):
                d, u = card
                if d.role != role or u.page in pages:
                    continue
                terms = {s for i in (d.x, d.y, d.z) for s in self.names[i].split()}
                if not terms.isdisjoint(used):
                    continue
                used.update(terms)
                pages.add(u.page)
                counts[role] += 1
                out.append(card)
                if counts[role] >= limit:
                    break
        return sorted(out, key=lambda c: c.seed("mix"))


def issue(folder: Path, names: list[str], cards: list[Card]) -> None:
    """Separate each pair across two batches and keep source metadata local."""
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / "key").open("w", encoding="utf-8") as key:
        for i, c in enumerate(cards):
            d, u = c
            print(i, *d, u.page, u.row, u.start, c.seed("offer")[0] % 2, file=key)
    for side in range(2):
        group = sorted(enumerate(cards), key=lambda p: p[1].seed(f"read{side}"))
        for n in range(0, len(group), SIZE):
            with (folder / f"{side}-{n // SIZE}.txt").open("w", encoding="utf-8") as f:
                for i, card in group[n : n + SIZE]:
                    d, u = card
                    term = d.y if card.seed("offer")[0] % 2 == side else d.z
                    print(
                        f"{i}  {u.before} [{names[d.x]}] {u.after}  →  [{names[term]}]",
                        file=f,
                    )


def run(split: str) -> None:
    """Record attrition before receiving any reading."""
    finder = Finder(DATA / "train")
    finder.collect(split)
    cards = finder.draw()
    print("eligible", Counter(d.role for group in finder.duels.values() for d in group))
    print("source", Counter(d.role for d in finder.selected))
    print("selected", Counter(c.duel.role for c in cards))
    issue(DATA / (split + ".panels"), finder.names, cards)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    run(parser.parse_args().split)
