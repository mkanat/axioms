"""Give the reader only the preceding passage, without the expansion or its position."""

from __future__ import annotations

import argparse
import string
import subprocess
from collections import Counter, defaultdict
from contextlib import ExitStack
from itertools import groupby
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import Articles
from ai.training.corpus.articles.prepare import DEST
from ai.training.initials.expand.observe import CAPS, ROOT, observed

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.initials.expand.observe import Form, Reference

LIMIT = 96
INITIALS = string.ascii_uppercase


class Prompt(NamedTuple):
    """Only these words can enter the writer, in this order."""

    short: str
    before: Form
    same: int

    def local(self, n: int) -> Form:
        """Return the closest preceding positions in this paragraph."""
        k = min(n, self.same)
        return self.before[-k:] if k else ()


class Example(NamedTuple):
    """A first use or a post-definition use, with separate withheld answers."""

    prompt: Prompt
    page: int
    row: int
    cut: int
    kind: str
    spelling: str
    answer: str
    seen: bool

    def serialize(self) -> str:
        """Keep token boundaries independent of letter case."""
        q = self.prompt
        return f"{q.short}\t{self.page}\t{self.row}\t{self.cut}\t{self.kind}\t{q.same}\t{self.spelling}\t{self.answer}\t{int(self.seen)}\t{' '.join(q.before)}\n"

    @classmethod
    def read(cls, line: str) -> Example:
        """Restore the visible part independently of the scoring fields."""
        x, d, r, c, k, n, form, a, flag, v = line.rstrip("\n").split("\t")
        q = Prompt(x, tuple(v.split()), int(n))
        return cls(q, int(d), int(r), int(c), k, form, a, bool(int(flag)))


class Page(NamedTuple):
    """Hold out title information, including any parenthesized qualifier."""

    page: int
    first: int
    rows: list[list[str]]
    links: dict[str, list[Reference]]

    def case(self, x: str, r: int, i: int, *, repeat: bool) -> Example:
        """Contract a full initial definition or keep a literal first mention."""
        refs = self.links.get(x, [])
        spelling = refs[0].spelling if refs else ""
        kind = "repeat" if repeat else "later"
        cut = i
        stop = i + 1
        if not refs:
            kind = "plain"
        elif any(t.spelling.casefold() != spelling.casefold() for t in refs[1:]):
            kind = "conflict"
            spelling = ""
        elif (
            not repeat
            and refs[0].row == r
            and refs[0].link.interval()[0] <= i < refs[0].link.interval()[1]
        ):
            if refs[0].link.start < refs[0].link.at:
                kind = "contract"
                cut, stop = refs[0].link.interval()
            else:
                kind = "immediate"
        rn = r - self.first
        row = self.rows[rn]
        prior = row[max(0, cut - LIMIT) : cut]
        near = len(prior)
        j = rn
        while len(prior) < LIMIT and j:
            j -= 1
            prior = self.rows[j][len(prior) - LIMIT :] + prior
        answer = row[stop] if stop < len(row) else ""
        seen = False
        if spelling:
            needle = " " + spelling.casefold() + " "
            seen = (
                needle in " " + " ".join(prior).casefold() + " "
                or needle in " " + " ".join(row[:cut]).casefold() + " "
                or any(
                    needle in " " + " ".join(g).casefold() + " " for g in self.rows[:rn]
                )
            )
        q = Prompt(x, tuple(s.casefold() for s in prior), near)
        return Example(q, self.page, r, cut, kind, spelling, answer.casefold(), seen)

    def examples(self, *, train: bool) -> Iterator[Example]:
        """Read each exact short spelling once, and optionally a later use."""
        seen: set[str] = set()
        repeats: set[str] = set()
        for r, row in enumerate(self.rows, self.first):
            for i, x in enumerate(row):
                if train:
                    if x not in self.links:
                        continue
                elif not CAPS.fullmatch(x):
                    continue
                if x not in seen:
                    seen.add(x)
                    first = self.case(x, r, i, repeat=False)
                    if first.kind == "conflict":
                        repeats.add(x)
                    yield first
                elif train and x not in repeats:
                    refs = self.links[x]
                    if (r, i) >= (refs[0].row, refs[0].link.interval()[1]) and all(
                        r != v.row or not a <= i < b
                        for v in refs
                        for a, b in [v.link.interval()]
                    ):
                        repeats.add(x)
                        yield self.case(x, r, i, repeat=True)


def pages(split: str) -> Iterator[Page]:
    """In training skip whole pages that have no links to contribute."""
    index = Articles(split)
    linked = groupby(observed(split), key=lambda s: s.page)
    p, group = next(linked, (-1, ()))
    with (DEST / (split + ".txt")).open("rb") as source:
        for n in range(len(index)):
            refs: dict[str, list[Reference]] = defaultdict(list)
            if n == p:
                for e in group:
                    refs[e.short].append(e)
                p, group = next(linked, (-1, ()))
            elif split == "train":
                continue
            offset = index.offsets[n]
            source.seek(offset)
            text = source.read(index.offsets[n + 1] - offset)
            rows = [s.split() for s in text.decode().removesuffix("\n").split("\n")]
            yield Page(n, index.rows[n], rows, dict(refs))
        if p != -1:
            raise ValueError("Unexpected page")


def first(split: str) -> None:
    """Collect the untouched columns around each short spelling."""
    folder = ROOT / (split + ".first")
    folder.mkdir(parents=True, exist_ok=True)
    exe = ROOT / "first"
    subprocess.run(
        [
            "g++",
            "-std=c++20",
            "-Wall",
            "-Wextra",
            "-Werror",
            "-O3",
            Path(__file__).with_name("first.cpp"),
            "-o",
            exe,
        ],
        check=True,
    )
    subprocess.run(
        [exe, DEST / (split + ".pages"), DEST / (split + ".txt"), folder], check=True
    )


def prepare(split: str) -> None:
    """Make independent smaller tables for each initial letter."""
    folder = ROOT / (split + ".context")
    folder.mkdir(parents=True, exist_ok=True)
    total: Counter[str] = Counter()
    with ExitStack() as files:
        parts = {
            k: files.enter_context((folder / (k + ".tsv")).open("w", encoding="utf-8"))
            for k in INITIALS
        }
        for n, p in enumerate(pages(split)):
            if n % 50000 == 0:
                print(split, p.page, dict(total), flush=True)
            for case in p.examples(train=split == "train"):
                total[case.kind] += 1
                parts[case.prompt.short[0]].write(case.serialize())
    print(split, dict(total), flush=True)


def examples(split: str, initial: str) -> Iterator[Example]:
    """Read all examples in one partition."""
    with (ROOT / (split + ".context") / (initial + ".tsv")).open(encoding="utf-8") as f:
        for line in f:
            yield Example.read(line)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("train", "dev", "test"))
    parser.add_argument("--raw", action="store_true")
    args = parser.parse_args()
    if args.raw:
        first(args.split)
    else:
        prepare(args.split)
