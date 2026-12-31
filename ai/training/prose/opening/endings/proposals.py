"""Compare proposed positions of End and simple edits to the literal reply."""

from __future__ import annotations

import argparse
from contextlib import ExitStack
from pathlib import Path
from struct import Struct
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.completion.index import ROOT
from ai.training.prose.opening.compare import Table, trim
from ai.training.prose.opening.ledger import (
    DATA,
    WRITTEN,
    Matrix,
    Text,
    decisions,
    numbers,
)

if TYPE_CHECKING:
    from typing import BinaryIO

    from ai.training.prose.opening.ledger import Tokens

WORK = DATA / "endings"
NAMES = ("guard", "agree", "respect", "question", "start", "insert", "overwrite")
INFO = Struct("<4I")


def ordinary(reply: Tokens) -> int:
    """Read the proposed End as a count of preceding ordinary positions."""
    return len(reply) - int(reply[-1] == 0)


def edit(one: Tokens, x: Tokens, h: int, *, replace: bool = False) -> Tokens:
    """Insert or overwrite the opening collection without inventing missing tokens."""
    if h > ordinary(one):
        return one
    if replace:
        stop = min(h + len(x), 6)
        if stop > ordinary(one):
            return one
    else:
        stop = h
    return trim(one[:h] + x + one[stop:])


def options(one: Tokens, chosen: Tokens, x: Tokens, h: int) -> dict[str, Tokens | None]:
    """Return no override for a guard that falls back to One."""
    left, right = ordinary(one), ordinary(chosen)
    same = left == right
    repeat = h < 6
    return {
        "guard": chosen if same or repeat else None,
        "agree": chosen if same else None,
        "respect": chosen if same or left == 6 else None,
        "question": chosen if same or right == 6 else None,
        "start": edit(one, x, 0) if repeat else chosen,
        "insert": edit(one, x, h) if repeat else chosen,
        "overwrite": edit(one, x, h, replace=True) if repeat else chosen,
    }


def save(out: BinaryIO, i: int, reply: Tokens) -> None:
    """Use the common seven-integer record, counting End separately from absence."""
    out.write(WRITTEN.pack(i, *reply, *([0] * (6 - len(reply)))))


def publish(split: str, dest: Path) -> None:
    """Read chosen literal replies, visible X and training witnesses only."""
    target = Text(ROOT / "prose" / split)
    train = Text(ROOT / "links" / "index")
    matrix = Matrix(DATA)
    one = numbers(ROOT / "prose" / "literal" / f"{split}.one")
    primary = Table(DATA / f"{split}.primary")
    with ExitStack() as stack:
        sinks = {
            name: stack.enter_context((dest / f"{split}.{name}").open("wb"))
            for name in (*NAMES, "one", "requests")
        }
        for d in decisions(DATA / f"{split}.votes"):
            i = d.number
            chosen = primary.read(i)
            if chosen is None:
                continue
            p = one[8 * i + 3]
            if not p:
                raise ValueError("Every active switch must have a literal answer")
            base = trim(tuple(train.text[p + 1 : p + 7]))
            x = tuple(target.row(d.row, d.width))
            h = matrix.site(d.move.index).step
            sinks["requests"].write(INFO.pack(i, d.row, d.cut, h))
            save(sinks["one"], i, base)
            for name, proposal in options(base, chosen, x, h).items():
                if proposal is not None:
                    save(sinks[name], i, proposal)
        if primary.current is not None:
            raise ValueError("Unexamined primary answer")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    args = parser.parse_args()
    WORK.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=WORK) as temp:
        dest = Path(temp)
        publish(args.split, dest)
        for item in dest.iterdir():
            item.replace(WORK / item.name)
