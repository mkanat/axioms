"""Check issued drafts and align them with the actual supplied and training positions."""

from __future__ import annotations

import hashlib
import struct
import subprocess
from contextlib import ExitStack
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import mapped
from ai.training.prose.free.continue_text import writers
from ai.training.prose.free.reading.material import LIMIT, SHORT, Answer, Corpus
from ai.training.prose.free.sample import GROUPS, read
from ai.training.prose.run import compile_program

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path
    from typing import BinaryIO, TextIO

    from ai.training.prose.free.continue_text import Writer
    from ai.training.prose.free.reading.material import Words
    from ai.training.prose.free.sample import Opening


class Step(NamedTuple):
    """Actual positions taken from one decision, including any End."""

    offset: int
    via: str
    origin: int
    width: int
    taken: int


class Match(NamedTuple):
    """Maximum suffix ending at a witness, and maximum just before End."""

    width: int
    site: int
    terminal: int


class Row(NamedTuple):
    """Three independent searches. Only the training query includes the opening."""

    train: Match
    earlier: Match
    prefix: Match

    def greatest(self) -> int:
        """Longest ending witnessed anywhere among T, E and P."""
        return max(self.train.width, self.earlier.width, self.prefix.width)

    @classmethod
    def load(cls, stream: BinaryIO) -> Row:
        """Read one emitted row by exact size."""
        a, b, c, d, e, f, g, h, i = RECORD.unpack(stream.read(RECORD.size))
        if not (c <= a and f <= d and not i):
            raise ValueError("Impossible terminal witness")
        return cls(Match(a, b, c), Match(d, e, f), Match(g, h, i))


RECORD = struct.Struct("<9I")
type Evidence = tuple[Row, ...]


class Trace(NamedTuple):
    """An issued draft and its evidence indexed by number of real words so far."""

    answer: Answer
    steps: tuple[Step, ...]
    rows: Evidence

    def validate(self, method: str) -> None:
        """Cross-check widths in the decision logs and both literal One invariants."""
        for d in self.steps:
            if self.rows[d.offset].train.width != d.width:
                raise ValueError(("Wrong realignment", method, d, self.rows[d.offset]))
        if method in {"one1", "one6"}:
            initial = self.rows[0].train.width
            if not initial:
                if self.answer != Answer((), "abstain"):
                    raise ValueError("One wrote without a witness")
                return
            match = self.rows[-1].train
            width = match.terminal if self.answer.stop == "End" else match.width
            if width != initial + len(self.answer.words):
                raise ValueError(("One broke its alignment", self))


class Question(NamedTuple):
    """The disjoint panel assignment and supplied opening."""

    group: str
    opening: Opening
    answers: dict[str, Answer]

    def unique(self) -> Iterator[Words]:
        """Keep one search per distinct sequence of real Masses."""
        yield from dict.fromkeys(a.words for a in self.answers.values())


def verify(folder: Path, methods: list[Writer]) -> None:
    """Check every file against the seal written before scoring."""
    paths = {folder / "openings.tsv"}
    for w in methods:
        paths.update([folder / f"{w.name}.tsv", folder / f"{w.name}.steps.tsv"])
    stamp = (folder / "issued.sha256").read_text(encoding="utf-8").splitlines()
    expected = {}
    for p in paths:
        with p.open("rb") as stream:
            expected[str(p)] = hashlib.file_digest(stream, "sha256").hexdigest()
    if len(stamp) != len(paths) or any(
        expected.pop(path, None) != sha
        for sha, path in (s.split("  ", 1) for s in stamp)
    ):
        raise ValueError(("Missing or changed issued answers", folder))


def steps(stream: TextIO, q: Opening, a: Answer, w: Writer) -> tuple[Step, ...]:
    """Read exactly the decisions underlying a draft and verify their commitments."""
    parts = []
    actual = a.words + ((0,) if a.stop == "End" else ())
    offset = 0
    while True:
        line = stream.readline().rstrip("\n").split("\t")
        n, at, via, origin, width, _, _, used, reply = line
        d = Step(int(at), via, int(origin), int(width), int(used))
        proposed = tuple(map(int, reply.split()))
        taken = proposed[: min(w.stride, LIMIT - offset)]
        if int(n) != q.n or d.offset != offset:
            raise ValueError(("Unexpected decision address", line, q))
        if (
            len(proposed) > SHORT
            or 0 in proposed[:-1]
            or d.taken != len(taken)
            or taken != actual[offset : offset + d.taken]
        ):
            raise ValueError(("Not the issued draft", q, a, w, d))
        parts.append(d)
        offset += d.taken
        if not taken:
            if offset != len(actual) or a.stop != "abstain":
                raise ValueError(("Unexpected abstention", q))
            break
        if offset == len(actual) and a.stop != "abstain":
            break
    return tuple(parts)


