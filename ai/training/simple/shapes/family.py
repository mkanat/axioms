"""Transfer the most recurrent reordering marked on both sides of the moved interval."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.shapes.align import Move
from ai.training.simple.shapes.derive import Ledger
from ai.training.simple.shapes.observe import load
from ai.training.simple.shapes.origins import Matrix
from ai.training.simple.shapes.reorder import Bridges, Transfer, word
from ai.training.simple.shapes.rows import ARTICLES, SIMPLE, WORK, bodies, pairs

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

    from ai.training.simple.shapes.rows import Words
    from ai.training.simple.shapes.write import Answers

NAME = "family"
ROLES = (
    "mode",
    "global_mode",
    "global_signed",
    "global_free",
    "global_reversed",
    "window",
    "free",
    "first",
    "start",
    "end",
    "signed",
    "reversed",
    "shifted",
    "interior",
    "combined",
    "before",
    "masked",
    "copy_first",
    "copy_last",
    "fixed",
    "joint",
    "across",
    "middle",
    "keep",
)


class Parts(NamedTuple):
    """Three ordered pieces of supplied evidence, unchanged by the rearrangement."""

    a: Words
    b: Words
    c: Words

    def usable(self) -> bool:
        """Require enough text at each position to repeat the discovery procedure."""
        return (
            len(self.a) >= 1
            and len(self.b) >= 2
            and len(self.c) >= 2
            and word(self.a)
            and word(self.b)
            and word(self.c[:2])
        )

    def with_links(self, links: Bridges) -> Transfer:
        """Supply a fresh set of lengths and a witnessed opening."""
        return Transfer(len(self.a), len(self.b), len(self.c), links)


class Use(NamedTuple):
    """One exact witnessed placement of a moved Collection."""

    page: int
    parts: Parts
    links: Bridges


def occasions(work: Path) -> dict[int, list[tuple[int, int, int, Transfer]]]:
    """Read all uniquely placed reorderings with three explicit bridges."""
    rows: dict[int, list[tuple[int, int, int, Transfer]]] = defaultdict(list)
    with (work / "moved.tsv").open(encoding="utf-8") as f:
        for line in f:
            cols = line.rstrip("\n").split("\t")
            p, s, i, j, n, a, b, c = map(int, cols[:8])
            if n != 1:
                continue
            links = Bridges(*(tuple(v.split()) for v in cols[10:]))
            if links.left and links.right and links.opening:
                rows[p].append((s, i, j, Transfer(a, b, c, links)))
    return rows


def training(work: Path, folder: Path, end: str) -> list[Use]:
    """Read and verify every bridge and the literal A, B and C from training."""
    rows = occasions(work)
    uses = []
    for p, x, y in pairs(folder, "train"):
        for s, i, j, m in rows.get(p, ()):
            one, two = (y, x) if s else (x, y)
            supplied = bodies(one, end)[i]
            first, second = bodies(two, end)[j : j + 2]
            left, right, opening = m.links
            parts = Parts(
                first[: m.a],
                second[len(opening) : len(opening) + m.b],
                first[m.a : m.a + m.c],
            )
            prefix = (*parts.a, *left, *parts.b, *right, *parts.c)
            if supplied[: len(prefix)] != prefix or second[: len(opening)] != opening:
                raise ValueError(f"Nonmatching movement on training page {p}")
            uses.append(Use(p, parts, m.links))
    return uses


def popular(rows: list[Use]) -> list[Use]:
    """Select a family by distinct pages, breaking ties by the earliest observation."""
    pages: dict[tuple[Words, Words], set[int]] = defaultdict(set)
    for p, _, links in rows:
        pages[(links.left, links.right)].add(p)
    top = max(pages, key=lambda k: len(pages[k]))
    return [r for r in rows if (r.links.left, r.links.right) == top]


class Lengths:
    """Keep witnessed lengths and any invariant Masses at a position within that length."""

    def __init__(self, samples: Iterable[Words]) -> None:
        """Count support separately for each position in each available length."""
        columns: dict[int, list[set[str]]] = {}
        counts: Counter[int] = Counter()
        for row in samples:
            size = len(row)
            counts[size] += 1
            if size not in columns:
                columns[size] = [set() for _ in row]
            for s, w in zip(columns[size], row, strict=True):
                s.add(w)
        self.lengths = tuple(k for k, _ in counts.most_common())
        self.fixed = {
            k: {i: next(iter(c)) for i, c in enumerate(cols) if len(c) == 1}
            for k, cols in columns.items()
        }

    def accepts(self, row: Words) -> bool:
        """Use only equality and relative position as tests on the new occupants."""
        required = self.fixed.get(len(row))
        return required is not None and all(row[i] == w for i, w in required.items())


def stable(rows: list[Words]) -> Words:
    """Find the shared beginning of the third Collection."""
    result = []
    for occupants in zip(*rows, strict=False):
        if len(set(occupants)) != 1:
            break
        result.append(occupants[0])
    return tuple(result)


class Family:
    """Retain positional evidence and alternatives, never a subject list for the writer."""

    def __init__(self, rows: list[Use], end: str) -> None:
        """Separate reusable opening words and ways to repeat an earlier occupant."""
        self.end = end
        self.left, self.right = rows[0].links[:2]
        self.a = Lengths(r.parts.a for r in rows)
        self.b = Lengths(r.parts.b for r in rows)
        self.c = stable([r.parts.c for r in rows])
        tails = Counter(r.links.opening[1:] for r in rows)
        self.tail = tails.most_common(1)[0][0]
        pages: dict[str, set[int]] = defaultdict(set)
        copies: dict[int, set[str]] = defaultdict(set)
        for p, parts, links in rows:
            if links.opening[1:] == self.tail:
                first = links.opening[0]
                pages[first].add(p)
                for i in (0, -1):
                    if parts.a[i] == first:
                        copies[i].add(first)
        counts = Counter({x: len(y) for x, y in pages.items() if len(y) >= 3})
        self.options = dict(counts.most_common())
        if len(self.options) < 2 or any(len(copies[i]) < 2 for i in (0, -1)):
            raise ValueError("Insufficient evidence for stated alternatives")
        self.copy_counts = {i: len(s) for i, s in copies.items()}

    def links(self, w: str) -> Bridges:
        """Position a single first word before the invariant continuation."""
        return Bridges(self.left, self.right, (w, *self.tail))

    def valid(self, parts: Parts) -> bool:
        """Check the shared beginning of C and all invariant positions of A and B."""
        return (
            parts.usable()
            and self.a.accepts(parts.a)
            and self.b.accepts(parts.b)
            and parts.c[: len(self.c)] == self.c
        )

    def split_options(self, row: Words) -> Iterator[Parts]:
        """Use observed lengths to locate the two markers in a single opening."""
        for a in self.a.lengths:
            i = a + len(self.left)
            if row[a:i] != self.left:
                continue
            for b in self.b.lengths:
                j = i + b
                if row[j : j + len(self.right)] != self.right:
                    continue
                parts = Parts(row[:a], row[i:j], row[j + len(self.right) :])
                if self.valid(parts):
                    yield parts

    def join_options(self, row: Words) -> Iterator[tuple[Parts, Bridges]]:
        """Use the later wording to recover the interval in an earlier unit."""
        mark = row.index(self.end)
        if mark + 1 >= len(row):
            return
        first = row[mark + 1]
        links = self.links(first)
        i = mark + 1 + len(links.opening)
        if row[mark + 1 : i] != links.opening:
            return
        for a in self.a.lengths:
            parts = Parts(row[:a], row[i:], row[a:mark])
            if self.valid(parts) and first in {*self.options, parts.a[0], parts.a[-1]}:
                yield parts, links

    def join(self, row: Words) -> Words | None:
        """Require a unique inverse placement on the observed positions."""
        choices = list(self.join_options(row))
        if len(choices) != 1:
            return None
        parts, links = choices[0]
        return parts.with_links(links).join(row, self.end)


class Author:
    """Change the order of three known Collections and introduce a new opening."""

    def __init__(self, family: Family, matrix: Matrix) -> None:
        """Require independent observations of every literal opening."""
        self.family = family
        self.matrix = matrix
        if any(w not in matrix.vocabulary.labels for w in family.options):
            raise ValueError("No observation of some required opening")

    def split(self, text: Words) -> Answers:
        """Let the earlier words act both before and after the movement."""
        answers: Answers = {}
        f = self.family
        options = list(f.split_options(text))
        if len(options) != 1:
            return answers
        parts = options[0]
        opening = self.matrix.compare(parts.a + parts.c, f.options)
        opening["before"] = self.matrix.compare(text, f.options)["signed"]
        gap = ("",) * (len(text) - len(parts.a) - len(parts.c))
        opening["masked"] = self.matrix.compare(parts.a + gap + parts.c, f.options)[
            "signed"
        ]
        opening["copy_first"] = parts.a[0]
        opening["copy_last"] = parts.a[-1]
        opening["fixed"] = opening["signed"]
        for role, w in opening.items():
            change = parts.with_links(f.links(w))
            answers[role] = Move(0, len(text), change.split(text, f.end))
        return answers

    def join(self, text: Words) -> Answers:
        """Compare the recovered position of A with the most frequent earlier length."""
        answers: Answers = {}
        f = self.family
        candidates = list(f.join_options(text))
        if len(candidates) != 1:
            return answers
        parts, links = candidates[0]
        x = parts.with_links(links)
        recovered = x.join(text, f.end)
        for name in ROLES:
            answers[name] = Move(0, len(text), recovered)
        fixed = Transfer(f.a.lengths[0], x.b, x.c, x.links)
        answers["fixed"] = Move(0, len(text), fixed.join(text, f.end))
        return answers

    def propose(self, text: Words, old: Answers, *, split: bool) -> Answers:
        """Keep every source in the ledger including those outside the learned family."""
        answers: Answers = dict.fromkeys(ROLES)
        answers.update(self.split(text) if split else self.join(text))
        for role in ("joint", "across", "middle", "keep"):
            answers[role] = old[role]
        return answers


def writer() -> Author:
    """Set aside moved pages when collecting evidence for the first word."""
    data = load()
    family = Family(popular(training(WORK, SIMPLE, data.end)), data.end)
    return Author(family, Matrix(data, additional=True))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", nargs="+", choices=(*ARTICLES, "prompts"))
    args = parser.parse_args()
    rule = writer()
    for name in args.part:
        Ledger(NAME, ROLES, rule.family.end).record(name, rule.propose)
