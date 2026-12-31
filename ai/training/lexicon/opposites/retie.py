"""Use another origin to decide a literal tie, or recognize a longer interval."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from ai.training.lexicon.opposites.continue_pairs import counts, extensions, patterns
from ai.training.lexicon.opposites.exclude import events, vocabulary
from ai.training.lexicon.opposites.screen import OUT
from ai.training.lexicon.opposites.write import evidence, passages

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.lexicon.opposites.continue_pairs import Count, Key, Pattern
    from ai.training.lexicon.opposites.write import Origin

type Equal = dict[Key, tuple[int, ...]]
type Related = dict[int, set[int]]
NAMES = (
    "suffix",
    "bare",
    "ordered",
    "reversed",
    "both",
    "other",
    "other_bare",
    "eligible",
    "origins",
    "peers",
    "contrasts",
)


def literal(q: int, x: int, path: Origin, modes: dict[Key, Count]) -> Key:
    """Resolve the same priority of literal witnesses as the original writer."""
    keys = ((q, x), (path.parent, x), (path.gap, x), (path.gap, 0))
    return next(k for k in keys if k in modes)


def recover(modes: dict[Key, Count], paths: dict[int, Origin]) -> Equal:
    """Search for every tied alternative before selecting any additional evidence."""
    observations: dict[Key, Counter[int]] = {
        k: Counter() for k, m in modes.items() if m.ties > 1
    }
    if any(x == 0 for _, x in observations):
        raise ValueError("Tied last resort")
    for _, _, x, g, r, y in events():
        if (votes := observations.get((2 * g, x))) is not None:
            votes[y] += 1
        q = 2 * r + 1
        while q > 1:
            if (votes := observations.get((q, x))) is not None:
                votes[y] += 1
            q = paths[q].parent
    ties = {}
    for key, row in observations.items():
        m = modes[key]
        values = tuple(y for y, n in row.items() if n == m.count)
        if (
            row.total() != m.total
            or max(row.values()) != m.count
            or len(values) != m.ties
            or values[0] != m.token
        ):
            raise ValueError("Tied witnesses lost")
        ties[key] = values
    return ties


@dataclass
class Positions:
    """Count orders, intervals and possible changes of first word."""

    joint: Counter[Key] = field(default_factory=Counter)
    any_gap: Counter[Key] = field(default_factory=Counter)
    marked: Counter[tuple[int, int, int]] = field(default_factory=Counter)
    same_gap: Counter[tuple[int, int, int]] = field(default_factory=Counter)
    origins: dict[Key, set[int]] = field(default_factory=lambda: defaultdict(set))
    peers: Related = field(default_factory=lambda: defaultdict(set))
    contrasts: Related = field(default_factory=lambda: defaultdict(set))

    def collect(self, ties: Equal, paths: dict[int, Origin]) -> None:
        """Count one occurrence per order, including alternatives outside Tatoeba."""
        needed = {(x, y) for (_, x), choices in ties.items() for y in choices}
        allowed = needed | {(y, x) for x, y in needed}
        for _, _, x, g, r, y in events():
            if (x, y) in needed:
                self.any_gap[(x, y)] += 1
                self.same_gap[(x, y, 2 * g)] += 1
            if r:
                if (x, y) in allowed:
                    self.joint[(x, y)] += 1
                    self.marked[(x, y, 2 * g)] += 1
                q = 2 * r + 1
                while q:
                    self.origins[(q, y)].add(x)
                    q = paths[q].parent
        codes = {s: v.code for s, v in vocabulary().items()}
        for a, b, d in evidence():
            i, j = codes[a], codes[b]
            self.peers[i].add(j)
            self.peers[j].add(i)
            if d["joint_books"] >= 2:
                self.contrasts[i].add(j)
                self.contrasts[j].add(i)

    def votes(self, path: Origin, x: int, y: int) -> tuple[int, ...]:
        """Apply all alternative alignments to the same possible ending."""
        q, g, _ = path
        one = self.joint[(x, y)]
        back = self.joint[(y, x)]
        gap = self.same_gap[(x, y, g)]
        all_gaps = self.any_gap[(x, y)]
        origins = self.origins.get((q, y), set())
        return (
            gap,
            all_gaps,
            one,
            back,
            one + back,
            one - self.marked[(x, y, g)],
            all_gaps - gap,
            one if y in self.peers[x] else 0,
            len(origins) - (x in origins),
            len(origins & self.peers[x]),
            len(origins & self.contrasts[x]),
        )

    def select(self, path: Origin, x: int, options: tuple[int, ...]) -> dict[str, int]:
        """Retain the suffix count and then first witness as common tie breakers."""
        if len(options) == 1:
            return dict.fromkeys(NAMES, options[0])
        support = {y: self.votes(path, x, y) for y in options}
        return {
            name: max(options, key=lambda y, j=i: (support[y][j], support[y][0]))
            for i, name in enumerate(NAMES)
        }


def marked() -> Iterator[dict[str, int]]:
    """Ignore the non-marked rows of the original replies."""
    with (OUT / "forecast").open() as f:
        names = next(f).split()
        for line in f:
            row = dict(zip(names, map(int, line.split()), strict=True))
            if row["channel"] % 2:
                yield row


@dataclass
class Rewrite:
    """Separate a change of interval from using other partners to decide a tie."""

    paths: dict[int, Origin]
    modes: dict[Key, Count]
    links: dict[int, Pattern]
    ties: Equal
    support: Positions

    def choices(self, row: dict[str, int]) -> dict[str, int]:
        """Return answers for every opening without inspecting its later use."""
        q, x, first = row["channel"], row["x"], row["visible"]
        path = self.paths[q]
        k = literal(q, x, path, self.modes)
        mode = self.modes[k]
        if mode.token != first or bool(k[0] % 2) != bool(row["earlier"]):
            raise ValueError("Changed literal priority")
        tie = self.support.select(path, x, self.ties.get(k, (first,)))
        unknown = not row["earlier"]
        modal = self.modes[(q, 0)]
        add = unknown and q in self.links
        return {
            "channel": q,
            "x": x,
            "ties": mode.ties,
            "earlier": row["earlier"],
            "extension": int(add),
            "visible": first,
            "use": row["use"],
            "joint": row["joint"],
            **tie,
            "pool": modal.token if unknown else first,
            "majority": modal.token if unknown and modal.majority() else first,
            "expand": modal.token if add else first,
            "expand_use": modal.token if add else row["use"],
            "expand_suffix": modal.token if add else tie["suffix"],
            "expand_ordered": modal.token if add else tie["ordered"],
        }


def run() -> None:
    """Write contiguous rows in the same order as the sealed positions."""
    paths = {p.channel: p for p in passages()}
    modes = counts()
    ties = recover(modes, paths)
    print("tied positions", len(ties), sum(map(len, ties.values())))
    support = Positions()
    support.collect(ties, paths)
    writer = Rewrite(paths, modes, extensions(patterns(), modes), ties, support)
    with (OUT / "choices").open("w") as out:
        n = 0
        for row in marked():
            item = writer.choices(row)
            if not n:
                print(*item, file=out)
            print(*item.values(), file=out)
            n += 1
        print("openings", n)


if __name__ == "__main__":
    run()
