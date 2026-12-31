"""From two crossed Collections infer other sites with the same neighboring Masses."""

from __future__ import annotations

from collections import defaultdict
from itertools import product
from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.movement.data import Pieces, parse

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

    from ai.training.revisions.movement.data import Observation, Words

# The shared tokenizer omits underscores. No spelling can collide with a marker.
START = "_Start"
END = "_End"
VARIABLE = frozenset(("_D", "_L", "_U"))
# The empty flank and the first two exterior positions in each direction,
# plus comparisons reaching farther from the first or last Collection.
CONTEXTS = (
    *product(range(3), repeat=2),
    (3, 0),
    (0, 3),
    (3, 3),
    (5, 0),
    (0, 5),
    (5, 5),
)
MIN_PAGES = 3


def shape(w: str) -> str:
    """Mask all-ASCII letters by initial case and decimal digits by the same sign."""
    if not w.isascii():
        return w
    if w.isalpha():
        return "_U" if w[0].isupper() else "_L"
    return "_D" if w.isdecimal() else w


def loose(a: Pieces) -> Pieces:
    """Mask both Collections without changing connectors or widths."""
    return a._replace(x=tuple(map(shape, a.x)), y=tuple(map(shape, a.y)))


class Frame(NamedTuple):
    """A proposed change, the left/right origins required and any unfilled positions."""

    left: Words
    right: Words
    parts: Pieces

    @property
    def pattern(self) -> Words:
        """Source columns to superimpose on the old paragraph."""
        return self.left + self.parts.old + self.right

    @property
    def exact(self) -> int:
        """Count Masses held fixed, including an observed Start or End."""
        return sum(w not in VARIABLE for w in self.pattern)

    @property
    def literal(self) -> bool:
        """No variation at all, including X and Y."""
        return not VARIABLE.intersection(self.parts.old)

    def placement(self, row: Words, at: int) -> Pieces:
        """Place actual words from the old row at the displaced positions."""
        a = self.parts
        x = at + len(a.u)
        y = x + len(a.x) + len(a.m)
        return a._replace(x=row[x : x + len(a.x)], y=row[y : y + len(a.y)])


class Rule(NamedTuple):
    """Evidence for one frame, plus the first training use for replay."""

    frame: Frame
    pages: int
    count: int
    first_page: int
    first_row: int
    first_pos: int

    def line(self) -> str:
        """Store the literal and masked columns, then the counts and origin."""
        return "\t".join(
            [
                *(
                    " ".join(v)
                    for v in (self.frame.left, self.frame.right, *self.frame.parts)
                ),
                *(str(w) for w in self[1:]),
            ]
        )

    @classmethod
    def read(cls, line: str) -> Rule:
        """Decode a rule without examining any particular query."""
        fields = line.rstrip("\n").split("\t")
        if len(fields) != 15:
            raise ValueError("Incorrect rule columns")
        left, right, *p = [tuple(s.split()) for s in fields[:10]]
        return cls(Frame(left, right, Pieces(*p)), *map(int, fields[10:]))


class Support:
    """Count a page once even if the change occurs several times there."""

    __slots__ = ("first", "last", "pages", "sites", "variable_x", "variable_y")

    def __init__(self, observation: Observation) -> None:
        """Supply the first observation through add as well."""
        self.first = observation
        self.last = -1
        self.pages = self.sites = 0
        self.variable_x = self.variable_y = False

    def add(self, e: Observation) -> None:
        """Count actual changes and check variation in each moving Collection."""
        self.sites += 1
        if self.last != e.ref.page:
            self.pages += 1
            self.last = e.ref.page
        self.variable_x |= self.first.parts.x != e.parts.x
        self.variable_y |= self.first.parts.y != e.parts.y

    def keep(self, parts: Pieces) -> bool:
        """Require more than one occupant for each masked Collection."""
        return (
            self.pages >= MIN_PAGES
            and (self.variable_x or not VARIABLE.intersection(parts.x))
            and (self.variable_y or not VARIABLE.intersection(parts.y))
        )


def variants(e: Observation, family: Pieces) -> Iterator[Frame]:
    """Match direct Masses or leave either Collection to the visible row."""
    f = e.parts
    before = (START, *e.left)
    after = (*e.right, END)
    xs = (f.x, family.x) if f.x != family.x else (f.x,)
    ys = (f.y, family.y) if f.y != family.y else (f.y,)
    for x, y in product(xs, ys):
        parts = f._replace(x=x, y=y)
        exact = sum(w not in VARIABLE for w in parts.old)
        for left, right in CONTEXTS:
            if left > len(before) or right > len(after) or left + right + exact < 2:
                continue
            yield Frame(before[-left:] if left else (), after[:right], parts)


def tally(family: Pieces, examples: Iterable[Observation]) -> Iterator[Rule]:
    """Keep reusable positions for one joint arrangement."""
    evidence: dict[Frame, Support] = {}
    for e in examples:
        for frame in variants(e, family):
            support = evidence.get(frame)
            if support is None:
                support = Support(e)
                evidence[frame] = support
            support.add(e)
    for frame, proof in evidence.items():
        if proof.keep(frame.parts):
            first = proof.first
            yield Rule(
                frame,
                proof.pages,
                proof.sites,
                first.ref.page,
                first.ref.old_row,
                first.i,
            )


def inventory(lines: Iterable[str]) -> Iterator[Rule]:
    """Group by the loosest possible form, then test refinements one form at a time."""
    # Retain plain text between passes to avoid a Python object for every cell.
    grouped: defaultdict[str, list[str]] = defaultdict(list)
    for line in lines:
        fields = line.rstrip("\n").split("\t")
        f = fields[8:]
        f[1] = " ".join(map(shape, f[1].split()))
        f[3] = " ".join(map(shape, f[3].split()))
        grouped["\t".join(f)].append(line)
    for raw in grouped.values():
        if len(raw) < MIN_PAGES:
            continue
        family = loose(parse(raw[0].rstrip("\n").split("\t")).parts)
        yield from tally(family, (parse(r.rstrip("\n").split("\t")) for r in raw))


def catalog(movements: Path, output: Path) -> None:
    """Write a stable rule ID ordering based on first observation."""
    n = 0
    with (
        movements.open(encoding="utf-8") as f,
        output.open("w", encoding="utf-8") as out,
    ):
        for rule in inventory(f):
            n += 1
            print(rule.line(), file=out)
    print(n, "rules", flush=True)
