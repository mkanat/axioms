"""Add a parallel action so exchanging only two words changes the intended actor."""

from __future__ import annotations

from collections import Counter
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.editions.write.repeat.cases import Prompt
from ai.training.editions.write.repeat.roles.pivot.inputs import DATA as BASE
from ai.training.editions.write.repeat.roles.pivot.inputs import all_blocks
from ai.training.editions.write.repeat.verify import issues

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.editions.write.repeat.roles.pivot.inputs import Block
    from ai.training.editions.write.run import Seq

HERE = Path(__file__).parent
DATA = BASE / "order"
MODES = ("short", "long", "other")
TAIL = ("the", "guests", "arrive", "at", "the", "entrance", ",", "then")


class Item(NamedTuple):
    """A specific ordering of the unchanged inventory."""

    p: Prompt
    first: int
    last: int


def extend(b: Block, t: Prompt, donor: str, mode: str, tag: str) -> Item:
    """Repeat the action before the original one, supplying the other Mass first."""
    x = t.source
    i = b.pivot()
    begin = x.index(",") + 1
    j = x.index("you", 1)
    if begin >= i or x.count(",") != 1 or x[i] == donor:
        raise ValueError("Malformed request")
    e = x[i + 1]
    if mode == "other":
        e = "our" if e == "the" else "the"
    inserting = (*x[begin:i], donor, e, *x[i + 2 : j], *TAIL)

    def insert(a: Seq) -> Seq:
        return (*a[:begin], *inserting, *a[begin:])

    key = b.key + mode[0] + tag
    new = Prompt(key, t.label, insert(x), insert(t.singular), insert(t.plural))
    if errors := issues(new):
        raise ValueError((key, errors))
    return Item(new, i, i + len(inserting))


def swap(a: Item, b: Item) -> None:
    """Require the same complete vocabulary, counts and unaltered positions."""
    x, y = a.p.source, b.p.source
    diff = [k for k, (u, v) in enumerate(zip(x, y, strict=True)) if u != v]
    if diff != [a.first, a.last] or a[1:] != b[1:] or Counter(x) != Counter(y):
        raise ValueError("More than one exchange")


def group(b: Block, mode: str) -> tuple[Item, Item, Item, Item]:
    """Make the changed-role and unchanged-role pairs independently."""
    forms = list(b.prompts())
    s, o, t = forms[:3] if mode == "short" else forms[3:]
    same = s if b.check_subject() else o
    r = same.source[b.pivot()]
    a = extend(b, s, b.two, mode, "a")
    c = extend(b, o, b.one, mode, "b")
    d = extend(b, same, b.check, mode, "c")
    e = extend(b, t, r, mode, "d")
    swap(a, c)
    swap(d, e)
    return a, c, d, e


def items() -> Iterator[Item]:
    """Visit every one of the same-role and different-role orders."""
    seen = set()
    for b in all_blocks():
        for mode in MODES:
            for t in group(b, mode):
                if t.p.source in seen:
                    raise ValueError("Duplicated source")
                seen.add(t.p.source)
                yield t
