"""Write an answer by observing order between complete shared Collections."""

from __future__ import annotations

import argparse
import json
import subprocess
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple, Self

from ai.training.inquiries.data import ROOT, Example, Prompt, fold, tokenize, training

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from types import TracebackType
    from typing import IO

    from ai.training.inquiries.data import Words

HERE = Path(__file__).parent
WORK = ROOT / "move"
METHODS = (
    "cross",
    "same",
    "changed",
    "flipped",
    "ignored",
    "mirror",
    "positions",
    "literal",
    "stretch",
    "shuffle",
    "balanced",
    "balanced_flipped",
    "last",
    "last_flipped",
    "unique",
    "unique_flipped",
    "unique_last",
    "unique_last_flipped",
)
SHIFTS = {"before": -1, "after": 1}


class Training(NamedTuple):
    """Count observations of each type in the archive."""

    passages: int
    examples: int
    absent: int
    multiple: int
    shifted: int
    sites: int
    shuffled_sites: int


class Counts(NamedTuple):
    """Record available evidence before selecting a winner."""

    pairs: int
    comparable: int
    unique: int
    direct: int
    opposite: int
    unique_direct: int
    unique_opposite: int


class Choice(NamedTuple):
    """Retain the exact position, two orders and one strongest source witness."""

    start: int
    width: int
    matched: int
    unmatched: int
    edges: int
    covered: int
    passages: int
    ties: int
    best: int
    aq: int
    ap: int
    aw: int
    bq: int
    bp: int
    bw: int
    paragraph: int
    example: int
    location: int
    length: int
    old_aq: int
    old_ap: int
    old_aw: int
    old_bq: int
    old_bp: int
    old_bw: int

    def words(self, p: Words, delta: int = 0) -> Words:
        """Return a complete answer, including the case observed in the passage."""
        i = self.start + delta
        if i < 0 or i + self.width > len(p):
            if not delta:
                raise ValueError("Invalid location")
            return ()
        return p[i : i + self.width]

    @property
    def reversed(self) -> bool:
        """Identify a change of order in this prompt."""
        return self.ap > self.bp

    @property
    def side(self) -> int:
        """Count how many common Collections precede the answer."""
        return int(self.ap < self.start) + int(self.bp < self.start)


class Report(NamedTuple):
    """Selected proposals for this request. Shifts use the primary's decision."""

    counts: Counts
    choices: dict[str, Choice]

    def replies(self, p: Words) -> dict[str, Words]:
        """Write each reply in the order of this passage."""
        out: dict[str, Words] = {}
        for k in METHODS:
            out[k] = self.choices[k].words(p) if k in self.choices else ()
        for k, delta in SHIFTS.items():
            out[k] = (
                self.choices["cross"].words(p, delta) if "cross" in self.choices else ()
            )
        return out

    def as_line(self) -> str:
        """Save only coordinates and counts, plus a marker for abstention."""
        return json.dumps([self.counts, self.choices], separators=(",", ":"))


def read_line(line: str) -> Report:
    """Read a single archived report."""
    fields, rows = json.loads(line)
    return Report(Counts(*fields), {k: Choice(*v) for k, v in rows.items()})


def parse(line: str) -> Report:
    """Decode one complete result from the native writer."""
    values = list(map(int, line.split()))
    start = len(Counts._fields)
    counts = Counts(*values[:start])
    choices = {}
    for k in METHODS:
        if values[start] < 0:
            start += 1
        else:
            end = start + len(Choice._fields)
            choices[k] = Choice(*values[start:end])
            start = end
    if start != len(values):
        raise ValueError("Extra result columns")
    return Report(counts, choices)


def binary() -> Path:
    """Recompile after changes, replacing only a complete executable."""
    WORK.mkdir(parents=True, exist_ok=True)
    path = WORK / "search"
    sources = [HERE / "reader.cpp", HERE / "geometry.hpp", HERE / "search.hpp"]
    if path.exists() and all(
        p.stat().st_mtime_ns <= path.stat().st_mtime_ns for p in sources
    ):
        return path
    with TemporaryDirectory(dir=WORK) as tmp:
        out = Path(tmp) / "reader"
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-Wall",
                "-Wextra",
                "-Werror",
                sources[0],
                "-o",
                out,
            ],
            check=True,
        )
        out.replace(path)
    return path


def stream(words: tuple[int, ...]) -> str:
    """Keep the width distinct from the Mass IDs."""
    return " ".join(map(str, (len(words), *words)))


