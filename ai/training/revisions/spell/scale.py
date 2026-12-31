"""Repeat just the character-link experiment on nested fractions of training pages."""

from __future__ import annotations

import argparse
from collections import Counter
from contextlib import ExitStack
from hashlib import sha256
from pathlib import Path
from string import ascii_letters
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.revisions.spell import hidden
from ai.training.revisions.spell.columns import diverse, rule_values
from ai.training.revisions.spell.initials import reciprocal, relations, strongest
from ai.training.revisions.spell.prepare import BASE

if TYPE_CHECKING:
    from typing import TextIO

    from ai.training.revisions.spell.initials import Relation

FRACTIONS = (2048, 512, 128, 32, 8, 2, 1)
SOURCES = ("intervals", "multiple")


def sample(source: Path, folders: dict[int, Path], name: str) -> Counter[int]:
    """Make a nested series of whole-page samples without rescanning the corpus."""
    counts: Counter[int] = Counter()
    last = b""
    include: list[int] = []
    with ExitStack() as stack:
        targets = {
            d: stack.enter_context((dest / (name + ".tsv")).open("wb"))
            for d, dest in folders.items()
            if d != 1
        }
        with (source / (name + ".tsv")).open("rb") as stream:
            for row in stream:
                page = row.partition(b"\t")[0]
                if page != last:
                    u = sha256(b"spell/" + page).digest()[:4]
                    value = int.from_bytes(u, "big")
                    include = [d for d in targets if value * d < 2**32]
                    last = page
                counts[1] += 1
                for d in include:
                    counts[d] += 1
                    targets[d].write(row)
    return counts


def subset(f: Path) -> None:
    """Only the rules and masked links are needed at the smaller sizes."""
    with (f / "rules.tsv").open("w", encoding="utf-8") as out:
        for i, (r, info) in enumerate(sorted(diverse(f).items())):
            print(i, *rule_values(r), info.pages, sep="\t", file=out)
    hidden.learn(f)


def maps(folder: Path) -> dict[str, Relation]:
    """Retain each direction separately, including out-of-alphabet guesses."""
    found = hidden.Masks(folder).guesses
    exact = {
        method: {x: v[method] for x, v in found.items() if v[method]}
        for method in hidden.MASKS
    }
    for name, matrix in relations(folder).items():
        forward = strongest(matrix)
        exact[name + "_one"] = forward
        exact[name + "_mutual"] = reciprocal(forward)
    return exact


def mark(dest: TextIO, d: int, folder: Path) -> None:
    """After proposing all links, compare them with two external labels for scoring."""
    for name, edges in maps(folder).items():
        ok = bad = 0
        for a in ascii_letters:
            if a in edges:
                if a.swapcase() == edges[a]:
                    ok += 1
                else:
                    bad += 1
        matching = sum(a.casefold() == b.casefold() for a, b in edges.items())
        print(
            d,
            name,
            ok,
            bad,
            len(ascii_letters) - ok - bad,
            len(edges),
            matching,
            sep="\t",
            file=dest,
        )


def survey(source: Path) -> None:
    """Keep compact tables for the same independent continuation checks."""
    with TemporaryDirectory(dir=source) as scratch:
        folders = {d: Path(scratch) / str(d) for d in FRACTIONS}
        for folder in folders.values():
            folder.mkdir()
        counts = [sample(source, folders, key) for key in SOURCES]
        with (
            (source / "scale.tsv").open("w", encoding="utf-8") as sizes,
            (source / "orient.tsv").open("w", encoding="utf-8") as out,
        ):
            print("divide", *SOURCES, sep="\t", file=sizes)
            print(
                "divide",
                "method",
                "latin",
                "wrong",
                "skip",
                "all",
                "casefold",
                sep="\t",
                file=out,
            )
            for d, folder in folders.items():
                print(d, *(n[d] for n in counts), sep="\t", file=sizes)
                if d == 1:
                    mark(out, d, source)
                else:
                    subset(folder)
                    mark(out, d, folder)
                    dest = source / str(d)
                    dest.mkdir(exist_ok=True)
                    for key in ("rules.tsv", "hidden.tsv", "rounds.tsv"):
                        (folder / key).replace(dest / key)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("role", choices=tuple(BASE))
    args = parser.parse_args()
    survey(BASE[args.role])
