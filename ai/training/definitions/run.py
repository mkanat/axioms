"""Propose a title as the end of a description using the evidence in its lead."""

from __future__ import annotations

import argparse
from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT, Index
from ai.training.completion.run import complete
from ai.training.corpus.encyclopedia import tokenize

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence
    from pathlib import Path

WIDTH = 4
CAP = 10_000
HORIZON = 160
type Span = tuple[int, int]
type Rank = tuple[int, ...]


def spans(size: int) -> Iterator[Span]:
    """Yield all contiguous intervals of one through four tokens."""
    for i in range(size):
        for j in range(i + 1, min(i + WIDTH, size) + 1):
            yield i, j


def name(title: str) -> str:
    """Keep a short title. A trailing parenthesized qualifier is separate."""
    text = (
        title.casefold().partition(" ( ")[0]
        if title.endswith(" )")
        else title.casefold()
    )
    words = text.split()
    if not 1 <= len(words) <= WIDTH or not all(w.isalnum() for w in words):
        return ""
    return text


class Corpus:
    """Look up both directions, from title to evidence and from words to titles."""

    def __init__(self, folder: Path) -> None:
        """Prefer the last unqualified page, otherwise the first qualified page."""
        self.table = Index(folder / "index")
        self.pages: dict[str, int] = {}
        self.names: list[str] = []
        with (folder / "train.titles").open(encoding="utf-8") as titles:
            for row, line in enumerate(titles):
                title = line.rstrip("\n")
                short = name(title)
                self.names.append(short)
                if short and (short not in self.pages or short == title.casefold()):
                    self.pages[short] = row
        if len(self.names) + 1 != len(self.table.starts):
            raise ValueError("Misaligned titles and leads")

    def text(self, row: int) -> list[int]:
        """Limit the comparison to the opening positions of each lead."""
        left, right = self.table.starts[row : row + 2]
        return list(self.table.text[left : min(right - 1, left + HORIZON)])

    def titles_in(self, words: list[str]) -> dict[str, int]:
        """Report positions at which a title occurs as a Collection."""
        found: dict[str, int] = {}
        for a, b in spans(len(words)):
            title = " ".join(words[a:b])
            if title in self.pages:
                found.setdefault(title, a)
        return found


def rare(table: Index, ids: Sequence[int]) -> list[int]:
    """Select known alphanumeric origins without asking which word is missing."""
    choices = {x for x in ids if x > 0 and table.words[x].isalnum()}
    return sorted(choices, key=lambda x: (table.frequency(x), x))[:4]


def align(codes: list[int], cues: set[int], body: list[int]) -> tuple[int, int]:
    """Match a description in either direction at identical signed positions."""
    direct = reflected = 0
    for i, x in enumerate(codes):
        if x not in cues:
            continue
        for j, y in enumerate(body):
            if x != y:
                continue
            forward = reverse = 0
            for offset, w in enumerate(codes, -i):
                forward += 0 <= j + offset < len(body) and w == body[j + offset]
                reverse += 0 <= j - offset < len(body) and w == body[j - offset]
            direct = max(direct, forward)
            reflected = max(reflected, reverse)
    return direct, reflected


