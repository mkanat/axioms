"""Issue replies from visible openings only. Keep scoring in a separate pass."""

from __future__ import annotations

import argparse
from array import array
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.spell.answer import METHODS, Reader, request
from ai.training.revisions.spell.echo import EXTRA, NAMES
from ai.training.revisions.spell.initials import SIGNALS, STRINGS
from ai.training.revisions.spell.prefix import Cursor
from ai.training.revisions.spell.prepare import BASE, DATA, SOURCE
from ai.training.revisions.spell.seams import JOIN, SPLIT, Spaces

if TYPE_CHECKING:
    from typing import TextIO

    from ai.training.revisions.spell.answer import Changes, Transfer
    from ai.training.revisions.spell.initials import Follow
    from ai.training.revisions.spell.spelling import Words

ACTIVE = 1 << 31
ECHO = (*NAMES, *EXTRA)
SPLITS = ("pilot", "dev", "test")
SETS = ("leads", "pairs")


class Files(NamedTuple):
    """Every issued opening has one copy origin and at most two special replies."""

    source: Path
    catalog: Path
    dest: Path


def files(split: str, kind: str) -> Files:
    """Separate the pilot from both sets of scored pages."""
    pilot = split == "pilot"
    source = (
        BASE["pilot"] / (kind + ".tsv") if pilot else SOURCE / f"{split}.{kind}.tsv"
    )
    return Files(
        source, BASE["pilot" if pilot else "train"], DATA / (split + "." + kind)
    )


def origin(c: Cursor) -> int:
    """Give the absolute index within the old paragraph, plus one. Zero abstains."""
    s = c.site
    if s.pos + 1 >= ACTIVE:
        raise ValueError("Paragraph too long")
    if not s.width and not s.beginning:
        return 0
    return (s.pos + 1) | (ACTIVE if s.anchored else 0)


def first(c: Cursor, t: Transfer) -> list[str | int]:
    """Record the candidate and each independent decision to use it."""
    m = t.motion
    return [
        c.site.pos,
        m.prior.a.i,
        m.prior.a.j,
        m.prior.observed,
        m.prior.at,
        m.prior.a.x,
        m.prior.a.y,
        m.x,
        m.y,
        m.at,
        m.letters,
        m.words,
        m.mirror,
        "".join(str(int(t.methods[label])) for label in ECHO),
    ]


def later(c: Cursor, p: str, a: Changes) -> list[str | int]:
    """Store every proposed spelling and how many earlier words it takes."""
    return [
        c.site.pos,
        p,
        int(bool(a.direct)),
        len(a.observed),
        int(bool(a.earlier)),
        *(str(a.methods[label].take) + a.methods[label].write for label in METHODS),
    ]


def next_word(f: Follow) -> list[str | int]:
    """Give the position after the observed change and every decision there."""
    return [
        f.pos,
        f.before,
        f.after,
        f.moves.answer if f.moves else "",
        "".join(str(int(f.moves.signals[k])) for k in SIGNALS) if f.moves else "",
        *(f.runs[k] for k in STRINGS),
    ]


class Books(NamedTuple):
    """Direct each answer into the proper ordered ledger."""

    boundary: TextIO
    partial: TextIO
    initial: TextIO
    join: TextIO
    split: TextIO
    carry: TextIO


class Writer:
    """Keep current and earlier answers separate even at the same word position."""

    def __init__(self, data: Reader, books: Books) -> None:
        """No title, revision date or alignment metadata is available."""
        self.data = data
        self.books = books
        self.spaces = Spaces(data)

    def _typed(self, c: Cursor, r: int, j: int, p: str) -> None:
        a = self.data.after(c, p)
        print(r, j, *later(c, p, a), sep="\t", file=self.books.partial)
        if join := self.spaces.join(c, p, a):
            print(r, j, *join.record(c.site.pos, JOIN), sep="\t", file=self.books.join)

    def _carry(self, c: Cursor, r: int, j: int, word: str) -> None:
        i = c.site.pos
        if c.site.anchored and i < len(c.old) and (x := c.old[i]) != word:
            print(
                r,
                j + 1,
                i + 1,
                int(len(x) == len(word)),
                int(x[1:] == word[1:]),
                sep="\t",
                file=self.books.carry,
            )

    def paragraph(self, r: int, old: Words, current: Words) -> array[int]:
        """Call the writer before appending the next observed word."""
        c = Cursor(old)
        table = array("I")
        for j, word in enumerate((*current, "")):
            table.append(origin(c))
            if c.history and (t := self.data.boundary(c)):
                print(r, j, *first(c, t), sep="\t", file=self.books.boundary)
            if p := request(c, word):
                self._typed(c, r, j, p)
            if word:
                self._carry(c, r, j, word)
                if f := self.data.initials.after(c, word):
                    print(r, j + 1, *next_word(f), sep="\t", file=self.books.initial)
                if split := self.spaces.split(c, word):
                    print(
                        r,
                        j + 1,
                        *split.record(c.site.pos, SPLIT),
                        sep="\t",
                        file=self.books.split,
                    )
                c.append(word)
        return table


def run(paths: Files) -> None:
    """Publish the files together after writing the last position."""
    data = Reader(paths.catalog)
    paths.dest.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=paths.dest) as scratch:
        out = Path(scratch)
        with (
            paths.source.open(encoding="utf-8") as src,
            (out / "boundary.tsv").open("w", encoding="utf-8") as a,
            (out / "partial.tsv").open("w", encoding="utf-8") as b,
            (out / "initial.tsv").open("w", encoding="utf-8") as c,
            (out / "join.tsv").open("w", encoding="utf-8") as d,
            (out / "split.tsv").open("w", encoding="utf-8") as e,
            (out / "carry.tsv").open("w", encoding="utf-8") as f,
            (out / "origins").open("wb") as records,
        ):
            writer = Writer(data, Books(a, b, c, d, e, f))
            for r, row in enumerate(src):
                *_, old, current = row.rstrip("\n").split("\t")
                table = writer.paragraph(r, tuple(old.split()), tuple(current.split()))
                if table.itemsize != 4:
                    raise ValueError("Use four-byte integers")
                table.tofile(records)
        for item in out.iterdir():
            item.replace(paths.dest / item.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=SPLITS)
    parser.add_argument("kind", choices=SETS)
    args = parser.parse_args()
    run(files(args.split, args.kind))
