"""Align recurring Masses in later paragraphs with their first two positions."""

from __future__ import annotations

import argparse
from collections import Counter
from fractions import Fraction
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import Articles
from ai.training.corpus.articles.prepare import DEST
from ai.training.corpus.encyclopedia import tokenize
from ai.training.corpus.prepare import ROOT

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

HERE = Path(__file__).parent
OUT = ROOT / "paragraph_facts"
ROSTER = HERE / "reference"
DEV = HERE.parent / "phrasing" / "answers.tsv"
OPENINGS = DEV.with_name("prompts.tsv")
WIDTHS = range(1, 7)
SPAN = 8
STOP = frozenset(".!?")
type Slots = dict[int, list[str]]
type Document = tuple[str, ...]
type Tag = tuple[str, int, int]
VIEWS = ("all", "long", "left", "right")


def roster(flavor: str) -> dict[str, str]:
    """Choose the wording of the supplied names without consulting any pages."""
    if flavor == "dev":
        first = OPENINGS.read_text(encoding="utf-8").splitlines()[:120:4]
        ending = " was born in the city of"
        if len(first) != 30 or any(not s.endswith(ending) for s in first):
            raise ValueError("Changed development prompts")
        return {s.removesuffix(ending): s.removesuffix(ending) for s in first}
    rows = [
        s.split("\t")
        for s in (ROSTER / "people.tsv").read_text(encoding="utf-8").splitlines()
    ]
    known = {k: name for k, name, _ in rows}
    if flavor == "known":
        return known
    if flavor == "full":
        return {k: full or name for k, name, full in rows}
    if flavor == "title":
        titles = dict(
            s.split("\t", 1)
            for s in (ROSTER / "titles.tsv").read_text(encoding="utf-8").splitlines()
        )
        return {k: titles.get(k, "") or v for k, v in known.items()}
    raise ValueError(f"Unrecognized panel {flavor}")


def masked() -> set[str]:
    """Exclude every visible name from the training of the recurring positions."""
    return {
        tokenize(name).casefold()
        for panel in ("dev", "known", "full", "title")
        for name in roster(panel).values()
    }


def sample(books: Articles, skip: set[str], stride: int) -> Iterator[Document]:
    """Take a fixed fraction of pages, stratifying on the ID only."""
    with (DEST / "train.txt").open("rb") as source:
        for i in range(len(books)):
            if books.ids[i] % stride:
                continue
            p = books.at(i)
            if p.title.casefold() in skip:
                continue
            source.seek(books.offsets[i])
            raw = source.read(books.offsets[i + 1] - books.offsets[i])
            yield tuple(raw.removesuffix(b"\n").decode().split("\n"))


def first_two(opening: str) -> Slots:
    """For each decimal width keep the two earliest distinct spellings."""
    result: Slots = {}
    for word in opening.split():
        if word.isdecimal() and len(word) in WIDTHS:
            seen = result.setdefault(len(word), [])
            if len(seen) < 2 and word not in seen:
                seen.append(word)
    return result


def neighbors(words: list[str], i: int) -> Iterator[str]:
    """Walk to either side of a position up to a terminal mark."""
    for jump in (-1, 1):
        for distance in range(1, SPAN + 1):
            j = i + jump * distance
            if j < 0 or j >= len(words) or words[j] in STOP:
                break
            if words[j].isalpha():
                yield words[j].casefold()


def collect(rows: Sequence[str]) -> dict[Tag, set[str]]:
    """Count each word only once per document, opening width and slot."""
    tags = {
        word: (size, i)
        for size, pair in first_two(rows[0]).items()
        if len(pair) == 2
        for i, word in enumerate(pair)
    }
    results: dict[Tag, set[str]] = {("all", *k): set() for k in tags.values()}
    if not tags:
        return results
    for row in rows[1:]:
        words = row.split()
        for i, token in enumerate(words):
            tag = tags.get(token)
            if tag is None:
                continue
            if len(words) == 2 and words[1 - i].isalpha():
                side = "left" if i else "right"
                results.setdefault((side, *tag), set()).add(words[1 - i].casefold())
            for spelling in neighbors(words, i):
                results[("all", *tag)].add(spelling)
                if len(words) >= 5:
                    results.setdefault(("long", *tag), set()).add(spelling)
    return results


