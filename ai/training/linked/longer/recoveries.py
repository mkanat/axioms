"""An exploratory check of exact recoveries, mixed with misses for blind reading."""

from __future__ import annotations

import argparse
import hashlib
from collections import Counter, defaultdict
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.prepare import number
from ai.training.linked.longer.collect import OUT
from ai.training.linked.longer.evaluate import PRIMARY, read
from ai.training.linked.questions import utterances

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.linked.longer.evaluate import Trial


FILE = Path(__file__).with_name("recoveries.tsv")


class Case(NamedTuple):
    """An exact or missed recovery in one preselected kind of comparison."""

    name: str
    hit: bool
    text: str

    def key(self) -> str:
        """Present identical pairs only once regardless of number of panels."""
        return hashlib.sha256(("pair " + self.text).encode()).hexdigest()[:12]


def selection(a: Trial, b: Trial | None) -> Iterator[tuple[str, Trial, str]]:
    """Find cases where long Collections or indirect changes could matter."""
    if a.required() >= 3:
        yield "wide", a, PRIMARY
        if b and a.guesses[PRIMARY][2:] not in b.answers:
            yield "extra", b, PRIMARY
    if a.required() and a.guesses["common_new"]:
        yield "via", a, "common_new"


def chosen() -> Iterator[Case]:
    """Read every hit and mix in an equal number of misses from the same condition."""
    hits: Counter[str] = Counter()
    misses: dict[str, list[Case]] = defaultdict(list)
    for a, b in read("test", utterances("test")):
        for tag, t, method in selection(a, b):
            answer = t.guesses[method]
            ok = answer in t.answers
            line = " ".join(t.prompt.source) + "\t" + " ".join(t.prompt.prefix + answer)
            case = Case(tag, ok, line)
            if ok:
                hits[tag] += 1
                yield case
            else:
                misses[tag].append(case)
    for tag, data in sorted(misses.items()):
        yield from sorted(data, key=lambda c: number("read " + c.text))[: hits[tag]]


def generate() -> None:
    """Hide order, sources, panel and correctness from readers."""
    records = {c.key(): c.text for c in chosen()}
    path = OUT / "recoveries.tsv"
    with path.open("w", encoding="utf-8") as data:
        for key, line in sorted(records.items()):
            print(key, line, sep="\t", file=data)
    print(path, len(records))


def score() -> None:
    """Record whether both judges endorsed natural English and the original assertion."""
    rows = FILE.read_text(encoding="utf-8").splitlines()
    ratings = {k: (int(x), int(y)) for k, x, y in map(str.split, rows)}
    if len(ratings) != len(rows) or {v for pair in ratings.values() for v in pair} - {
        0,
        1,
        2,
    }:
        raise ValueError("Invalid ratings")
    seen: set[str] = set()
    stats: dict[tuple[str, bool], Counter[str]] = defaultdict(Counter)
    for c in chosen():
        seen.add(c.key())
        x, y = ratings[c.key()]
        s = stats[(c.name, c.hit)]
        s["N"] += 1
        s["agreement"] += x == y
        s["natural"] += min(x, y) >= 1
        s["preserved"] += min(x, y) == 2
    if seen != ratings.keys():
        raise ValueError("Changed prompts")
    for key, s in stats.items():
        print(*key, dict(s))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--score", action="store_true")
    if parser.parse_args().score:
        score()
    else:
        generate()
