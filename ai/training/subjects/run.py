"""Align a name in the prompt with a title, then test positions in its lead."""

from __future__ import annotations

import argparse
from array import array
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT
from ai.training.corpus.encyclopedia import tokenize
from ai.training.definitions.run import HORIZON, Corpus, rare, spans, uses
from ai.training.subjects.case import read

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.completion.index import Index


class Text:
    """Read the same lead in its original case, including repeated Masses."""

    def __init__(self, path: Path, book: Corpus) -> None:
        """Index lines by byte offset."""
        self.path = path
        self.case = read(path.parent, len(book.table.words))
        self.distinct: dict[str, int] = {}
        with path.with_suffix(".titles").open(encoding="utf-8") as titles:
            for i, line in enumerate(titles):
                title = line.rstrip("\n")
                if book.pages.get(title.casefold(), i) != i:
                    self.distinct[title] = i
        self.starts: array[int] = array("Q", [0])
        with path.open("rb") as source:
            for line in source:
                self.starts.append(self.starts[-1] + len(line))

    def row(self, n: int) -> list[str]:
        """Look up the visible Masses of the first positions."""
        with self.path.open("rb") as source:
            source.seek(self.starts[n])
            return source.readline().decode().split()[:HORIZON]


class Subject(NamedTuple):
    """A Collection visibly present in both a prompt and a title."""

    title: str
    row: int
    strong: int
    capitals: int
    width: int
    start: int
    frequency: int


def subject(book: Corpus, words: list[str], case: array[int]) -> Subject | None:
    """Choose the most extensive capitalized title sharing a distinctive origin."""
    ids = book.table.encode(words)
    cues = set(rare(book.table, ids))
    upper = [word[0].isupper() for word in words]
    strong = [u and i > 0 and case[i] > 0 for u, i in zip(upper, ids, strict=True)]
    if upper and not strong[0]:
        upper[0] = False
    options: list[Subject] = []
    for i, j in spans(len(words)):
        title = " ".join(words[i:j]).casefold()
        if title not in book.pages:
            continue
        common = cues.intersection(ids[i:j])
        if common:
            options.append(
                Subject(
                    title,
                    book.pages[title],
                    sum(strong[i:j]),
                    sum(upper[i:j]),
                    j - i,
                    i,
                    min(map(book.table.frequency, common)),
                )
            )
    return max(
        options,
        key=lambda s: (s.strong, s.capitals, -s.width, -s.frequency, -s.start),
        default=None,
    )


class Choice(NamedTuple):
    """A Collection with a position in the lead and two directions of evidence."""

    title: str
    at: int
    size: int
    upper: bool
    usual: bool
    forward: int
    backward: int
    count: int


def fit(table: Index, prefix: list[int], name: list[int], *, reflected: bool) -> int:
    """Count consecutive final positions supported next to the whole name."""
    for width in range(1, min(len(prefix), 6) + 1):
        ending = prefix[-width:]
        if not table.contains(name + ending[::-1] if reflected else ending + name):
            return width - 1
    return min(6, len(prefix))


def alternatives(
    book: Corpus, words: list[str], lead: list[str], case: array[int]
) -> list[Choice]:
    """Look for title Collections in the lead that do not occur in the prompt."""
    prompt = book.table.encode(words)
    avoid = book.titles_in([x.casefold() for x in words])
    candidates: list[Choice] = []
    for i, j in spans(len(lead)):
        title = " ".join(lead[i:j]).casefold()
        if title in avoid or title not in book.pages:
            continue
        name = book.table.encode(lead[i:j])
        candidates.append(
            Choice(
                title,
                i,
                j - i,
                lead[i][0].isupper(),
                any(code > 0 and case[code] > 0 for code in name),
                fit(book.table, prompt, name, reflected=False),
                fit(book.table, prompt, name, reflected=True),
                uses(book.table, title),
            )
        )
    return candidates


def select(options: list[Choice]) -> dict[str, Choice]:
    """Vary the direction of the positions, keeping the same article."""
    if not options:
        return {}
    result = {"any": max(options, key=lambda x: (x.forward, -x.at, x.size))}
    upper = [x for x in options if x.upper]
    if upper:
        result["upper"] = max(upper, key=lambda x: (x.forward, -x.at, x.size))
    names = [x for x in upper if x.usual]
    if names:
        result.update(
            {
                "first": max(names, key=lambda x: (-x.at, x.size)),
                "widest": max(names, key=lambda x: (x.size, -x.at)),
                "count": max(names, key=lambda x: (x.count, -x.at, x.size)),
                "after": max(names, key=lambda x: (x.forward, -x.at, x.size)),
                "before": max(names, key=lambda x: (x.backward, -x.at, x.size)),
                "frequent": max(
                    names, key=lambda x: (x.forward, x.count, -x.at, x.size)
                ),
            }
        )
    return result


def query(
    book: Corpus, text: Text, prompt: str, *, literal: bool = True
) -> tuple[Subject | None, list[Choice]]:
    """Locate a subject, then let its introduction supply possible next words."""
    words = tokenize(prompt).split()
    focus = subject(book, words, text.case)
    if not focus:
        return None, []
    if literal:
        original = " ".join(words[focus.start : focus.start + focus.width])
        focus = focus._replace(row=text.distinct.get(original, focus.row))
    lead = text.row(focus.row)
    if book.table.encode(lead) != book.text(focus.row):
        raise ValueError("Misaligned page text")
    return focus, alternatives(book, words, lead, text.case)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prompt", nargs="+")
    parser.add_argument(
        "--source", choices=["structured", "encyclopedia"], default="structured"
    )
    args = parser.parse_args()
    folder = ROOT / args.source
    book = Corpus(folder)
    text = Text(folder / "train.txt", book)
    for prompt in args.prompt:
        selected, candidates = query(book, text, prompt)
        print(prompt, selected)
        for mode, answer in select(candidates).items():
            print(mode, answer)
