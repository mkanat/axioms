"""Place an answer by the shared words of a question and paragraph."""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from contextlib import ExitStack
from functools import cache
from itertools import starmap
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple, Self

from ai.training.inquiries.data import ROOT, Example, Prompt, tokenize, training

if TYPE_CHECKING:
    from collections.abc import Iterable
    from types import TracebackType
    from typing import IO

    from ai.training.inquiries.data import Words


BASE = ROOT / "positions"
type Extra = tuple[tuple[int, int], ...]
type Site = tuple[int, int]
type Packet = tuple[int, int, int, list[list[int]], dict[str, Site], list[list[int]]]


@cache
def executable() -> Path:
    """Compile this reader once per source version in the data workspace."""
    folder = Path(__file__).parent
    flags = ("g++", "-std=c++20", "-O3", "-Wall", "-Wextra", "-Werror")
    key = hashlib.sha256(" ".join(flags).encode())
    for name in ("main.cpp", "matrix.hpp", "write.hpp"):
        key.update((folder / name).read_bytes())
    target = BASE / "bin" / key.hexdigest()
    if not target.is_file():
        target.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=target.parent) as td:
            path = Path(td) / "reader"
            subprocess.run([*flags, folder / "main.cpp", "-o", path], check=True)
            path.replace(target)
    return target


def form(word: str) -> int:
    """Return a code from 1 through 9, leaving 10 and 11 for the boundaries."""
    if word.isdecimal():
        return 2 + min(6, len(word))
    if word[0].isupper():
        return 1
    if word[0].islower():
        return 2
    return 9


class Spelling:
    """Encode case-sensitive identity, folded identity and appearance independently."""

    def __init__(self) -> None:
        """Start a private table for this reader."""
        self.original: dict[str, str] = {}
        self.folded: dict[str, int] = {}
        self.last: tuple[Words, str] = ((), "0")

    def word(self, w: str) -> str:
        """Keep new spellings distinct, even when their forms coincide."""
        if w not in self.original:
            if not w or any(c.isspace() for c in w) or "\0" in w:
                raise ValueError("Use nonempty words without blanks or NUL")
            folded = self.folded.setdefault(w.casefold(), len(self.folded) + 1)
            self.original[w] = f"{len(self.original) + 1} {folded} {form(w)}"
        return self.original[w]

    def encode(self, words: Words) -> str:
        """Give positions in order, including punctuation."""
        return str(len(words)) + " " + " ".join(map(self.word, words))

    def prompt(self, x: Prompt) -> str:
        """Save encoding work on repeated text. No previous vote is retained."""
        if x.passage != self.last[0]:
            self.last = x.passage, self.encode(x.passage)
        return self.last[1] + " " + self.encode(x.question)

    def demonstration(self, e: Example) -> str:
        """Preserve lexical order only for the rotated control."""
        if not e.answer:
            raise ValueError("Demonstrations need a nonempty answer")
        order = (" ".join(e.prompt.question) + "\0" + " ".join(e.answer)).encode().hex()
        return f"T {self.prompt(e.prompt)} {self.encode(e.answer)} {order}"


class Candidate(NamedTuple):
    """The interval [left, right), evidence level and count for one answer."""

    left: int
    right: int
    level: int
    votes: int
    form_hits: int
    exposure: int
    flanks: int


class Contact(NamedTuple):
    """Two matched words, distance from the proposed answer and observed votes."""

    q: int
    p: int
    distance: int
    start: int
    end: int


class Choice(NamedTuple):
    """Decision over a single prompt, all baselines optional."""

    opening: int
    demonstrations: int
    tied_sites: int
    ranked: tuple[Candidate, ...]
    sites: dict[str, Site]
    contacts: tuple[Contact, ...]

    def replies(self, p: Words) -> dict[str, Words]:
        """Resolve chosen sites to original spellings, with a distinct runner-up."""
        return {k: p[i:j] for k, (i, j) in self.sites.items()}


def pipes(proc: subprocess.Popen[str]) -> tuple[IO[str], IO[str]]:
    """Return the two streams, checking that both were opened."""
    source, sink = proc.stdin, proc.stdout
    if source is None or sink is None:
        raise ValueError("No communication with positions reader")
    return source, sink


