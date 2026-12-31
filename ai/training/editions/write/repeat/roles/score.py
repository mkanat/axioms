"""Grade exact forms, order, and longer responses using the reference only here."""

from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from ai.training.corpus.editions.lookup import rows
from ai.training.editions.write.repeat.cases import DATA, FRESH, TRANSFER, Truth
from ai.training.editions.write.repeat.controlled import Count, History, Trial, select
from ai.training.editions.write.repeat.roles.run import (
    ARMS,
    AUTHORED,
    NEW,
    SPLITS,
    directions,
    inputs,
    responses,
)
from ai.training.editions.write.repeat.roles.verify import AUTHORS, OUTPUT, verify
from ai.training.editions.write.repeat.score import Context, Hit
from ai.training.editions.write.run import WIDE
from ai.training.editions.write.score import Exposure

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.editions.write.repeat.cases import Case
    from ai.training.editions.write.repeat.run import Response
    from ai.training.editions.write.run import Direction

FOCUS = ARMS.index("letters")


@dataclass
class Vocabulary:
    """Keep the spellings and ordered combinations seen in the two training sets."""

    all: set[str] = field(default_factory=set)
    target: set[str] = field(default_factory=set)
    history: History = field(default_factory=History)

    @classmethod
    def prepare(cls, split: str) -> Vocabulary:
        """Read the target ASV and also take a union over all six editions."""
        first = {y[0] for p in inputs(split) for y in (p.singular, p.plural)}
        v = cls()
        for row in rows("train"):
            for line in row.text.values():
                v.all.update(w.casefold() for w in line)
            z = tuple(w.casefold() for w in row.text[TRANSFER.b])
            v.target.update(z)
            v.history.enter(z, first)
        return v


def confirm(split: str, d: Direction) -> None:
    """Verify the old reference-free writing attempts against the sealed records."""
    if split == NEW:
        return
    original = FRESH if split in AUTHORED else split
    first = DATA / f"{original}.{d.name}"
    second = OUTPUT / f"{split}.{d.name}"
    with (
        (first / "requests").open(encoding="utf-8") as requests,
        (first / "answers").open(encoding="utf-8") as answers,
        (second / "questions").open(encoding="utf-8") as questions,
        (second / "old").open(encoding="utf-8") as old,
    ):
        # Early and Near can share an identical opening, including an
        # identical source cursor. Whichever is read first must agree.
        for q, x in zip(questions, old, strict=True):
            for r, a in zip(requests, answers, strict=True):
                if q == r:
                    if a != x:
                        raise ValueError("Mismatch with original response")
                    break
            else:
                raise ValueError("Missing earlier response")


def paired(split: str) -> Iterator[tuple[str, str, str, Trial, Trial]]:
    """Pair both supplied openings after rechecking earlier outputs."""
    confirm(split, TRANSFER)
    seq = iter(responses(TRANSFER, split))
    seen = set()
    for row, p in enumerate(inputs(split)):
        if p.source in seen:
            raise ValueError("Duplicate current source")
        seen.add(p.source)
        group = [Trial.read(*next(seq)) for _ in range(4)]
        for i, k in enumerate(("early", "near")):
            a, b = group[i], group[i + 2]
            if a.t.q.prefix[1:] != b.t.q.prefix[1:]:
                raise ValueError("Number can leak from visible wording")
            for z, num in [(a, "singular"), (b, "plural")]:
                if (z.t.row, z.t.kind, z.t.label) != (row, k, p.label + "-" + num):
                    raise ValueError("Mismatched request order")
            if k == "near" and (
                a.continuation(0) != b.continuation(0) or len(a.t.q.prefix) <= WIDE
            ):
                raise ValueError("Base should have identical evidence here")
            yield p.key, k, p.label, a, b
    if next(seq, None) is not None:
        raise ValueError("Extra attempt")


def panels(key: str, a: Trial, b: Trial, v: Vocabulary, ex: Exposure) -> Iterator[str]:
    """Check absence of the desired spelling itself and of its unaltered source."""
    yield from select(a, b, v.history, ex)
    if not a.t.label.startswith("subject"):
        return
    if key[:-2] in AUTHORS:
        yield "common_task" if int(key[-2:]) <= 12 else "uncommon_task"
    j = a.t.q.j + 1
    w = a.t.q.x[j]
    d = a.t.y[j]
    if d not in v.target:
        yield "unseen_target"
    if d not in v.all:
        yield "unseen_six_editions"
        if d not in a.t.q.x and d not in a.t.q.prefix:
            yield "new_spelling"
        if w not in v.all:
            yield "unseen_both_forms"
    if w not in v.all:
        yield "unseen_source"


