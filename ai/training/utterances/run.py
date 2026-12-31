"""Complete a prefix by carrying observed changes through to the end of a row."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from itertools import islice
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import END, Index
from ai.training.completion.run import complete
from ai.training.corpus.encyclopedia import tokenize
from ai.training.utterances.changes import load
from ai.training.utterances.observe import DATA, MARKS, MAX_WORDS, OUT

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

    from ai.training.utterances.changes import Vote
    from ai.training.utterances.observe import Words

type Pair = tuple[int, int]
type Matrix = dict[tuple[int, int, int, int], Vote]


class Source(NamedTuple):
    """One earlier utterance with one word changed in the opening."""

    row: int
    at: int
    old: int
    new: int
    ending: Words


class Selection(NamedTuple):
    """Save the source and controls selected from the same rows."""

    chosen: Source
    active: Source
    within: Source
    earliest: Source
    latest: Source
    support: int
    sources: int
    tied: int


def mask(words: Words, i: int) -> Words:
    """Remove the Mass at i without moving either endpoint of the row."""
    return words[:i] + words[i + 1 :]


class Openings:
    """Look up all simple training rows one change from an available prompt."""

    def __init__(self, book: Index, prompts: list[Words], width: int) -> None:
        """Build only requested columns. The entries depend on no other prompt."""
        self.book = book
        self.width = width
        known = [p for p in prompts if min(p) > 0]
        self.positions: list[dict[Words, list[int]]] = [
            {mask(p, i): [] for p in known} for i in range(width)
        ]
        marks = {book.ids[m] for m in MARKS if m in book.ids}
        letters = [bool(x) and x[0].isalnum() for x in book.words]
        for n, start in enumerate(book.starts[:-1]):
            mark = book.starts[n + 1] - 2
            if not width < mark - start <= MAX_WORDS or book.text[mark] not in marks:
                continue
            prefix = tuple(book.text[start : start + width])
            if not all(letters[w] for w in book.text[start:mark]):
                continue
            for i, positions in enumerate(self.positions):
                group = positions.get(mask(prefix, i))
                if group is not None:
                    group.append(n)

    def rows(self, prefix: Words) -> Iterator[Source]:
        """Yield opportunities with exactly one different visible position."""
        if min(prefix) <= 0:
            return
        for i, positions in enumerate(self.positions):
            for n in positions[mask(prefix, i)]:
                start, stop = self.book.starts[n : n + 2]
                x = self.book.text[start + i]
                if x != prefix[i]:
                    ending = tuple(self.book.text[start + self.width : stop - 1])
                    yield Source(n, i, x, prefix[i], ending)


def connected(
    edges: dict[Pair, dict[int, int]], old: int, new: int, u: int
) -> int | None:
    """Ask for a repeated two-step conclusion through distinct intermediate Masses."""
    votes: Counter[int] = Counter()
    for middle, w in edges.get((old, u), {}).items():
        result = edges.get((middle, w), {}).get(new)
        if result is not None:
            votes[result] += 1
    if votes:
        v, count = votes.most_common(1)[0]
        if count >= 2 and count * 2 > votes.total():
            return v
    return None


class Changes:
    """Use strict majorities in both directions at two aligned positions."""

    def __init__(self, after: Matrix, before: Matrix, distance: Matrix) -> None:
        """Keep the altered forms and positions as explicit evidence."""
        self.after = after
        self.before = before
        self.distance = distance
        self.edges: dict[Pair, dict[int, int]] = defaultdict(dict)
        self.strength: Counter[Pair] = Counter()
        self.changed: dict[Pair, dict[int, int]] = defaultdict(dict)
        popular: dict[int, Counter[int]] = defaultdict(Counter)
        for (x, y, u, _), vote in after.items():
            if u != vote.word:
                popular[u][vote.word] += vote.count
            if vote.symmetric():
                self.strength[(x, y)] += vote.count
                self.edges[(x, u)][y] = vote.word
                if u != vote.word:
                    self.changed[(x, y)][u] = vote.count
        self.modal = {u: c.most_common(1)[0][0] for u, c in popular.items()}

    def select(self, sources: Iterable[Source]) -> Selection | None:
        """Prefer the best attested change in the opening, then earliest row."""
        chosen = active = within = earliest = latest = None
        best = -1
        leading = same = (-1, -1, -1)
        total = tied = 0
        for source in sources:
            total += 1
            pair = (source.old, source.new)
            strength = self.strength[pair]
            if strength > best:
                best = strength
                chosen = source
                tied = 1
            elif strength == best:
                tied += 1
                if chosen and source.row < chosen.row:
                    chosen = source
            responses = self.changed.get(pair)
            support = (
                max(responses.get(w, 0) for w in source.ending) if responses else 0
            )
            if (support, strength, -source.row) > leading:
                leading = support, strength, -source.row
                active = source
            if (strength, support, -source.row) > same:
                same = strength, support, -source.row
                within = source
            if earliest is None or source.row < earliest.row:
                earliest = source
            if latest is None or source.row > latest.row:
                latest = source
        if chosen and active and within and earliest and latest:
            return Selection(
                chosen, active, within, earliest, latest, best, total, tied
            )
        return None

    def changed_tail(self, source: Source) -> Words:
        """Apply the main one-way rule to any selected source."""
        tail = []
        for word in source.ending:
            vote = self.after.get((source.old, source.new, word, 0))
            tail.append(vote.word if vote else word)
        return tuple(tail)

    def bridge(self, x: int, y: int, u: int) -> int:
        """Require a two-step majority in both directions before adding a change."""
        if (x, y, u, 0) in self.after:
            return u
        v = connected(self.edges, x, y, u)
        if v and u != v and connected(self.edges, y, x, v) == u:
            return v
        return u

    def continuations(self, source: Source, width: int) -> dict[str, Words]:
        """Keep the same source and vary the changes applied to it."""
        x, y = source.old, source.new
        tails: dict[str, list[int]] = defaultdict(list)
        direct = self.changed_tail(source)
        changed = [
            i
            for i, (u, v) in enumerate(zip(source.ending, direct, strict=True))
            if u != v
        ]
        strongest = max(
            changed,
            key=lambda i: self.after[(x, y, source.ending[i], 0)].count,
            default=-1,
        )
        last = (x, y)
        for i, (u, new) in enumerate(zip(source.ending, direct, strict=True)):
            forward = self.after.get((x, y, u, 0))
            step = self.after.get((*last, u, 0))
            moved = step.word if step else new
            tails["walk"].append(moved)
            if moved != u:
                last = u, moved
            tails["copy"].append(u)
            tails["repeat"].append(y if x == u else u)
            tails["oneway"].append(new)
            tails["both"].append(new if forward and forward.symmetric() else u)
            tails["one"].append(new if i == strongest else u)
            tails["common"].append(self.modal[u] if new != u else u)
            tails["bridge"].append(new if new != u else self.bridge(x, y, u))
            for rule, table, key in (
                ("distance", self.distance, (x, y, u, width + i - source.at)),
                ("before", self.before, (x, y, u, 0)),
                ("swap", self.after, (y, x, u, 0)),
            ):
                vote = table.get(key)
                tails[rule].append(vote.word if vote else u)
        return {name: tuple(tail) for name, tail in tails.items()}


def tables(folder: Path = OUT) -> Changes:
    """Read the three tables of observations."""
    return Changes(
        load("after", folder), load("before", folder), load("distance", folder)
    )


def reply(changes: Changes, result: Selection, width: int) -> dict[str, Words]:
    """Apply the same projection under the other source selection rules."""
    outputs = changes.continuations(result.chosen, width)
    for label, source in (
        ("early", result.earliest),
        ("late", result.latest),
        ("active", result.active),
        ("tiebreak", result.within),
    ):
        outputs[label + "_copy"] = source.ending
        outputs[label] = changes.changed_tail(source)
    return outputs


def spell(book: Index, row: Words) -> str:
    """Display the Masses with their original token boundaries."""
    return " ".join(book.words[w] for w in row)


def trace(
    book: Index, changes: Changes, source: Source, ending: Words, *, walk: bool
) -> None:
    """Show the exact evidence used when the origin moves again."""
    first = (source.old, source.new)
    last = first
    for u, v in zip(source.ending, ending, strict=True):
        if u == v:
            forward = changes.after.get((*first, u, 0))
            if not walk or not forward or forward.word == u:
                continue
        active = last if walk and (*last, u, 0) in changes.after else first
        x, y = active
        vote = changes.after[(*active, u, 0)]
        if vote.word != v:
            raise ValueError("Unexplained change")
        print(
            f"  {book.words[x]} → {book.words[y]} accompanies {book.words[u]} → {book.words[v]}",
            f"({vote.count}/{vote.forward} forward, {vote.count}/{vote.backward} backward)",
        )
        if u != v:
            last = u, v


def fallback(book: Index, prompt: str) -> None:
    """Give the nearest-position result if the opening did not match."""
    words = tokenize(prompt).split()
    steps = complete(book, words, "nearest", 16)
    ending = spell(book, tuple(s.word for s in steps if s.word != END))
    print("no matching opening, nearest", prompt, "→", ending or "[no evidence]")


def explain(
    book: Index, changes: Changes, prompt: str, *, controls: bool = False
) -> None:
    """Print the source row, projected continuation and its directed counts."""
    prefix = tuple(book.encode(tokenize(prompt).split()))
    width = len(prefix)
    if not prefix or min(prefix) <= 0 or width >= MAX_WORDS:
        fallback(book, prompt)
        return
    openings = Openings(book, [prefix], width)
    result = changes.select(openings.rows(prefix))
    if result is None:
        fallback(book, prompt)
        return
    source = result.chosen
    start, stop = book.starts[source.row : source.row + 2]
    with (
        (DATA / "train.ids").open(encoding="utf-8") as ids,
        (DATA / "train.owners").open(encoding="utf-8") as owners,
    ):
        uid = next(islice(ids, source.row, None)).strip()
        owner = next(islice(owners, source.row, None)).strip()
    print("Tatoeba", uid, owner, spell(book, tuple(book.text[start : stop - 1])))
    print("opening", book.words[source.old], "→", book.words[source.new])
    answers = reply(changes, result, width)
    for rule in ("copy", "oneway", "walk", "bridge"):
        tail = answers[rule]
        print(rule, prompt, "→", spell(book, tail))
        if rule in {"oneway", "walk"}:
            trace(book, changes, source, tail, walk=rule == "walk")
    if controls:
        for rule, tail in answers.items():
            if rule not in {"copy", "oneway", "walk", "bridge"}:
                print(rule, prompt, "→", spell(book, tail))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prompts", nargs="+")
    parser.add_argument("--controls", action="store_true")
    options = parser.parse_args()
    index = Index(DATA / "index")
    mapping = tables()
    for question in options.prompts:
        explain(index, mapping, question, controls=options.controls)