def observe(table: Index, cues: list[int]) -> set[int]:
    """Retain whole rows witnessing either of the first two origins."""
    selected: set[int] = set()
    for cue in cues[:2]:
        items = table.witnesses([cue], 1)
        if len(items) <= CAP:
            selected.update(table.row(p) for p in items)
        else:
            selected.update(
                table.row(items[j * (len(items) - 1) // (CAP - 1)]) for j in range(CAP)
            )
    return selected


class Reading(NamedTuple):
    """The evidence an observed row supplies for a potential answer."""

    answer: str
    row: int
    shared: int
    aligned: int
    reversed: int
    early: int
    other: int
    reverse_count: int
    usage: int

    def ranks(self) -> dict[str, Rank]:
        """Keep evidence fixed while changing which positions get priority."""
        common = (self.shared, self.early)
        tail = self.other, self.usage, -self.row
        combined = self.shared + self.early + self.reverse_count
        support = (self.usage, self.other, self.aligned, -self.row)
        return {
            "combined": (combined, *support),
            "no_reverse": (self.shared + self.early, *support),
            "no_start": (self.shared + self.reverse_count, *support),
            "no_usage": (combined, self.other, self.aligned, -self.row),
            "no_order": (combined, self.usage, self.other, -self.row),
            "unordered": (*common, *tail),
            "signed": (*common, self.aligned, *tail),
            "reflected": (*common, self.reversed, *tail),
            "reciprocal": (
                int(bool(self.reverse_count)),
                *common,
                self.reverse_count,
                self.aligned,
                *tail,
            ),
            "reuse": (
                self.shared,
                self.reverse_count,
                self.aligned,
                self.usage,
                self.early,
                self.other,
                -self.row,
            ),
            "common": (self.usage, -self.row),
        }


def introductions(
    corpus: Corpus, words: list[str], cues: list[int]
) -> dict[str, list[tuple[int, int]]]:
    """Look up the widest visible title around each origin, then read the lead."""
    titles = corpus.titles_in(words)
    index = corpus.table
    chosen: set[int] = set()
    for code in cues:
        options = [title for title in titles if index.words[code] in title.split()]
        if options:
            winner = max(options, key=lambda t: (len(t.split()), -titles[t]))
            chosen.add(corpus.pages[winner])
    reverse: dict[str, list[tuple[int, int]]] = defaultdict(list)
    for row in sorted(chosen):
        other = corpus.titles_in([index.words[x] for x in corpus.text(row)])
        for title, start in other.items():
            if title not in titles:
                reverse[title].append((start, row))
    return reverse


def uses(table: Index, title: str) -> int:
    """Count all occurrences of the candidate Mass or Collection."""
    codes = table.encode(title.split())
    if len(codes) <= 3:
        return len(table.witnesses(codes, len(codes)))
    return sum(table.text[p - 3] == codes[0] for p in table.witnesses(codes, 3))


def readings(
    corpus: Corpus, words: list[str]
) -> tuple[list[Reading], dict[str, list[tuple[int, int]]]]:
    """Build evidence without access to any reference, answer type or length."""
    table = corpus.table
    codes = table.encode(words)
    anchors = rare(table, codes)
    known = set(codes)
    cues = set(anchors)
    visible = corpus.titles_in(words)
    reverse = introductions(corpus, words, anchors)
    readings: list[Reading] = []
    for row in sorted(observe(table, anchors)):
        title = corpus.names[row]
        if not title or title in visible:
            continue
        body = corpus.text(row)
        common = cues.intersection(body)
        if not common:
            continue
        early = len(cues.intersection(body[:20]))
        other = len(known.intersection(body))
        forward, backward = align(codes, common, body)
        readings.append(
            Reading(
                title,
                row,
                len(common),
                forward,
                backward,
                early,
                other,
                len(reverse.get(title, ())),
                uses(table, title),
            )
        )
    return readings, reverse


def first(scores: dict[str, Rank]) -> list[str]:
    """Return up to five distinct answers, breaking residual ties lexically."""
    return sorted(sorted(scores), key=scores.__getitem__, reverse=True)[:5]


class Result(NamedTuple):
    """Keep construction and the evidence needed to audit coverage separate."""

    answers: dict[str, list[str]]
    rows: list[Reading]
    reverse: dict[str, list[tuple[int, int]]]


def propose(corpus: Corpus, prompt: str) -> Result:
    """Complete a description without being given choices."""
    words = tokenize(prompt).casefold().split()
    table = corpus.table
    rows, reverse = readings(corpus, words)
    scores: dict[str, dict[str, Rank]] = defaultdict(dict)
    for row in rows:
        for method, rank in row.ranks().items():
            scores[method][row.answer] = max(rank, scores[method].get(row.answer, ()))
    for answer, positions in reverse.items():
        scores["from_title"][answer] = (
            len(positions),
            -min(positions)[0],
            uses(table, answer),
        )
    answers = {method: first(values) for method, values in scores.items()}
    steps = complete(table, words, "close", 16)
    answers["close"] = [" ".join(table.words[s.word] for s in steps)]
    return Result(answers, rows, reverse)


def main() -> None:
    """Print the most highly ranked continuations with their evidence."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prompt", nargs="+")
    parser.add_argument(
        "--source", choices=["encyclopedia", "structured"], default="structured"
    )
    parser.add_argument("--explain", action="store_true")
    args = parser.parse_args()
    corpus = Corpus(ROOT / args.source)
    for prompt in args.prompt:
        result = propose(corpus, prompt)
        print(prompt)
        for method, answers in result.answers.items():
            print(method, answers)
            if args.explain and answers and method not in {"close", "from_title"}:
                best = max(
                    (r for r in result.rows if r.answer == answers[0]),
                    key=lambda r: r.ranks()[method],
                )
                print(
                    " ",
                    best,
                    "reverse observations",
                    result.reverse.get(best.answer, []),
                )


if __name__ == "__main__":
    main()
