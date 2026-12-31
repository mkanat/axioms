"""Ask only about earlier positions and write all decisions with the markers masked."""

from __future__ import annotations

import argparse
import subprocess
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import Articles
from ai.training.corpus.revisions.audit import SAMPLES, sample
from ai.training.corpus.revisions.locate import Writer, questions
from ai.training.corpus.revisions.prepare import DEST as BASE

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.corpus.revisions.audit import Source
    from ai.training.corpus.revisions.controls import Location, Paragraph

DEST = BASE / "locations"
HERE = Path(__file__).parent
SCOPE = ("full", "leads", "pilot")
METHODS = (
    "start",
    "end",
    *tuple(
        name + suffix
        for name in (
            "triple",
            "ordinal",
            "seed",
            "one",
            "two",
            "last",
            "forward",
            "backward",
            "blind",
            "rotated",
            "sides",
            "late_seed",
            "late",
        )
        for suffix in ("", "_agree")
    ),
)
type Numbers = tuple[int, ...]
type Pairs = tuple[tuple[int, int], ...]


class Task(NamedTuple):
    """One pair of paragraphs. Old row, new row or -1 and strict gate are audit fields."""

    old: int
    new: int
    strict: int
    x: Numbers
    y: Numbers
    queries: Numbers
    seeds: Pairs
    triples: Pairs

    def line(self) -> str:
        """Serialize local IDs, visible origins and the list of positions to project."""
        fields = (
            self.old,
            self.new,
            self.strict,
            len(self.x),
            len(self.y),
            len(self.queries),
            len(self.seeds),
            len(self.triples),
            *self.x,
            *self.y,
            *self.queries,
            *(v for edge in (*self.seeds, *self.triples) for v in edge),
        )
        return " ".join(map(str, fields)) + "\n"


def symbols(ids: dict[str, int], row: Paragraph) -> Numbers:
    """Zero bars a hidden position from any alignment. Other numbers test equality."""
    return tuple(
        0 if word.startswith("\0") else ids.setdefault(word, len(ids) + 1)
        for word in row
    )


def selected(source: Source, scope: str) -> Iterator[Location]:
    """Give every eligible prompt a turn even if its word disappeared."""
    for i, p in questions(source.x):
        if scope != "leads" or not i:
            yield i, p


def jobs(source: Source, scope: str) -> Iterator[Task]:
    """Hand only the two masked paragraphs and visible pairings to the writer."""
    reader = Writer(source.x, source.y)
    positions: dict[int, list[int]] = defaultdict(list)
    for i, p in selected(source, scope):
        positions[i].append(p)
    for i, at in positions.items():
        best = reader.rows.pick(i).row
        j = 0 if scope == "leads" else best
        strict = int(j == best and reader.rows.assess(i) == "retained")
        ids: dict[str, int] = {}
        yield Task(
            source.old + i,
            source.new + j if j >= 0 else -1,
            strict,
            symbols(ids, reader.x[i]),
            symbols(ids, reader.y[j]) if j >= 0 else (),
            tuple(at),
            tuple(reader.words.get((i, j), ())),
            tuple(reader.triples.get((i, j), ())),
        )


def pages(split: str, scope: str) -> Iterator[Source]:
    """Read every shared page or the earlier deterministic audit sample."""
    divisor = SAMPLES[split] if scope == "pilot" else 1
    yield from sample(split, Articles(split), divisor)


def base(split: str, scope: str) -> Path:
    """Use separate result directories for the unfiltered leads and all positions."""
    if split not in {"dev", "test"} or scope not in SCOPE:
        raise ValueError("Unexpected panel")
    work = DEST / split / scope
    work.mkdir(parents=True, exist_ok=True)
    return work


def write_jobs(work: Path, split: str, scope: str) -> None:
    """Publish the local inputs before any scoring or release of hidden words."""
    total = count = 0
    with TemporaryDirectory(dir=work) as folder:
        temp = Path(folder) / "requests"
        with temp.open("w", encoding="ascii") as output:
            for source in pages(split, scope):
                for item in jobs(source, scope):
                    total += len(item.queries)
                    count += 1
                    output.write(item.line())
        temp.replace(work / "requests")
    print(count, "queries by paragraph,", total, "by occurrence", flush=True)


def issue(work: Path) -> None:
    """Use a standalone C++ program with only the prepared request stream."""
    with TemporaryDirectory(dir=work) as folder:
        command = Path(folder) / "assign"
        result = Path(folder) / "positions"
        subprocess.run(
            [
                "g++",
                "-O3",
                "-std=c++20",
                "-Wextra",
                "-Wall",
                "-Werror",
                HERE / "locate.cpp",
                "-o",
                command,
            ],
            check=True,
        )
        subprocess.run([command, work / "requests", result], check=True)
        result.replace(work / "positions")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--scope", choices=SCOPE, default="full")
    args = parser.parse_args()
    root = base(args.split, args.scope)
    write_jobs(root, args.split, args.scope)
    issue(root)
