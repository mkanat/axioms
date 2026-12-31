"""Compare all earlier openings to a longer literal suffix without a page minimum."""

from __future__ import annotations

import argparse
import itertools
import subprocess
from array import array
from contextlib import ExitStack
from struct import Struct
from typing import TYPE_CHECKING

from ai.training.prose.literal.audit import binary
from ai.training.prose.literal.prior import EARLIER
from ai.training.prose.prepare import letters
from ai.training.prose.run import compile_program
from ai.training.recurrence.ledger import DATA, Vote, clean, numbers, records
from ai.training.recurrence.policy import use
from ai.training.recurrence.survey import DIRECTORY

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence
    from pathlib import Path

    from ai.training.recurrence.ledger import Record

BASE = DIRECTORY / "single"
PROSE = BASE / "prose"
MISSING = (1 << 32) - 1
PACK = Struct("<7I")
WHOLE = (
    "prefer",
    "literal",
    "after",
    "exact",
    "return",
    "shared",
    "match",
    "longer",
    "longer_return",
    "chosen_literal",
    "chosen_after",
    "earlier",
)
COLUMN = ("literal_column", "exact_column", "return_column", "longer_return_column")


def witness(starts: Sequence[int], one: Sequence[int]) -> Iterator[int]:
    """Use the longest literal match at the sixth position to detect overlap."""
    if (starts[-1] - len(starts) - 1) * 8 != len(one):
        raise ValueError("Wrong ledger length")
    n = 0
    for a, b in itertools.pairwise(starts):
        for k in range(a, b - 1):
            at = (n + 6) * 8
            if k + 6 >= b - 1:
                yield MISSING
            elif one[at] >= 6:
                yield one[at + 3] - 5
            else:
                yield 0
            n += 1


def join(path: Path, target: Path) -> None:
    """Share existing inputs while keeping the evaluation files separate."""
    if not target.exists():
        target.symlink_to(path.resolve(), target_is_directory=path.is_dir())
    elif not path.samefile(target):
        raise ValueError("Stale working folder")


def prepare(split: str) -> None:
    """Reproduce the original row exclusions against leads and bodies."""
    old = EARLIER / "prose"
    dest = PROSE / split
    dest.mkdir(parents=True, exist_ok=True)
    join(EARLIER / "links", BASE / "links")
    join(old / "literal", PROSE / "literal")
    for name in ("text", "starts", "pages", "new"):
        join(old / split / name, dest / name)
    if (dest / "new").read_bytes() != (DATA / f"{split}.new").read_bytes():
        raise ValueError("Wrong vocabulary order")
    with (
        (BASE / "links" / "index" / "words").open(encoding="utf-8") as train,
        (dest / "new").open(encoding="utf-8") as new,
    ):
        letters((s.rstrip("\n") for f in (train, new) for s in f), dest / "letters")
    starts = binary(dest / "starts")
    one = binary(PROSE / "literal" / f"{split}.one")
    clear = clean(split)
    screen = PROSE / "overlap"
    screen.mkdir(exist_ok=True)
    # Only a flag. The original 3.56B-token search determined the exclusions.
    with (screen / f"{split}.rows").open("wb") as out:
        array(
            "I", (x for i in range(len(starts) - 1) for x in (0, int(i not in clear)))
        ).tofile(out)
    # Only a witness to presence among training introductions, not the first.
    with (screen / f"{split}.six").open("wb") as out:
        array("I", witness(starts, one)).tofile(out)


def strategies(a: Record, t: Record, width: int) -> Iterator[tuple[str, str]]:
    """Emit just the choices that override the relevant literal rule."""
    if any(a[k] != t[k] for k in ("row", "cut", "frame", "w", "b", "c")):
        raise ValueError("Different openings")
    earlier = use(Vote(*numbers(a["move_vote"])))
    if earlier:
        yield "prefer", a["move"]
    choice = Vote(*numbers(t["move_vote"]))
    moved = choice.step < 6
    match = int(t["matched"])
    yield "literal", t["literal"]
    yield "after", t["after"]
    yield "exact", t["move"]
    if moved:
        yield "return", t["move"]
    if use(choice):
        yield "shared", t["move"]
    if match >= width:
        yield "match", t["move"]
    if match > width:
        yield "longer", t["move"]
    if match > width or moved:
        yield "longer_return", t["move"]
        yield "chosen_literal", t["literal"]
        yield "chosen_after", t["after"]
    yield "earlier", a["move"] if earlier else t["move"]
    yield "literal_column", t["column"]
    yield "exact_column", t["step"]
    position = Vote(*numbers(t["step_vote"])).step
    if position < 6:
        yield "return_column", t["step"]
    if match > width or position < 6:
        yield "longer_return_column", t["step"]


def write(split: str) -> None:
    """Read only the writers' ledgers, the addresses of rows and suffix widths."""
    first = records(DATA / f"{split}.tsv")
    latest = records(DIRECTORY / "structure" / f"{split}.exact.tsv")
    starts = binary(PROSE / split / "starts")
    one = binary(PROSE / "literal" / f"{split}.one")
    with ExitStack() as stack:
        writers = {
            name: stack.enter_context((BASE / f"{split}.{name}").open("wb"))
            for name in WHOLE + COLUMN
        }
        for a, t in zip(first, latest, strict=True):
            row, q = int(a["row"]), int(a["cut"])
            idx = starts[row] + q - row - 3
            for name, choice in strategies(a, t, one[8 * idx]):
                reply = numbers(choice)
                if not reply or (len(reply) < 6 and reply[-1]):
                    raise ValueError("Incomplete answer")
                writers[name].write(PACK.pack(idx, *reply, *([0] * (6 - len(reply)))))


def score(split: str) -> None:
    """Preserve all horizons, paired changes and page counts."""
    exe = compile_program("score", BASE)
    cases = [("one", "three"), ("one", "one_col"), ("one_col", "three_col")]
    cases.extend(("one", name) for name in WHOLE)
    cases.extend(("one_col", name) for name in COLUMN)
    cases.extend(("three", name) for name in ("prefer", "literal", "exact"))
    head = ""
    for basis, name in cases:
        extra = (
            ["file", str(BASE / f"{split}.{name}")]
            if name in WHOLE + COLUMN
            else [name]
        )
        output = subprocess.check_output([exe, BASE, split, basis, *extra], text=True)
        header, *values = output.splitlines()
        if not head:
            print("base rule", header)
            head = header
        elif head != header:
            raise ValueError("Changed column order")
        for line in values:
            if line.split()[0] in {
                "all",
                "clear",
                "issued",
                "first_page",
                "issued_clear",
                "new",
                "clear_new",
                "no_prior_32",
                "word",
            }:
                print(basis, name, line)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    args = parser.parse_args()
    prepare(args.split)
    write(args.split)
    score(args.split)