class Writer:
    """Keep one reader open for independent questions, using training text only."""

    def __init__(self, examples: Iterable[Example] | None = None) -> None:
        """Observe a sequence of supplied examples or the corpus demonstrations."""
        self.stack = ExitStack()
        self.names: dict[str, int] = {}
        try:
            self.send, self.receive = self._open()
            for line in self.rows(training() if examples is None else examples):
                self.send.write(line + "\n")
            self.facts = Training(*map(int, self.ask("-1").split()))
        except BaseException:
            self.stack.close()
            raise

    def _open(self) -> tuple[IO[str], IO[str]]:
        process = self.stack.enter_context(
            subprocess.Popen(
                [binary()],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                text=True,
                encoding="ascii",
            )
        )
        if process.stdin is None or process.stdout is None:
            raise RuntimeError("No active reader")
        return process.stdin, process.stdout

    def rows(self, data: Iterable[Example]) -> Iterator[str]:
        """Assign IDs to folded Masses and paragraphs in order of first use."""

        def seen(words: Words) -> tuple[int, ...]:
            return tuple(
                self.names.setdefault(w, len(self.names) + 1) for w in fold(words)
            )

        paragraphs: dict[tuple[int, ...], int] = {}
        for q, a in data:
            if not q.passage or not q.question or not a:
                raise ValueError("Need three nonempty rows")
            p = seen(q.passage)
            first = p not in paragraphs
            n = paragraphs.setdefault(p, len(paragraphs))
            before = f"{n} {stream(p)}" if first else str(n)
            yield f"{before} {stream(seen(q.question))} {stream(seen(a))}"

    def ask(self, line: str) -> str:
        """Read a single reply to a request."""
        self.send.write(line + "\n")
        self.send.flush()
        answer = self.receive.readline()
        if not answer:
            raise RuntimeError("Reader ended early")
        return answer

    def __enter__(self) -> Self:
        """Retain the reader across calls."""
        return self

    def __exit__(
        self,
        typ: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        """Close pipes on success and error."""
        self.stack.close()

    def inspect(self, q: Prompt) -> Report:
        """Assign a distinct new ID for each unseen spelling for this request."""
        fresh: dict[str, int] = {}

        def number(words: Words) -> tuple[int, ...]:
            return tuple(
                self.names[w]
                if w in self.names
                else fresh.setdefault(w, len(self.names) + len(fresh) + 1)
                for w in fold(words)
            )

        return parse(
            self.ask(stream(number(q.passage)) + " " + stream(number(q.question)))
        )

    def choices(self, q: Prompt) -> dict[str, Words]:
        """Write the primary answer and all comparisons."""
        return self.inspect(q).replies(q.passage)

    def predict(self, q: Prompt) -> Words:
        """Write the primary answer or abstain."""
        return self.choices(q)["cross"]


DEMO = Example(
    Prompt(
        tokenize("The captain of Serena was Aria York."),
        tokenize("Who was the captain of Serena?"),
    ),
    tokenize("Aria York"),
)
NEW = Prompt(
    tokenize("The instructor of the Owls was Perry Fox."),
    tokenize("Who was the instructor of the Owls?"),
)


def main() -> None:
    """Show where the answer was placed, with optional supporting positions."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--example", action="store_true", help="train on one invented example only"
    )
    parser.add_argument("--passage")
    parser.add_argument("--question")
    parser.add_argument("--rule", choices=(*METHODS, *SHIFTS), action="append")
    parser.add_argument("--trace", action="store_true")
    args = parser.parse_args()
    if args.passage and args.question:
        q = Prompt(tokenize(args.passage), tokenize(args.question))
    elif args.example and not args.passage and not args.question:
        q = NEW
    else:
        parser.error("Supply --passage and --question or choose --example")
    with Writer([DEMO] if args.example else None) as r:
        report = r.inspect(q)
    replies = report.replies(q.passage)
    for k in args.rule or ["cross", "same", "flipped"]:
        print(
            k,
            " ".join(replies[k] + ("<End>",)) if replies[k] else "<abstain>",
            sep="\t",
        )
        if args.trace and k in report.choices:
            x = report.choices[k]
            print(
                "A",
                " ".join(q.question[x.aq : x.aq + x.aw]),
                "B",
                " ".join(q.question[x.bq : x.bq + x.bw]),
            )
            print(json.dumps(x._asdict(), sort_keys=True))


if __name__ == "__main__":
    main()
