"""Draw both exchanges from the same utterance, and blind all position evidence."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations
from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.frames import TATOEBA, frames
from ai.training.lexicon.opposites.exclude import vocabulary
from ai.training.lexicon.opposites.inventory import MAX_SLOT
from ai.training.lexicon.opposites.screen import OUT
from ai.training.lexicon.opposites.write import evidence

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.lexicon.opposites.exclude import Mass
    from ai.training.lexicon.opposites.inventory import Pair

BLIND = OUT / "blind"
PACKET = 40
LEADERS = 200


def key(*parts: object) -> str:
    """Separate selection and packet order with a different domain for each call."""
    return sha256("\t".join(map(str, parts)).encode()).hexdigest()


def independent(x: str, y: str) -> bool:
    """Require distinct spellings at both ends and no embedded shorter word."""
    return x[:3] != y[:3] and x[-3:] != y[-3:] and x not in y and y not in x


class Counts(NamedTuple):
    """Keep the quantities used to match different exchanges."""

    joint: int
    gap: int
    near: int
    slots: int
    reversal: int


def smaller(a: int, b: int, factor: int) -> bool:
    """Test an exposure band without rounding."""
    return min(a, b) > 0 and max(a, b) <= factor * min(a, b)


@dataclass
class Pool:
    """Track possible pairs in one common position."""

    counts: dict[Pair, Counts]
    vocab: dict[str, Mass]

    def compatible(self, x: str, y: str, z: str) -> int:
        """Require controls at least as strong by gap and midpoint reversal."""
        a, b = self.counts[(x, y)], self.counts[(x, z)]
        if b.gap < a.gap or b.reversal < a.reversal or not independent(y, z):
            return 0
        for factor in (2, 4):
            if all(
                smaller(i, j, factor)
                for i, j in (
                    (a.gap, b.gap),
                    (a.near, b.near),
                    (a.slots, b.slots),
                    (self.vocab[y].book_tokens, self.vocab[z].book_tokens),
                )
            ):
                return factor
        return 0

    def examine(self, words: list[str]) -> Iterator[tuple[int, str, str, str]]:
        """Demand at least two marked books on one side and none on the other."""
        for x in words:
            others = [w for w in words if x != w and independent(x, w)]
            comparison = [z for z in others if self.counts[(x, z)].joint == 0]
            for y in others:
                if self.counts[(x, y)].joint < 2:
                    continue
                for z in comparison:
                    if band := self.compatible(x, y, z):
                        yield band, x, y, z


class Case(NamedTuple):
    """Identify the carrier and the two alternatives without copying the text."""

    group: str
    band: int
    x: str
    y: str
    cut: int
    row: int

    def name(self) -> str:
        """Use a neutral key built from the carrier and sorted forms."""
        return key("pair", self.cut, self.row, *sorted((self.x, self.y)))[:24]


def read() -> Pool:
    """Use only the positions and masked utterance inventory."""
    result = {}
    for x, y, d in evidence():
        value = Counts(
            d["joint_books"],
            d["inside_books"],
            d["all_books"],
            d["slots"],
            d["reversed"],
        )
        result[(x, y)] = result[(y, x)] = value
    return Pool(result, vocabulary())


def leaders(pool: Pool, options: dict[Pair, list[tuple[int, int]]]) -> Iterator[Case]:
    """Use disjoint words. Choose one shared utterance independently of its wording."""
    order = sorted(options, key=lambda p: (-pool.counts[p].joint, key("high", *p)))
    busy = set()
    taken = set()
    n = 0
    for x, y in order:
        if x in busy or y in busy:
            continue
        choices = [(j, i) for j, i in options[(x, y)] if i not in taken]
        if not choices:
            continue
        j, i = min(choices, key=lambda t: key("carrier", x, y, *t))
        yield Case("high", 0, x, y, j, i)
        busy.update((x, y))
        taken.add(i)
        n += 1
        if n == LEADERS:
            return


def sample(pool: Pool) -> list[Case]:
    """Draw tighter comparisons first, with hash order within each band."""
    options: dict[Pair, list[tuple[int, int]]] = defaultdict(list)
    rivals = []
    for cut, row, words in frames():
        if not 2 <= len(words) <= MAX_SLOT:
            continue
        valid = [w for w in words if w in pool.vocab]
        for x, y in combinations(valid, 2):
            if independent(x, y) and pool.counts[(x, y)].joint >= 2:
                options[(x, y)].append((cut, row))
        if len(valid) >= 3:
            for band, x, y, z in pool.examine(valid):
                rivals.append(
                    (band, key("compare", x, y, z, cut, row), x, y, z, cut, row)
                )
    print("before", Counter(t[0] for t in rivals), len(options))
    result = []
    busy = set()
    taken = set()
    for band, _, x, y, z, j, i in sorted(rivals):
        if i in taken or not busy.isdisjoint((x, y, z)):
            continue
        result.extend(
            (Case("joint", band, x, y, j, i), Case("control", band, x, z, j, i))
        )
        busy.update((x, y, z))
        taken.add(i)
    result.extend(leaders(pool, options))
    print("selected", Counter((c.group, c.band) for c in result))
    return result


def prompts(cases: list[Case]) -> dict[Case, tuple[str, ...]]:
    """Verify that each possible reading occurs verbatim after case folding."""
    required = {c.row for c in cases}
    paths = {}
    with (TATOEBA / "train.txt").open() as f:
        for i, line in enumerate(f):
            if i in required:
                paths[i] = tuple(line.casefold().split())
    actual = set()
    for c in cases:
        line = paths[c.row]
        actual.update((*line[: c.cut], w, *line[c.cut + 1 :]) for w in (c.x, c.y))
    addresses = {}
    with (TATOEBA / "train.txt").open() as f:
        for i, row in enumerate(f):
            form = tuple(row.casefold().split())
            if form in actual:
                addresses.setdefault(form, i)
    with (BLIND / "paths").open("w") as out:
        for c in cases:
            p = paths[c.row]
            print(
                *c,
                *(addresses[(*p[: c.cut], w, *p[c.cut + 1 :])] for w in (c.x, c.y)),
                file=out,
            )
    return {c: paths[c.row] for c in cases}


def batch(case: Case, reader: int) -> int:
    """Never give a reader both judgments for a shared frame."""
    if case.group == "high":
        return 2
    coin = int(key("arm", reader, case.x, case.row), 16) % 2
    return coin if case.group == "joint" else 1 - coin


def display(c: Case, p: tuple[str, ...], reader: int) -> str:
    """Show a neutral sentence with both alternative words."""
    alternatives = sorted(
        (c.x, c.y), key=lambda w: key("orientation", reader, c.name(), w)
    )
    bracket = "[" + " / ".join(alternatives) + "]"
    return " ".join((*p[: c.cut], bracket, *p[c.cut + 1 :]))


def packets(cases: list[Case]) -> Iterator[tuple[int, list[Case]]]:
    """Assign each reader a distinct order, separately from the sample draw."""
    for reader in (0, 1):
        for group in (0, 1, 2):
            subset = [c for c in cases if batch(c, reader) == group]
            subset.sort(key=lambda c, r=reader: key("order", r, c.name()))
            for i in range(0, len(subset), PACKET):
                yield reader, subset[i : i + PACKET]


def run() -> None:
    """Write local reading sheets, without corpus labels or evidence counts."""
    BLIND.mkdir(exist_ok=True, parents=True)
    cases = sample(read())
    text = prompts(cases)
    n = 0
    with (BLIND / "keys").open("w") as out:
        for reader, chunk in packets(cases):
            n += 1
            with (BLIND / f"{n:02d}.txt").open("w") as f:
                for j, c in enumerate(chunk, 1):
                    shown = display(c, text[c], reader)
                    print(j, shown, sep="\t", file=f)
                    print(
                        n,
                        j,
                        reader,
                        c.name(),
                        *c,
                        key("prompt", shown),
                        file=out,
                    )
    print(n, "packets")


if __name__ == "__main__":
    run()