class Book(Corpus):
    """Score only after the three writing panels are sealed."""

    def __init__(self, base: Path, split: str, *, pilot: bool) -> None:
        """Open the already-issued ledgers and independent controls."""
        self.methods = writers(pilot=pilot)
        self.base = base
        self.split = split
        self.folder = base / "prose" / "free" / split
        for group in GROUPS:
            verify(self.folder / group, self.methods)
        super().__init__(base, split)
        self.one = memoryview(mapped(base / "prose" / "literal" / f"{split}.one")).cast(
            "I"
        )
        self.six = memoryview(mapped(base / "prose" / "overlap" / f"{split}.six")).cast(
            "I"
        )

    def questions(self) -> Iterator[Question]:
        """Walk through each opening in exactly the same order as issuance."""
        for group in GROUPS:
            folder = self.folder / group
            with ExitStack() as stack:
                drafts = {
                    w.name: stack.enter_context(
                        (folder / f"{w.name}.tsv").open(encoding="ascii")
                    )
                    for w in self.methods
                }
                last = -1
                for q in read(folder / "openings.tsv"):
                    if q.page <= last:
                        raise ValueError(("Article order", q))
                    last = q.page
                    answers = {"author": self.author(q)}
                    for method, stream in drafts.items():
                        n, stop, text = stream.readline().rstrip("\n").split("\t")
                        if int(n) != q.n:
                            raise ValueError(("Wrong opening", q, n, method))
                        a = Answer(tuple(map(int, text.split())), stop)
                        a.parse_check()
                        answers[method] = a
                    yield Question(group, q, answers)
                if any(s.readline() for s in drafts.values()):
                    raise ValueError("Excess answers")

    def align(self, stage: Path) -> None:
        """Gather actual answers and search without scanning all training positions."""
        bodies, result = stage / "bodies", stage / "records"
        with bodies.open("w", encoding="ascii") as out:
            for panel in self.questions():
                q = panel.opening
                choices = list(panel.unique())
                print(q.row, q.cut, len(choices), file=out)
                for words in choices:
                    print(len(words), *words, file=out)
        binary = compile_program("free/sources/align")
        subprocess.run([binary, self.base, self.split, bodies, result], check=True)

    def check_author(self, q: Opening, rows: Evidence) -> None:
        """Check every cut against two independently prepared searches."""
        for k, r in enumerate(rows):
            if self.one[8 * (q.n + k)] != r.train.width:
                raise ValueError(("Author literal search disagrees", q, k, r))
            if k >= SHORT:
                marker = self.six[q.n + k - SHORT]
                if marker == 2**32 - 1 or bool(marker) != (r.train.width >= SHORT):
                    raise ValueError(("Author six lookup disagrees", q, k, r))

    def traces(self, stage: Path) -> Iterator[tuple[Question, dict[str, Trace]]]:
        """Associate the witnesses of all drafts with the actual decision traces."""
        with ExitStack() as stack, (stage / "records").open("rb") as records:
            logs = {
                (g, w.name): stack.enter_context(
                    (self.folder / g / f"{w.name}.steps.tsv").open(encoding="ascii")
                )
                for g in GROUPS
                for w in self.methods
            }
            for panel in self.questions():
                q = panel.opening
                first = Row.load(records)
                found: dict[Words, Evidence] = {}
                for words in panel.unique():
                    path = (first, *(Row.load(records) for _ in words))
                    for i in range(1, len(path)):
                        if any(
                            cur.width > prev.width + 1
                            for prev, cur in zip(path[i - 1], path[i], strict=True)
                        ):
                            raise ValueError(("Impossible suffix", q, i))
                    found[words] = path
                author = panel.answers["author"]
                self.check_author(q, found[author.words])
                drafts = {"author": Trace(author, (), found[author.words])}
                for w in self.methods:
                    a = panel.answers[w.name]
                    log = steps(logs[(panel.group, w.name)], q, a, w)
                    t = Trace(a, log, found[a.words])
                    t.validate(w.name)
                    drafts[w.name] = t
                yield panel, drafts
            if records.read(1) or any(log.readline() for log in logs.values()):
                raise ValueError("Excess witness records or decisions")
