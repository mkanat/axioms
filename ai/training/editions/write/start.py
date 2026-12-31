"""Begin from Start alone. Include an independent, newly written probe set."""

from __future__ import annotations

import argparse
import subprocess
from dataclasses import dataclass
from typing import TYPE_CHECKING

from ai.training.corpus.editions.lookup import rows
from ai.training.corpus.encyclopedia import tokenize
from ai.training.editions.write.ledger import COLUMNS, METHODS, new_words, read_line
from ai.training.editions.write.run import (
    HERE,
    WIDE,
    Direction,
    compile_program,
    directions,
    text,
    training,
)

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.editions.write.ledger import Record
    from ai.training.editions.write.run import Seq


AUTHORS = ("ash", "elm", "fir", "oak")
TRANSFERS = (Direction("asv", "bsb"), Direction("bsb", "asv"))
FRESH = "probes"


def prompts() -> Iterator[tuple[str, Seq, Seq]]:
    """Read the independently authored pairs without any edition labels."""
    for name in AUTHORS:
        lines = (HERE / FRESH / f"{name}.tsv").read_text(encoding="utf-8").splitlines()
        if len(lines) != 24:
            raise ValueError("Unexpected probe count")
        for i, line in enumerate(lines, 1):
            key, older, modern = line.split("\t")
            if key != name + f"{i:02}":
                raise ValueError("Unexpected probe key")
            x = tuple(tokenize(older.casefold()).split())
            y = tuple(tokenize(modern.casefold()).split())
            if min(len(x), len(y)) < WIDE * 2:
                raise ValueError("Short authored probe")
            yield key, x, y


def probes(d: Direction) -> Iterator[tuple[int, Seq, Seq, int]]:
    """Start with no target, then supply just its six initial positions."""
    if d not in TRANSFERS:
        raise ValueError("Unsupported probe direction")
    for i, (_, x, y) in enumerate(prompts()):
        a, b = (x, y) if d == TRANSFERS[0] else (y, x)
        yield i, a, b, 0
        yield i, a, b, WIDE


def materials(d: Direction, split: str) -> Iterator[tuple[Seq, Seq]]:
    """Do not load a reference edition for the natural Start task."""
    if split == FRESH:
        for _, a, b, k in probes(d):
            yield a, b[:k]
    else:
        for r in rows(split, (d.a,)):
            yield text(r.text[d.a], words_only=False), ()


def generate(d: Direction, split: str, exe: Path) -> None:
    """Keep directions in separate processes with no exchange of spelling IDs."""
    folder = d.folder
    folder.mkdir(exist_ok=True, parents=True)
    source = training(folder, d.a, d.b, words_only=False)
    prompts_file = folder / f"{split}.start.requests"
    with prompts_file.open("w", encoding="utf-8") as stream:
        for x, p in materials(d, split):
            print(" ".join(x), " ".join(p), sep="\t", file=stream)
    with (
        prompts_file.open(encoding="utf-8") as src,
        (folder / f"{split}.start.tsv").open("w", encoding="utf-8") as output,
        (folder / f"{split}.start.log").open("w", encoding="utf-8") as log,
    ):
        subprocess.run([exe, source], stdin=src, stdout=output, stderr=log, check=True)


def starts(d: Direction, split: str) -> Iterator[Record]:
    """Reunite sealed outputs and full references."""
    examples = (
        probes(d)
        if split == FRESH
        else ((i, x, y, 0) for i, (x, y) in enumerate(d.examples(split)))
    )
    with (
        (d.folder / f"{split}.start.requests").open(encoding="utf-8") as source,
        (d.folder / f"{split}.start.tsv").open(encoding="utf-8") as product,
    ):
        if tuple(next(product).split()) != COLUMNS:
            raise ValueError("Writer has changed")
        for ex, p, q in zip(examples, source, product, strict=True):
            yield read_line(ex, q, p)


@dataclass
class Score:
    """Count full rewrites and the value of new wording."""

    all: int = 0
    first: int = 0
    six: int = 0
    enough: int = 0
    exact: int = 0
    changed: int = 0
    recovered: int = 0
    introduced: int = 0
    used: int = 0
    both: int = 0
    delivered: int = 0
    actual: int = 0
    supplied: int = 0
    remaining: int = 0
    completed: int = 0

    def add(self, t: Record, p: Seq) -> None:
        """Mark actual and requested changes separately."""
        v = t.actual
        ok = v == p
        required = len(new_words(v, t.x, t.prefix))
        issued = len(new_words(p, t.x, t.prefix))
        changed = t.x[t.q :] != v[:-1]
        self.all += 1
        self.first += v[:1] == p[:1]
        self.enough += len(v) > WIDE
        self.six += len(v) > WIDE and v[:WIDE] == p[:WIDE]
        self.exact += ok
        self.changed += changed
        self.recovered += ok and changed
        self.introduced += required > 0
        self.used += ok and required > 0
        self.both += required >= 2
        self.delivered += ok and required >= 2
        self.actual += issued > 0
        self.supplied += issued >= 2
        if not t.q and len(t.y) >= WIDE * 2:
            self.remaining += 1
            self.completed += v[WIDE:] == p[WIDE:]


def evaluate(d: Direction, split: str) -> None:
    """Report the full utterance counts, including punctuation and End."""
    table: dict[tuple[int, str], Score] = {}
    for t in starts(d, split):
        for method, p in zip(METHODS, t.answers, strict=True):
            table.setdefault((t.q, method), Score()).add(t, p)
    for (cut, method), s in table.items():
        print(d.name, cut, method, *vars(s).values(), sep="\t", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["write", "score"])
    parser.add_argument("split", choices=["dev", "test", FRESH])
    opt = parser.parse_args()
    tasks = (
        TRANSFERS
        if opt.split == FRESH
        else tuple(directions(None, None, 1, words_only=False))
    )
    if opt.action == "write":
        executable = compile_program()
        for job in tasks:
            print(job.name, flush=True)
            generate(job, opt.split, executable)
    else:
        print("direction", "cut", "method", *vars(Score()), sep="\t")
        for job in tasks:
            evaluate(job, opt.split)
