"""Pose the same training questions for every author opportunity and free repeat."""

from __future__ import annotations

from collections import Counter, defaultdict
from itertools import chain
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.combined.run import stamp
from ai.training.prose.free.continue_text import writers
from ai.training.prose.free.echo.natural.cases import (
    LAST,
    ask,
    pairs,
    possible,
    supplied,
)
from ai.training.prose.free.metrics import LIMIT, prefix, reference, repeated
from ai.training.prose.free.sample import GROUPS, read
from ai.training.prose.free.score import Score, check, load, write

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path
    from typing import BinaryIO

    from ai.training.prose.free.echo.natural.cases import Flags, Pair
    from ai.training.prose.free.sample import Opening
    from ai.training.prose.free.score import Panels
    from ai.training.prose.live.names import Words


def markers(base: Path, split: str) -> set[int]:
    """Read literal marker spellings in the shared case-folded order."""
    punctuation = {b"{\n", b"}\n", b"|\n", b"\\\n"}
    with (
        (base / "links" / "index" / "words").open("rb") as known,
        (base / "prose" / split / "new").open("rb") as extra,
    ):
        return {i for i, w in enumerate(chain(known, extra)) if w in punctuation}


class Author(NamedTuple):
    """Metadata for a single training question, independent of the scanner."""

    page: int
    row: int
    kind: str
    clear: int
    letters: int
    start: int
    d: int
    available: int
    matched: int
    head: int

    @classmethod
    def parse(cls, line: str) -> Author:
        """Restore an author opportunity from the local ledger."""
        page, row, kind, *rest = line.split()
        return cls(int(page), int(row), kind, *map(int, rest))


class Corpus:
    """One split of the authors' text, with paragraph and article boundaries."""

    def __init__(self, base: Path, split: str) -> None:
        """Use the same row overlap flags as the free writer evaluation."""
        self.book = Score(base, split)
        self.markers = markers(base, split)
        self.letters = (base / "prose" / split / "letters").read_bytes()

    def words(self, r: int) -> Words:
        """Read one complete real paragraph."""
        t = self.book
        return tuple(t.words[t.starts[r] : t.starts[r + 1] - 1])

    def kind(self, row: Words) -> str:
        """Assign an evaluation stratum to the original paragraph."""
        if not self.markers.isdisjoint(row):
            return "marker"
        if 2 * sum(self.letters[x] for x in row) < len(row):
            return "sparse"
        return "plain"

    def letters_in(self, m: Pair) -> int:
        """Count alphabetic positions in G."""
        return sum(self.letters[x] for x in m.proposed[:6])

    def article(self, q: Opening) -> tuple[Words, ...]:
        """End the supplied text exactly at the original cut."""
        r = q.row
        while r and self.book.pages[r - 1] == q.page:
            r -= 1
        return (
            *(self.words(j) for j in range(r, q.row)),
            self.words(q.row)[: q.cut],
        )

    def authors(self, folder: Path, questions: BinaryIO) -> None:
        """Keep all row lengths for unconditional counts, then every opportunity."""
        lengths: dict[str, Counter[int]] = defaultdict(Counter)
        pages: dict[str, set[int]] = defaultdict(set)
        with (folder / "authors.tsv").open("w", encoding="ascii") as out:
            for r, page in enumerate(self.book.pages):
                row = self.words(r)
                kind = self.kind(row)
                clear = not any(self.book.overlap[2 * r : 2 * r + 2])
                groups = ["all", kind]
                if clear and kind == "plain":
                    groups.append("clear_plain")
                for tag in groups:
                    lengths[tag][len(row)] += 1
                    pages[tag].add(page)
                for m in pairs(row):
                    a = Author(
                        page,
                        r,
                        kind,
                        int(clear),
                        self.letters_in(m),
                        m.start,
                        m.d,
                        m.available,
                        m.matched,
                        int(m.head),
                    )
                    print(*a, sep="\t", file=out)
                    ask(questions, m.proposed)
        totals: Panels = {}
        distance: Panels = {}
        for tag, sizes in lengths.items():
            totals[(tag,)] = Counter(
                articles=len(pages[tag]),
                paragraphs=sizes.total(),
                positions=sum(n * size for size, n in sizes.items()),
                possible=sum(n * possible(size) for size, n in sizes.items()),
            )
            for d in range(1, LAST + 1):
                distance[(tag, str(d))] = Counter(
                    possible=sum(n * max(0, size - d - 5) for size, n in sizes.items())
                )
        write(totals, folder / "base.tsv", ("scope",))
        write(distance, folder / "opportunities.tsv", ("scope", "d"))


