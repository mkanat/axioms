"""Keep One on every active tie or intervene only when One also ties."""

from __future__ import annotations

import argparse
import filecmp
import tempfile
from contextlib import ExitStack
from pathlib import Path
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.literal.audit import RECORD, Reply
from ai.training.prose.opening.interior.audit import ballots
from ai.training.prose.opening.interior.run import WORK, directories
from ai.training.prose.opening.ledger import WRITTEN, Matrix, Text, decisions, mapped
from ai.training.recurrence.interior.origins import ties
from ai.training.recurrence.interior.report import proposal, through_end
from ai.training.recurrence.structure.collect import Sites

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.prose.opening.ledger import Tokens

ARMS = ("edge", "tie", "mass", "reverse")
FILES = ("keep", *("both_" + k for k in ARMS))
TABLE = Struct("<41I")
DEST = WORK / "resolve"
HERE = Path(__file__).parent


def pad(text: Tokens) -> Tokens:
    """Keep the first End and represent all remaining positions by zeros."""
    words = through_end(text)
    return words + (0,) * (6 - len(words))


class Entry(NamedTuple):
    """Only earlier visible choices and their support, in request order."""

    number: int
    row: int
    cut: int
    length: int
    right: int
    top: int
    step: int
    answers: tuple[Tokens, ...]


class Start(NamedTuple):
    """An active tie and the suffix evidence at the same writing position."""

    entry: Entry
    width: int
    sites: int
    votes: int
    tied: int
    one: Tokens

    def encode(self) -> bytes:
        """Store each earlier six-position choice once."""
        return TABLE.pack(
            *self.entry[:7],
            *self[1:5],
            *self.one,
            *(v for x in self.entry.answers for v in x),
        )

    def choices(self) -> dict[str, Tokens]:
        """Defer based only on the flag for the whole literal vote."""
        answers = dict(zip(ARMS, self.entry.answers, strict=True))
        return {
            "keep": self.one,
            **answers,
            **{"both_" + k: v if self.tied else self.one for k, v in answers.items()},
        }


def starts(path: Path) -> Iterator[Start]:
    """Read the active comparison independently of all outcomes."""
    for x in TABLE.iter_unpack(mapped(path)):
        yield Start(
            Entry(
                x[0],
                x[1],
                x[2],
                x[3],
                x[4],
                x[5],
                x[6],
                tuple(x[j : j + 6] for j in range(17, 41, 6)),
            ),
            x[7],
            x[8],
            x[9],
            x[10],
            x[11:17],
        )


def old(split: str, source: Path) -> Iterator[Entry]:
    """Replay the 2023 transfer anchors and ballots in their original layout."""
    s = Sites()
    target = Text(source / "prose" / split)
    for q, v, _ in ties(split):
        step = s.raw[4 * q.first + 3]
        if q.matched <= q.literal and step >= 6:
            continue
        n = target.starts[q.row] + q.cut - q.row - 3
        if tuple(target.row(q.row, q.cut)) != q.visible:
            raise ValueError("Different visible opening")
        ids = (
            int(v[key].split()[-1])
            for key in ("edge", "tie", "tie_mass", "tie_reverse")
        )
        replies = tuple(
            pad(proposal(s, j, q.visible[: q.width], post=False)[0]) for j in ids
        )
        yield Entry(
            n, q.row, q.cut, q.matched, q.c, int(v["edge"].split()[1]), step, replies
        )


def recent(split: str, data: Path, original: Path) -> Iterator[Entry]:
    """Join the intervention set with the earlier visible anchor widths."""
    sites = Matrix(data)
    choices = decisions(data / f"{split}.votes")
    d = next(choices, None)
    for b in ballots(original / f"{split}.ballots"):
        while d and d.number < b.number:
            d = next(choices, None)
        if not d or (
            d.number,
            d.row,
            d.cut,
            d.move.votes,
            d.move.index,
            d.move.tie,
        ) != (b.number, b.row, b.cut, b.top, b.sites[0], 1):
            raise ValueError("Incorrect tied opening")
        step = sites.site(b.sites[0]).step
        yield Entry(
            b.number, b.row, b.cut, d.length, d.right, b.top, step, b.replies[:4]
        )


def forecast(split: str, kind: str, dest: Path, *, legacy: bool) -> None:
    """Record the tied choices before any hidden reference is inspected."""
    source, data, earlier = directories(kind)
    pool = old(split, source) if legacy else recent(split, data, earlier)
    one = mapped(source / "prose" / "literal" / f"{split}.one")
    train = Text(source / "links" / "index")
    n = count = 0
    previous = -1
    with dest.open("wb") as f:
        for x in pool:
            q = Reply._make(RECORD.unpack_from(one, x.number * RECORD.size))
            tied = q.flags & 1
            if (
                x.number <= previous
                or q.width < x.right
                or (x.length <= q.width and x.step >= 6)
            ):
                raise ValueError("Earlier choice or anchor mismatch")
            if not q.whole or q.votes * (1 + tied) > q.sites:
                raise ValueError("Literal count mismatch")
            previous = x.number
            reply = pad(tuple(train.text[q.whole + 1 : q.whole + 7]))
            f.write(Start(x, q.width, q.sites, q.votes, tied, reply).encode())
            n += 1
            count += tied
    print(
        kind, split, "legacy" if legacy else "transfer", n, "active", count, "both tied"
    )


def publish(data: Path, folder: Path, split: str) -> None:
    """Drop an override to defer to One. Preserve all other choices verbatim."""
    rows = starts(folder / f"{split}.table")
    active = next(rows, None)
    ordinary = mapped(data / f"{split}.primary")
    with ExitStack() as stack:
        out = {
            k: stack.enter_context((folder / f"{split}.{k}").open("wb")) for k in FILES
        }
        for row in WRITTEN.iter_unpack(ordinary):
            if active is not None and active.entry.number == row[0]:
                if active.entry.answers[0] != row[1:]:
                    raise ValueError("The original override changed")
                if active.tied:
                    for name, reply in zip(
                        FILES[1:], active.entry.answers, strict=True
                    ):
                        out[name].write(WRITTEN.pack(row[0], *reply))
                active = next(rows, None)
            else:
                record = WRITTEN.pack(*row)
                for f in out.values():
                    f.write(record)
        if active is not None:
            raise ValueError("Missing original override")


def write(split: str, kind: str) -> None:
    """Check earlier fidelity and seal every new override set."""
    _, data, _ = directories(kind)
    dest = DEST if kind == "full" else DEST / kind
    dest.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=dest) as temp:
        work = Path(temp)
        table = work / f"{split}.table"
        forecast(split, kind, table, legacy=kind == "earlier")
        if kind == "full":
            publish(data, work, split)
        elif split == "dev":
            copy = work / "replay"
            forecast(split, kind, copy, legacy=False)
            if not filecmp.cmp(copy, table, shallow=False):
                raise ValueError("2023 development records do not match")
            print("Equivalent transfer records")
        for path in work.glob(f"{split}.*"):
            path.replace(dest / path.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--earlier", action="store_true")
    args = parser.parse_args()
    write(args.split, "earlier" if args.earlier else "full")