def challenge(split: str) -> None:
    """Retain per-author counts so the settings can be inspected separately."""
    if split == NEW:
        for name in AUTHORS:
            verify(name)
    v = Vocabulary.prepare(split)
    ex = Exposure.build("test", words_only=False)
    counts: dict[tuple[str, str, str, str, str], Count] = defaultdict(Count)
    for key, start, role, a, b in paired(split):
        for panel in panels(key, a, b, v, ex):
            for m, arm in enumerate(ARMS):
                counts[(key[:-2], start, role, panel, arm)].add(a, b, m)
    with (OUTPUT / f"{split}.tsv").open("w", encoding="utf-8") as f:
        print(
            "author",
            "start",
            "role",
            "panel",
            "method",
            *vars(Count()),
            sep="\t",
            file=f,
        )
        for k, n in counts.items():
            print(*k, *vars(n).values(), sep="\t", file=f)


@dataclass
class Progress:
    """Exact outcomes on ordinary passages using every Near opening."""

    n: int = 0
    candidate: int = 0
    n2: int = 0
    n6: int = 0
    altered: int = 0
    word: int = 0
    two: int = 0
    six: int = 0
    whole: int = 0
    word_up: int = 0
    word_down: int = 0
    two_up: int = 0
    two_down: int = 0
    six_up: int = 0
    six_down: int = 0

    def add(
        self, t: Case, r: Response, k: int, records: list[Hit], *, candidate: bool
    ) -> None:
        """Use Letters as the focus when recording paired gains."""
        remaining = len(t.y) - len(t.q.prefix)
        now = records[k]
        focus = records[FOCUS]
        self.n += 1
        self.candidate += candidate
        self.n2 += remaining >= 2
        self.n6 += remaining >= WIDE
        self.altered += r.answer[k] != r.answer[0]
        self.word += now.word
        self.two += now.two
        self.six += now.six
        self.whole += r.answer[k][:-1] == t.y
        self.word_up += focus.word and not now.word
        self.word_down += now.word and not focus.word
        self.two_up += focus.two and not now.two
        self.two_down += now.two and not focus.two
        self.six_up += focus.six and not now.six
        self.six_down += now.six and not focus.six


def groups(t: Case, *, candidate: bool) -> Iterator[str]:
    """Keep cases with a discovered alternative visible."""
    yield "all"
    if candidate:
        yield "candidate"
    if t.q.x[t.q.i] == "you":
        yield "you"
    p = t.locate()
    if p:
        yield "located"
        if t.y[p.first] == t.y[p.second]:
            yield "same"
        elif t.q.x[t.q.i] == t.y[p.second]:
            yield "literal"
        else:
            yield "third"


def natural(d: Direction, split: str) -> dict[tuple[str, str], Progress]:
    """Read answers to unselected openings separately from constructed cases."""
    confirm(split, d)
    counts: dict[tuple[str, str], Progress] = defaultdict(Progress)
    trace = OUTPUT / f"{split}.{d.name}" / "trace"
    with trace.open(encoding="utf-8") as file:
        for (t, r), line in zip(responses(d, split), file, strict=True):
            if len(t.y) == len(t.q.prefix):
                continue
            candidate = line.rstrip("\n") != "-"
            c = Context.read(t, r, Truth(t.q.prior, len(t.q.prefix)))
            hits = [Hit.obtain(c, y) for y in r.answer]
            for group in groups(t, candidate=candidate):
                for k, name in enumerate(ARMS):
                    counts[(group, name)].add(t, r, k, hits, candidate=candidate)
    return counts


def ordinary(split: str) -> None:
    """Compare all directions and all visible openings before the second occurrence."""
    with (OUTPUT / f"{split}.tsv").open("w", encoding="utf-8") as f:
        print("direction", "panel", "method", *vars(Progress()), sep="\t", file=f)
        for d in directions(split):
            for key, n in natural(d, split).items():
                print(d.name, *key, *vars(n).values(), sep="\t", file=f)
            print(split, d.name, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=SPLITS)
    s = parser.parse_args().split
    if s in AUTHORED:
        challenge(s)
    else:
        ordinary(s)