def compare(c: Counter[str], row: Words, goal: Words, gs: list[Pair]) -> list[Pair]:
    """Compare a full real answer with its author, then through their common length."""
    events = [m for m in pairs(row) if m.available == 6]
    ms = [m for m in events if m.matched == 6]
    n = min(len(row), len(goal))
    a = sum(m.start + 6 <= n for m in ms)
    b = sum(m.start + 6 <= n for m in gs)
    if bool(ms) != repeated(row) or bool(gs) != repeated(goal):
        raise ValueError("Different free repeat count")
    c.update(
        drafts=1,
        positions=len(row),
        possible=possible(len(row)),
        repeated=int(bool(ms)),
        pairs=len(ms),
        disjoint_three=sum(m.d >= 6 for m in events),
        disjoint_five=sum(m.d >= 6 and m.matched >= 5 for m in events),
        disjoint_six=sum(m.d >= 6 for m in ms),
        common_positions=n,
        common_possible=possible(n),
        common_pairs=a,
        author_pairs=b,
        both=int(bool(a and b)),
        writer_only=int(bool(a and not b)),
        author_only=int(bool(b and not a)),
    )
    return ms


def issued(
    corpus: Corpus, inputs: Path, methods: list[str]
) -> Iterator[tuple[str, Opening, Words, dict[str, Words]]]:
    """Check the input hashes, request IDs and availability of all replies."""
    for sample in sorted(GROUPS):
        panel = inputs / sample
        check(panel)
        trials = {tag: load(panel, tag) for tag in methods}
        for q in read(panel / "openings.tsv"):
            row = corpus.words(q.row)
            if (
                corpus.book.pages[q.row] != q.page
                or q.n != corpus.book.starts[q.row] + q.cut - q.row - 3
                or not 1 <= q.cut <= len(row)
            ):
                raise ValueError("Invalid opening")
            bodies = {"author": reference(row[q.cut : q.cut + LIMIT]).words}
            for tag, trial in trials.items():
                request, result = next(trial)
                if request != q.n:
                    raise ValueError("Different opening")
                bodies[tag] = result.words
            yield sample, q, row, bodies
        if any(next(it, None) is not None for it in trials.values()):
            raise ValueError("Surplus drafts")


def record_panel(
    corpus: Corpus, inputs: Path, folder: Path, questions: BinaryIO, methods: list[str]
) -> None:
    """Count the original sealed drafts, including drafts with no repeated six."""
    counts: Panels = defaultdict(Counter)
    with (folder / "drafts.tsv").open("w", encoding="ascii") as out:
        for sample, q, row, bodies in issued(corpus, inputs, methods):
            goal = bodies["author"]
            kind = corpus.kind(row)
            gs = [m for m in pairs(goal) if m.matched == 6]
            seen: dict[Words, Flags] = {}
            older: tuple[Words, ...] = ()
            for tag, body in sorted(bodies.items()):
                ms = compare(counts[(sample, tag)], body, goal, gs)
                if not ms:
                    continue
                if not older:
                    older = corpus.article(q)
                match = prefix(body, goal)
                for m in ms:
                    if m.proposed not in seen:
                        seen[m.proposed] = supplied(older, m.proposed)
                    print(
                        sample,
                        q.n,
                        tag,
                        m.start,
                        m.d,
                        kind,
                        corpus.letters_in(m),
                        int(m.start + 6 <= match),
                        *map(int, seen[m.proposed]),
                        sep="\t",
                        file=out,
                    )
                    ask(questions, m.proposed)
    write(counts, folder / "panels.tsv", ("sample", "method"))


def gather(base: Path, split: str, folder: Path, *, pilot: bool) -> None:
    """Keep the scanner's input separate from the observed texts."""
    inputs = base / "prose" / "free" / split
    stamp([inputs / g / "issued.sha256" for g in GROUPS], folder / "inputs.sha256")
    corpus = Corpus(base, split)
    methods = [w.name for w in writers(pilot=pilot)]
    with (folder / "questions").open("wb") as questions:
        corpus.authors(folder, questions)
        record_panel(corpus, inputs, folder, questions, methods)