class Association(NamedTuple):
    """A spelling and its page counts at the two earlier positions."""

    cue: str
    width: int
    first: int
    second: int

    @property
    def total(self) -> int:
        """Combined support including documents supporting both sides."""
        return self.first + self.second

    @property
    def difference(self) -> int:
        """Excess of documents supporting the more often repeated origin."""
        return abs(self.first - self.second)

    @property
    def side(self) -> int:
        """The more frequent earlier position."""
        return int(self.second > self.first)

    def preference(self) -> tuple[Fraction, int]:
        """Prefer the largest imbalance, then stronger support."""
        return Fraction(self.difference, self.total), self.total


def counts(stride: int) -> Path:
    """Locate the counts learned for a particular sample."""
    return OUT / f"positions-{stride}.tsv"


def train(stride: int) -> None:
    """Collect document counts for each earlier position."""
    pages = Articles("train")
    skip = masked()
    matrix = {
        (view, w, i): Counter[str]() for view in VIEWS for w in WIDTHS for i in (0, 1)
    }
    amounts: Counter[int] = Counter()
    used: Counter[Tag] = Counter()
    n = 0
    for n, document in enumerate(sample(pages, skip, stride), 1):
        for tag, words in collect(document).items():
            if tag[0] == "all" and not tag[2]:
                amounts[tag[1]] += 1
            matrix[tag].update(words)
            used[tag] += bool(words)
        if not n % 200_000:
            print(n, dict(amounts), flush=True)
    print("pages", n, "excluded headings", len(skip), dict(amounts), dict(used))
    OUT.mkdir(exist_ok=True, parents=True)
    with counts(stride).open("w", encoding="utf-8") as stream:
        for v in VIEWS:
            for w in WIDTHS:
                a, b = matrix[(v, w, 0)], matrix[(v, w, 1)]
                for word in sorted(a.keys() | b.keys()):
                    if a[word] + b[word] >= 10:
                        print(v, w, word, a[word], b[word], sep="\t", file=stream)


def read(stride: int, view: str = "all") -> list[Association]:
    """Read the recurring spellings and their two counts."""
    with counts(stride).open(encoding="utf-8") as stream:
        return [
            Association(word, int(w), int(a), int(b))
            for line in stream
            for v, w, word, a, b in [line.split()]
            if v == view
        ]


class Positions:
    """Prefer a discriminating cue and a widely observed cue on the same side."""

    def __init__(
        self, records: Sequence[Association], minimum: int = 100, *, more: bool = False
    ) -> None:
        """Retain word positions supported in the discovery articles."""
        self.choices: dict[str, Association] = {}
        self.origins: dict[tuple[int, int], Association] = {}
        for r in records:
            if r.total < minimum or not r.difference:
                continue
            previous = self.choices.get(r.cue)
            if not previous or (
                r.difference > previous.difference
                if more
                else r.preference() > previous.preference()
            ):
                self.choices[r.cue] = r
            tag = r.width, r.side
            old = self.origins.get(tag)
            if 3 * r.difference >= r.total and (
                not old or r.difference > old.difference
            ):
                self.origins[tag] = r

    def cue(self, prompt: Sequence[str]) -> Association | None:
        """Pick the cue that most consistently identifies one of the two slots."""
        return max(
            (
                self.choices[w.casefold()]
                for w in prompt
                if w.casefold() in self.choices
            ),
            key=Association.preference,
            default=None,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stride", default=8, type=int)
    parser.add_argument("--build", action="store_true")
    args = parser.parse_args()
    if args.build:
        train(args.stride)
    for view in VIEWS:
        print(view)
        result = Positions(read(args.stride, view), more=view != "all")
        for tag, row in sorted(result.origins.items()):
            print(tag, row)
        for phrase in (
            "was born in the city of",
            "died in the city of",
            "the place of birth of was",
            "the place of death of was",
        ):
            print(phrase, result.cue(phrase.split()))
