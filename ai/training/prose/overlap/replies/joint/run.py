"""Ask joint-position questions about competing writer replies after the fact."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from struct import Struct
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT
from ai.training.prose.overlap.audit import numbers
from ai.training.prose.overlap.collections.run import CROSS, new
from ai.training.prose.overlap.pairs.audit import FIELDS, complete, read
from ai.training.prose.overlap.pairs.compare import ACROSS, IDENTITY, score
from ai.training.prose.overlap.pairs.prepare import CUT, SIX, TAGS
from ai.training.prose.overlap.replies.groups import directory, ledgers
from ai.training.prose.overlap.replies.report import prefix
from ai.training.prose.overlap.run import compile_scan

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.prose.overlap.pairs.audit import Answer
    from ai.training.prose.overlap.replies.exposure import Ledger


FIRST = tuple(ACROSS[i] for i in (0, 1, 3, 6, 10))
META = Struct("<12I")


class Reply(NamedTuple):
    """Six proposed positions with their earlier signed observations."""

    words: Answer
    cells: Answer

    def crossing(self) -> bool:
        """Require every signed pair across the cut."""
        return score(self.cells[15:], ACROSS)[0] == 15

    def first(self) -> bool:
        """Require the five signed positions using the first proposed Mass only."""
        return score(self.cells[15:], FIRST)[0] == 5

    def inside(self) -> bool:
        """Require all fifteen interior pairs."""
        return score(self.cells[:15], IDENTITY)[0] == 15


class Opening(NamedTuple):
    """The three reply streams, inherited evaluation tags and width."""

    cut: Answer
    tag: Answer
    author: Reply
    emitted: Reply
    fallback: Reply
    width: int
    seen: int

    def complete(self) -> bool:
        """All three streams have six real positions available."""
        return all(
            complete(q.words) for q in (self.author, self.emitted, self.fallback)
        )

    def distinct(self) -> bool:
        """Compare distinct real writer replies."""
        return self.emitted.words != self.fallback.words

    def author_panel(self) -> bool:
        """Test eligibility for the stronger comparison after both writers qualify."""
        return (
            self.width < 5
            and new(self.tag)
            and self.author.words not in {self.emitted.words, self.fallback.words}
            and self.author.crossing()
            and all(q.inside() for q in (self.author, self.emitted, self.fallback))
        )


class Case(NamedTuple):
    """One eligible question. Comparisons keep their writer, index and cut ID."""

    method: int
    index: int
    request: int
    sparse: int
    short: int
    novel: int
    first: int
    lexical: int
    full: int
    comparison: int
    own: int
    other: int

    def n(self) -> int:
        """Count both writers and the optional author comparison."""
        return 2 + self.comparison


def case(method: int, index: int, item: Opening, letters: bytes) -> Case | None:
    """Mark the comparison panels before searching for any triple."""
    a, e, f = item.author, item.emitted, item.fallback
    if not (item.complete() and item.distinct() and e.first() and f.first()):
        return None
    first = e.words[0] != f.words[0]
    full = e.crossing() and f.crossing()
    if not (first or full):
        return None
    lexical = all(
        letters[x] for x in (*item.cut[-5:], a.words[0], e.words[0], f.words[0])
    )
    return Case(
        method,
        index,
        item.cut[0],
        item.cut[3],
        item.width < 5,
        not item.seen,
        first,
        lexical,
        full,
        full and item.author_panel(),
        prefix(a.words, e.words),
        prefix(a.words, f.words),
    )


def records(work: Path, fallback: str) -> Iterator[Opening]:
    """Read the existing after-writing measures in request order."""

    def responses(name: str) -> Iterator[Reply]:
        words = read(SIX, work / name)
        cells = read(FIELDS, work / (name + ".cells"))
        for q, m in zip(words, cells, strict=True):
            yield Reply(q, m)

    if not fallback.startswith("one_"):
        raise ValueError("Expected a one-site comparison")
    for cut, tag, a, e, f, w, seen in zip(
        read(CUT, work / "cuts"),
        read(TAGS, work / "tags"),
        responses("author"),
        responses("emitted"),
        responses(fallback),
        numbers(work / "one.widths")[::7],
        numbers(work / "emitted.six"),
        strict=True,
    ):
        yield Opening(cut, tag, a, e, f, w, seen)


def sources(base: Path, split: str) -> list[tuple[Ledger, Path]]:
    """Identify the three primary ledgers and the two selective returns."""
    result = []
    names = ("returns", "history", "opening", "support_whole", "support_column")
    for batch in ("primary", "support"):
        group = ledgers(base, split, batch)
        for source in group:
            if source.name in names:
                result.append((source, directory(base, split, group) / source.name))
    if tuple(source.name for source, _ in result) != names:
        raise ValueError("Missing or reordered ledger")
    return result


def prepare(methods: list[tuple[Ledger, Path]], letters: bytes, stage: Path) -> None:
    """Give the existing three-position search a row for each selected reply."""
    print("ledger sampled real distinct eligible first whole author", flush=True)
    with (
        (stage / "groups").open("wb") as meta,
        (stage / "cross").open("wb") as cross,
        (stage / "orders").open("wb") as inside,
    ):
        for i, (source, path) in enumerate(methods):
            n = real = distinct = eligible = first = whole = author = 0
            for j, item in enumerate(records(path, source.fallback)):
                n += 1
                real += item.complete()
                distinct += item.complete() and item.distinct()
                question = case(i, j, item, letters)
                if question:
                    eligible += 1
                    first += question.first
                    whole += question.full
                    author += question.comparison
                    meta.write(META.pack(*question))
                    rows = (item.emitted, item.fallback, item.author)
                    for reply in rows[: question.n()]:
                        cross.write(CROSS.pack(*item.cut[-5:], *reply.words[:5]))
                        inside.write(SIX.pack(*reply.words))
            print(
                source.name,
                n,
                real,
                distinct,
                eligible,
                first,
                whole,
                author,
                flush=True,
            )


def run(root: Path, split: str) -> None:
    """Use the same simultaneous observation search as for author exchanges."""
    base = root / "prose"
    output = base / "overlap" / "replies" / "joint" / split
    output.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as temp:
        stage = Path(temp)
        (stage / "collections").mkdir()
        prepare(sources(base, split), (base / split / "letters").read_bytes(), stage)
        subprocess.run(
            [
                compile_scan("collections/observe", stage),
                root / "links" / "index" / "text",
                stage,
            ],
            check=True,
        )
        for path in stage.iterdir():
            if path.is_file():
                path.replace(output / path.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    args = parser.parse_args()
    run(ROOT, args.split)
