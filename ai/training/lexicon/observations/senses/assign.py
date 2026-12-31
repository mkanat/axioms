"""Freeze one comparison per spelling, independently of the book agreements."""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from itertools import combinations, groupby, product
from typing import TYPE_CHECKING, NamedTuple

from ai.training.lexicon.observations.senses.cases import digest, examples
from ai.training.lexicon.observations.senses.propose import frames, proposals
from ai.training.lexicon.observations.senses.screen import WORK, ids
from ai.training.lexicon.observations.senses.training import TRAIN, numbers

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.lexicon.observations.senses.cases import Example
    from ai.training.lexicon.observations.senses.propose import Proposals


class Screen(NamedTuple):
    """Four tests for common alphabetic sequences."""

    pg: int
    prior: int
    pg_four: int
    prior_four: int

    @property
    def kept(self) -> bool:
        """Both principal overlap checks passed."""
        return not (self.pg or self.prior)

    @property
    def strict(self) -> bool:
        """No known shared four words covering the target either."""
        return self.kept and not (self.pg_four or self.prior_four)


def copies() -> dict[int, Screen]:
    """Use only the copy checks for the exact input IDs."""
    out: dict[int, Screen] = {}
    with (WORK / "overlap.tsv").open(encoding="utf-8") as f:
        for line in f:
            index, pg, prior, a, b = map(int, line.split())
            if index in out:
                raise ValueError("Repeated example")
            out[index] = Screen(pg, prior, a, b)
    return out


def inventory() -> dict[int, Example]:
    """Report all discarded texts, without inspecting their scores."""
    flags = copies()
    keep: dict[int, Example] = {}
    counts: defaultdict[str, Counter[str]] = defaultdict(Counter)
    for i, item in examples():
        mark = flags.pop(i)
        counts[item.kind].update(
            {
                "all": 1,
                "pg": mark.pg,
                "earlier": mark.prior,
                "both": mark.pg and mark.prior,
                "kept": int(mark.kept),
                "strict": int(mark.strict),
            }
        )
        if mark.kept:
            keep[i] = item
    if flags:
        raise ValueError("Unexpected copy checks")
    for source, count in sorted(counts.items()):
        print(source, "screen", dict(count))
    return keep


def frequencies(vocab: set[str]) -> dict[str, int]:
    """Read counts independent of all eligibility checks."""
    counts = numbers(TRAIN / "exposure.bin")
    return {w: counts[c] if c < len(counts) else 0 for w, c in ids(vocab).items()}


class Choice(NamedTuple):
    """A named comparison or a continuation exercise with two withheld answers."""

    arm: str
    first: int
    second: int
    y: str = ""
    z: str = ""

    def rank(self, a: Example, b: Example) -> tuple[str, str]:
        """Prefer one entry and pair of senses before choosing the occurrences."""
        return (
            digest(self.arm, a.kind, a.head, a.entry, a.sense, b.sense, self.y, self.z),
            digest(self.arm, a.entry, a.sense, a.ordinal, b.sense, b.ordinal),
        )


def eligible(a: Example, b: Example) -> bool:
    """Compare different readings in one entry, within one type of source."""
    return (
        a.entry == b.entry
        and a.kind == b.kind
        and a.head == b.head
        and a.sense != b.sense
        and a.gloss != b.gloss
        and a.tokens != b.tokens
        and (a.kind == "example" or a.reference != b.reference)
    )


class Pool(NamedTuple):
    """Resources known before any comparison of actual columns."""

    names: Proposals
    open_heads: set[str]
    count: dict[str, int]

    def pairs(self, i: int, a: Example, j: int, b: Example) -> Iterator[Choice]:
        """Ask only predeclared questions of the two senses."""
        x = a.head
        if not eligible(a, b):
            return
        if x in self.open_heads and a.prefix() and b.prefix():
            yield Choice("continue", i, j)
        if not self.count[x]:
            return
        exclude = {x, *a.tokens, *b.tokens}
        left = [y for y in a.menu if self.count[y] and y not in exclude]
        right = [z for z in b.menu if self.count[z] and z not in exclude]
        actual = self.names.get(x, {})
        for y in left:
            if y in actual:
                yield Choice("discovered", i, j, y)
        for z in right:
            if z in actual:
                yield Choice("discovered", j, i, z)
        for y, z in product(left, right):
            if y == z:
                raise ValueError("Link is not exclusive")
            yield Choice("both", i, j, y, z)

    def control(self, a: Example, b: Example, y: str) -> str:
        """Match a proposal on exposure without consulting any lexical data."""
        x = a.head
        forbidden = {x, y, *a.tokens, *b.tokens}
        candidates = [z for z in self.names[x] if self.count[z] and z not in forbidden]
        return min(
            candidates,
            key=lambda z: (abs(self.count[y] - self.count[z]), digest(x, y, z)),
            default="",
        )


def select(kept: dict[int, Example], pool: Pool) -> Iterator[tuple[str, str, Choice]]:
    """Require a single answer per head, source and question, including abstentions."""
    items: dict[tuple[str, str, str], tuple[tuple[str, str], Choice]] = {}
    for _, group in groupby(kept.items(), key=lambda t: (t[1].entry, t[1].kind)):
        for (i, a), (j, b) in combinations(group, 2):
            for candidate in pool.pairs(i, a, j, b):
                key = (a.kind, a.head, candidate.arm)
                rank = candidate.rank(kept[candidate.first], kept[candidate.second])
                value = (rank, candidate)
                if key not in items or items[key] > value:
                    items[key] = value
    for (kind, x, _), (_, chosen) in sorted(items.items()):
        if chosen.arm == "discovered":
            z = pool.control(kept[chosen.first], kept[chosen.second], chosen.y)
            yield kind, x, chosen._replace(z=z)
            continue
        yield kind, x, chosen


def selected() -> Iterator[tuple[str, str, Choice]]:
    """Read the held-out answer key and fixed subset of cases."""
    with (WORK / "choices.jsonl").open(encoding="utf-8") as f:
        for line in f:
            kind, x, arm, i, j, y, z = json.loads(line)
            yield kind, x, Choice(arm, i, j, y, z)


def run() -> None:
    """Commit all comparison identities to a local answer file."""
    kept = inventory()
    names = proposals()
    vocab = set(names)
    for choices in names.values():
        vocab.update(choices)
    for example in kept.values():
        vocab.update((example.head, *example.menu))
    pool = Pool(names, set(frames()), frequencies(vocab))
    counts: Counter[tuple[str, str]] = Counter()
    with (WORK / "choices.jsonl").open("w", encoding="utf-8") as f:
        for kind, x, chosen in select(kept, pool):
            counts[(kind, chosen.arm)] += 1
            print(json.dumps([kind, x, *chosen], ensure_ascii=False), file=f)
    for key, amount in sorted(counts.items()):
        print(*key, amount, "heads")


if __name__ == "__main__":
    run()
