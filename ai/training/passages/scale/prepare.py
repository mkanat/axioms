"""Request training counts for visible origins at fixed paragraph positions."""

from __future__ import annotations

import argparse
import subprocess
from dataclasses import dataclass
from itertools import groupby
from typing import TYPE_CHECKING

from ai.training.completion.index import Index
from ai.training.corpus.overlap import excluded
from ai.training.corpus.prepare import ROOT, number
from ai.training.passages.run import Frame, frame, positions

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

WORK = ROOT / "passages" / "scale"
END = "<END>"
type Request = tuple[bool, Frame]


@dataclass(frozen=True)
class Row:
    """Global paragraph number, original words and two separate test positions."""

    i: int
    doc: str
    words: list[str]
    blank: int | None
    cut: int | None

    def requests(self) -> Iterator[tuple[str, Request]]:
        """Emit only the visible cues for each task."""
        if self.blank is not None:
            incomplete = self.words.copy()
            incomplete[self.blank] = ""
            query = frame(incomplete, self.blank)
            yield "blank", (False, query)
            yield "left", (False, (query[0], query[1], "", ""))
        if self.cut is not None:
            yield "open", (True, frame(self.words[: self.cut], self.cut))


@dataclass(frozen=True)
class Scale:
    """A complete prefix of training documents and its stop in the index."""

    docs: int
    rows: int
    tokens: int
    stop: int


def sizes(root: Path, index: Index) -> list[Scale]:
    """Round cumulative token targets up to the next document boundary."""
    thresholds = [1_000_000, 10_000_000]
    if root.name == "pg19":
        thresholds.extend((100_000_000, 1_000_000_000))
    steps: list[Scale] = []
    n = 0
    last = Scale(0, 0, 0, 2)
    with (root / "train.ids").open(encoding="utf-8") as ids:
        for docs, (_, group) in enumerate(groupby(ids), 1):
            n += sum(1 for _ in group)
            stop = index.starts[n]
            last = Scale(docs, n, stop - n - 2, stop)
            if len(steps) < len(thresholds) and last.tokens >= thresholds[len(steps)]:
                steps.append(last)
    if n + 1 != len(index.starts) or last.tokens != len(index.positions):
        raise ValueError("Training document boundaries disagree with the index.")
    if not steps or steps[-1] != last:
        steps.append(last)
    return steps


def paragraphs(root: Path, split: str) -> Iterator[Row]:
    """Use published WikiText masks and their generating rule on PG-19."""
    wiki = root.name == "wiki"
    blanks = positions(root / f"{split}.tsv") if wiki else {}
    omit: set[str] = set() if wiki else excluded(split)
    with (
        (root / f"{split}.ids").open(encoding="utf-8") as docs,
        (root / f"{split}.txt").open(encoding="utf-8") as texts,
    ):
        for i, (name, text) in enumerate(zip(docs, texts, strict=True)):
            doc = name.strip()
            if doc in omit:
                continue
            raw = text.split()
            cut = None
            blank = blanks.get(i)
            if len(raw) >= 6:
                cut = 1 + number(f"open/{doc}/{i}") % len(raw)
                if not wiki:
                    options = [j for j in range(1, len(raw) - 1) if raw[j].isalpha()]
                    if options:
                        blank = options[number(f"{doc}/{i}") % len(options)]
            yield Row(i, doc, text.casefold().split(), blank, cut)


def write_requests(
    work: Path, index: Index, steps: list[Scale], requests: dict[Request, int]
) -> None:
    """Keep answers, document identity and frequency labels out of the search."""
    if index.words[0] or END in index.ids:
        raise ValueError("Invalid end symbol")
    work.mkdir(parents=True, exist_ok=True)
    (work / "alpha").write_bytes(bytes(w.isalpha() for w in index.words))
    with (work / "requests").open("w", encoding="utf-8") as f:
        print(len(steps), len(requests), file=f)
        print(*(s.stop for s in steps), file=f)
        for request in requests:
            any_mass, query = request
            print(int(any_mass), *(index.ids.get(w, 0) for w in query), file=f)


def requests_for(root: Path, split: str) -> dict[Request, int]:
    """Share training evidence for identical visible questions."""
    requests: dict[Request, int] = {}
    for row in paragraphs(root, split):
        for _, request in row.requests():
            requests.setdefault(request, len(requests))
    return requests


def prepare(root: Path, split: str) -> None:
    """Gather only the needed projections of training positions."""
    work = WORK / root.name / split
    index = Index(root / "index")
    steps = sizes(root, index)
    print(root.name, split, *steps, sep="\n", flush=True)
    write_requests(work, index, steps, requests_for(root, split))
    del index
    subprocess.run([WORK / "collect", root / "index", work], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", choices=["wiki", "pg19"])
    parser.add_argument("split", choices=["dev", "test"])
    args = parser.parse_args()
    prepare(ROOT / args.corpus, args.split)
