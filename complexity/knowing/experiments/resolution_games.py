"""Small reachability games as always-unsatisfiable formulas.

The test source is a transition table. Its multiplexer supplies the same
Boolean circuit interface as the machine simulator in the paper. Neither
the formula nor its variable numbering uses the game's winning region.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import batched, product
from typing import TYPE_CHECKING

from .check import equal, require
from .game_proofs import refute
from .prefix_proofs import row

if TYPE_CHECKING:
    from .books import Clause
    from .prefix_proofs import Proof

type Word = tuple[int, ...]
type Point = tuple[int, ...]
type Table = tuple[tuple[int, int, int, int], ...]
BINARY = (0, 1)
TERNARY = 3


def signed(xs: Word, value: int) -> Word:
    """Literals asserting a little-endian integer."""
    return tuple(x if (value >> i) & 1 else -x for i, x in enumerate(xs))


@dataclass(frozen=True)
class Game:
    """One challenge bit followed by one response bit at each move."""

    moves: Table
    targets: frozenset[int]

    def __post_init__(self) -> None:
        """Make every bit string the name of a position."""
        size = len(self.moves)
        require(size > 1 and 1 << self.bits == size)
        require(all(0 <= x < size for ys in self.moves for x in ys))
        require(self.targets <= set(range(size)))

    @property
    def bits(self) -> int:
        """Length of the position string."""
        return len(self.moves).bit_length() - 1

    def step(self, x: int, b: int, c: int) -> int:
        """Return the successor of a position under a pair of moves."""
        return self.moves[x][2 * b + c]

    def attractor(self) -> dict[int, int | None]:
        """List positions in dependency order with a winning challenge at each."""
        won: dict[int, int | None] = dict.fromkeys(sorted(self.targets))
        while True:
            old = len(won)
            for x in range(len(self.moves)):
                for b in BINARY:
                    if x not in won and all(self.step(x, b, c) in won for c in BINARY):
                        won[x] = b
            if len(won) == old:
                return won


class Station:
    """One row. All list flags, gates and split variables belong to this row."""

    def __init__(self, arena: Arena, at: Point) -> None:
        """Allocate label variables before referring to other rows."""
        self.at = at
        self.arena = arena
        self.off: dict[int, bool] = {}
        self.power = arena.fresh()
        self.live = self.bit()
        self.x = tuple(self.bit() for _ in range(arena.game.bits))
        self.age = tuple(self.bit() for _ in range(arena.clock))
        self.reply = (self.bit(), self.bit())
        self.indicators: dict[Word, Word] = {}
        self.local: list[Clause] = []
        self.decoder: list[Clause] = []
        self.lists: dict[int, list[Clause]] = {}
        self.edges: dict[tuple[int, int], tuple[int, list[Clause]]] = {}

    def bit(self, *, flip: bool = False) -> int:
        """Assign the common bit or its negation when disabled."""
        x = self.arena.fresh()
        self.off[x] = flip
        return x

    def emit(self, clauses: list[Clause], *lits: int) -> None:
        """Guard a local clause, with its possible external literal first."""
        if len(lits) < TERNARY:
            clauses.append(row((-self.power, *lits)))
            return
        a, b, c = lits
        require(abs(b) in self.off and abs(c) in self.off)
        z = self.bit(flip=b < 0)
        clauses.extend((row((-self.power, a, z)), row((-z, b, c))))

    def both(self, a: int, b: int) -> int:
        """Make a fresh AND gate, using distinct input variables."""
        y = self.bit()
        self.emit(self.local, -y, a)
        self.emit(self.local, -y, b)
        self.emit(self.local, y, -a, -b)
        return y

    def copy(self, x: int) -> int:
        """Give a wire its own output, including for a loop back to this row."""
        y = self.bit()
        self.emit(self.local, -y, x)
        self.emit(self.local, y, -x)
        return y

    def one_of(self, variables: Word) -> Word:
        """Decode each value by sharing the indicators for shorter words."""
        first, *rest = variables
        bits = (self.copy(-first), self.copy(first))
        for x in rest:
            bits = tuple(self.both(a, s) for s in (-x, x) for a in bits)
        return bits

    def lookup(self, inputs: Word, table: tuple[bool, ...]) -> int:
        """Read a small Boolean table using a tree of multiplexers."""
        equal(len(table), 1 << len(inputs))
        values = tuple(self.bit() for _ in table)
        for y, value in zip(values, table, strict=True):
            self.emit(self.local, y if value else -y)
        for x in inputs:
            selected: list[int] = []
            for lo, hi in batched(values, 2):
                y = self.bit()
                for guard, source in ((x, lo), (-x, hi)):
                    self.emit(self.local, guard, -source, y)
                    self.emit(self.local, guard, source, -y)
                selected.append(y)
            values = tuple(selected)
        (out,) = values
        return out

    def outputs(self, b: int) -> Word:
        """Compute the live flag and the successor state for a challenge."""
        game = self.arena.game
        entries = tuple(
            game.step(x, b, c) for x in range(len(game.moves)) for c in BINARY
        )
        return tuple(
            self.both(
                self.live,
                self.lookup(
                    (self.reply[b], *self.x), tuple(bool((z >> i) & 1) for z in entries)
                ),
            )
            for i in range(len(self.x))
        )

    def counter(self) -> Word:
        """Increment modulo a power of two, with zero output on dead rows."""
        first, *rest = self.age
        bits = [self.both(self.live, -first)]
        carry = first
        for x in rest:
            out = self.lookup((x, carry), (False, True, True, False))
            bits.append(self.both(self.live, out))
            carry = self.both(x, carry)
        return tuple(bits)

    def connect(self, b: int, outputs: Word, children: list[int]) -> None:
        """Point to one of the two copies of a neighboring cell."""
        flags = [self.bit() for _ in children[1:]]
        chain: list[Clause] = []
        self.lists[b] = chain
        for i, j in enumerate(children):
            v = self.arena.rows[j]
            a = self.bit()
            self.emit(
                chain,
                *((-flags[i - 1],) if i else ()),
                a,
                *((flags[i],) if i < len(flags) else ()),
            )
            group: list[Clause] = []
            self.edges[(b, j)] = a, group
            if v is not self:
                self.emit(group, v.power, -a)
            for x, y in zip((v.live, *v.x, *v.age), outputs, strict=True):
                self.emit(group, x, -a, -y)
                self.emit(group, -x, -a, y)

    def build(self) -> None:
        """Gate local circuits and outgoing choices on the copy's power bit."""
        for block in batched(self.x, self.arena.block):
            self.indicators[block] = self.one_of(block)
        self.decoder = self.local.copy()
        game = self.arena.game
        goal = self.lookup(
            self.x, tuple(x in game.targets for x in range(len(game.moves)))
        )
        self.emit(self.local, -self.live, -goal)
        children = [
            i
            for i, v in enumerate(self.arena.rows)
            if i and sum(x != y for x, y in zip(self.at, v.at, strict=True)) <= 1
        ]
        require(children)
        age = self.counter()
        live = self.copy(self.live)
        for b in BINARY:
            self.connect(b, (live, *self.outputs(b), *age), children)

    def conditions(self, x: int) -> Word:
        """Describe a live position without fixing its age."""
        out = [self.power, self.live]
        for block, choices in self.indicators.items():
            out.append(choices[x % (1 << len(block))])
            x >>= len(block)
        equal(x, 0)
        return tuple(out)

    def clauses(self) -> list[Clause]:
        """List all clauses owned by this row."""
        return [
            *self.local,
            *(c for group in self.lists.values() for c in group),
            *(c for _, edges in self.edges.values() for c in edges),
        ]