class Reader:
    """Use as a context manager to train once and make independent decisions."""

    def __init__(
        self, examples: Iterable[Example] | None = None, *, binary: Path | None = None
    ) -> None:
        """Use the cohort's answerable demonstrations by default."""
        self.code = Spelling()
        self.stack = ExitStack()
        try:
            self.proc = self.stack.enter_context(
                subprocess.Popen(
                    [binary or executable()],
                    text=True,
                    encoding="ascii",
                    stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE,
                )
            )
            self.send, self.receive = pipes(self.proc)
            self.inventory = self._learn(training() if examples is None else examples)
        except BaseException:
            self.stack.close()
            raise

    def _learn(self, examples: Iterable[Example]) -> dict[str, int]:
        for row in examples:
            print(self.code.demonstration(row), file=self.send)
        print("E", file=self.send, flush=True)
        inventory: dict[str, int] = json.loads(self._line())
        return inventory

    def __enter__(self) -> Self:
        """Return the live reader."""
        return self

    def __exit__(
        self,
        typ: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        """Close inputs and wait for the position reader."""
        self.stack.close()
        if typ is None and self.proc.returncode:
            raise RuntimeError(f"Reader failed with status {self.proc.returncode}")

    def _line(self) -> str:
        result = self.receive.readline()
        if not result:
            raise RuntimeError(f"Reader exited with status {self.proc.wait()}")
        return result

    def choice(
        self,
        prompt: Prompt,
        *,
        limit: int = 2,
        extra: Extra = (),
        controls: bool = True,
        trace: bool = False,
    ) -> Choice:
        """Request an audit of interval choices or a short list of distinct answers."""
        if limit < 1:
            raise ValueError("Specify a positive number of alternatives")
        if any(
            not (0 <= q < len(prompt.question) and 0 <= p < len(prompt.passage))
            for q, p in extra
        ):
            raise ValueError("Extra alignment outside a row")
        mode = "V" if trace else "A" if controls else "R"
        print(
            mode,
            limit,
            self.code.prompt(prompt),
            len(extra),
            *(f"{q} {p}" for q, p in extra),
            file=self.send,
            flush=True,
        )
        row: Packet = json.loads(self._line())
        n, examples, tied, raw, spans, contacts = row
        offered = tuple(starmap(Candidate, raw))
        sites = {tag: (i, j) for tag, (i, j) in spans.items()}
        if controls or trace:
            first = (offered[0].left, offered[0].right) if offered else (0, 0)
            if first != sites["combined"]:
                raise ValueError("Rank list and placement disagree")
            if limit >= 2:
                sites["second"] = (
                    (offered[1].left, offered[1].right) if len(offered) > 1 else (0, 0)
                )
        return Choice(
            n, examples, tied, offered, sites, tuple(starmap(Contact, contacts))
        )

    def rank(
        self, prompt: Prompt, limit: int = 10, *, extra: Extra = ()
    ) -> list[Words]:
        """List the best distinct answer strings in order at the winning level."""
        data = self.choice(prompt, limit=limit, controls=False, extra=extra)
        return [prompt.passage[c.left : c.right] for c in data.ranked]

    def pick(self, prompt: Prompt, *, extra: Extra = ()) -> tuple[Words, Words]:
        """Take the first two distinct answers. Use () for any missing answer."""
        rows = self.rank(prompt, 2, extra=extra)
        return (rows[0] if rows else ()), (rows[1] if len(rows) > 1 else ())

    def predict(self, prompt: Prompt, *, extra: Extra = ()) -> dict[str, Words]:
        """Issue the ordinary choice, the runner-up and the controls."""
        return self.choice(prompt, extra=extra).replies(prompt.passage)


def demo() -> list[Example]:
    """Create a miniature archive from observations with different Masses."""
    examples = []
    for name, verb, thing in (
        ("Ax Fen", "wrote", "High Tide"),
        ("Broa Uvan", "wrote", "Last Stand"),
        ("Petra Lane", "built", "Blue Ark"),
        ("Carlo Tens", "built", "East Tower"),
    ):
        examples.append(
            Example(
                Prompt(
                    tokenize(f"{name} {verb} {thing}."),
                    tokenize(f"Who {verb} {thing}?"),
                ),
                tokenize(name),
            )
        )
    return examples


def explain(r: Reader, q: Prompt, *, limit: int, trace: bool) -> None:
    """Show evidence for an answer, including which contacts can contribute."""
    vote = r.choice(q, limit=limit, trace=trace)
    if not vote.ranked:
        print("No answer")
        return
    print(
        "Opening",
        *q.question[: vote.opening],
        f"({vote.demonstrations} demonstrations)",
    )
    for x in vote.ranked:
        print(
            f"[{x.left},{x.right})",
            " ".join(q.passage[x.left : x.right]),
            f"votes {x.votes}, form {x.form_hits}/{x.exposure}, flanks {bool(x.flanks)}",
            sep="\t",
        )
    print("Sites tied for first", vote.tied_sites)
    if trace:
        for a in vote.contacts:
            print(
                f"Q[{a.q}] P[{a.p}] {q.question[a.q]} {a.distance:+d} Start {a.start} End {a.end}"
            )
        for rule, reply in vote.replies(q.passage).items():
            print(rule, " ".join(reply) or "(silent)", sep="\t")


def main() -> None:
    """Choose either the cohort or a self-contained example."""
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--passage")
    p.add_argument("--question")
    p.add_argument("--demo", action="store_true")
    p.add_argument("--trace", action="store_true")
    p.add_argument("--limit", type=int, default=3)
    a = p.parse_args()
    if a.demo and a.passage is None and a.question is None:
        a.passage = "Ari Fox wrote Cold Lake."
        a.question = "Who wrote Cold Lake?"
    if not a.passage or not a.question:
        p.error("Use --demo or supply both --question and --passage")
    prompt = Prompt(tokenize(a.passage), tokenize(a.question))
    with Reader(demo() if a.demo else None) as reader:
        explain(reader, prompt, limit=a.limit, trace=a.trace)


if __name__ == "__main__":
    main()