class Arena:
    """Use two copies of every grid point except the origin."""

    def fresh(self) -> int:
        """Allocate the next Boolean variable."""
        self.n += 1
        return self.n

    def __init__(
        self, game: Game, start: int, q: int, dimension: int, block: int
    ) -> None:
        """Only the signs of the root position units depend on the start."""
        require(0 <= start < len(game.moves) and q > 1 and dimension > 0 and block > 0)
        self.n = 0
        self.game = game
        self.block = block
        self.start = start
        self.clock = max(game.bits, (2 * q**dimension - 1).bit_length())
        self.rows = [
            Station(self, point)
            for point in product(range(q), repeat=dimension)
            for _ in range(2 if any(point) else 1)
        ]
        r = self.rows[0]
        self.units = [
            (x,) for x in (r.power, r.live, *signed(r.age, 0), *signed(r.x, start))
        ]
        for u in self.rows:
            u.build()
        self.order = tuple(range(1, self.n + 1))
        self.cnf = tuple(
            dict.fromkeys([*self.units, *(c for u in self.rows for c in u.clauses())])
        )
        require(all(1 <= len(c) <= TERNARY for c in self.cnf))

    def short(self, proof: Proof, witness: int) -> None:
        """Prove by excluding all winning positions in dependency order."""
        equal(witness, self.start)
        refute(self, proof)
