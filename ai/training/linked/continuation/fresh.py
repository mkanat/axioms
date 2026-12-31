"""Check two hand-written pairs of openings at a time with the key withheld."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from itertools import batched
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.encyclopedia import tokenize
from ai.training.corpus.tatoeba import DEST, digest
from ai.training.linked.continuation.evaluate import PRIMARY
from ai.training.linked.continuation.panel import OUT, Prompt
from ai.training.linked.continuation.run import Catalog, continue_from

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.linked.questions import Words

HERE = Path(__file__).parent
PANELS = ("fern", "grace")
OUTPUT = OUT / "fresh.jsonl"


def words(text: str) -> Words:
    """Use the common English tokenization and comparison convention."""
    return tuple(tokenize(text).casefold().split())


def queries(panel: str) -> Iterator[Prompt]:
    """Validate the neighboring pairs without reading the reference endings."""
    with (HERE / f"{panel}.tsv").open(encoding="utf-8") as data:
        for line in data:
            a, p = line.rstrip("\n").split("\t")
            query = Prompt(words(a), words(p))
            if len(query.prefix) != 2 or query.source[:2] == query.prefix:
                raise ValueError("Expected changed two-word beginning")
            yield query


def generate() -> None:
    """Freeze the proposals before opening either answer key."""
    OUT.mkdir(parents=True, exist_ok=True)
    book = Catalog()
    with OUTPUT.open("w", encoding="utf-8") as stream:
        for name in PANELS:
            for t in queries(name):
                outcome = [name, t, continue_from(book, t).guesses]
                print(json.dumps(outcome, sort_keys=True), file=stream)
    print(OUTPUT, digest(OUTPUT))


class Example(NamedTuple):
    """One supplied utterance and the completions proposed by each rule."""

    name: str
    text: Prompt
    guesses: dict[str, Words]


def examples() -> Iterator[Example]:
    """Verify the saved prompts against the public pair list."""
    with OUTPUT.open(encoding="utf-8") as saved:
        inputs = ((name, t) for name in PANELS for t in queries(name))
        for line, (panel, t) in zip(saved, inputs, strict=True):
            name, (a, p), options = json.loads(line)
            if name != panel or t != Prompt(tuple(a), tuple(p)):
                raise ValueError("Prompts have changed")
            yield Example(name, t, {k: tuple(v) for k, v in options.items()})


def eligibility(items: list[Example], labels: list[Words]) -> None:
    """Check the supplied words and the possibility of copying whole rows."""
    requested = {t.text.source for t in items}
    requested.update(t.text.prefix + r for t, r in zip(items, labels, strict=True))
    found: set[Words] = set()
    vocabulary: set[str] = set()
    with (DEST / "train.txt").open(encoding="utf-8") as source:
        for line in source:
            entry = tuple(line.casefold().split())
            vocabulary.update(entry)
            if entry in requested:
                found.add(entry)
    print("Distinct sources and targets", len(requested), "seen", len(found))
    for name in PANELS:
        unseen = [
            (t, r)
            for t, r in zip(items, labels, strict=True)
            if t.name == name and set(t.text.source) - vocabulary
        ]
        hits = sum(t.guesses[PRIMARY] == r for t, r in unseen)
        print(name, "unknown in source", len(unseen), "exact", hits)


def references() -> Iterator[Words]:
    """Load the two sealed answer files separately from prediction."""
    for name in PANELS:
        lines = (HERE / f"{name}-key.txt").read_text(encoding="utf-8").splitlines()
        if len(lines) != sum(1 for _ in queries(name)):
            raise ValueError("Wrong number of answers")
        yield from map(words, lines)


def score() -> None:
    """Require each new first word and report paired assignment outcomes."""
    items = list(examples())
    targets = list(references())
    eligibility(items, targets)
    reports = {name: Counter[str]() for name in PANELS}
    for left, right in batched(zip(items, targets, strict=True), 2):
        (a, x), (b, y) = left, right
        if a.name != b.name or a.text.prefix != b.text.prefix or x[0] == y[0]:
            raise ValueError("Mismatched prompt pair")
        s = reports[a.name]
        for t, r in (left, right):
            s["N"] += 1
            s["new"] += any(
                w[0].isalnum() and w not in t.text.source + t.text.prefix for w in r
            )
            s["first_new"] += r[0] not in t.text.source + t.text.prefix
            s["first_new_hit"] += (
                r[0] not in t.text.source + t.text.prefix
                and t.guesses[PRIMARY][:1] == r[:1]
            )
            for method, ending in t.guesses.items():
                s[method] += ending == r
                s[method + "_next"] += ending[:1] == r[:1]
        for method, u in a.guesses.items():
            v = b.guesses[method]
            s[method + "_pair"] += u == x and v == y
            s[method + "_first_pair"] += u[:1] == x[:1] and v[:1] == y[:1]
            s[method + "_swapped"] += u[:1] == y[:1] and v[:1] == x[:1]
            s[method + "_same"] += u[:1] == v[:1]
    for name, counts in reports.items():
        print(
            name,
            counts["N"],
            counts["new"],
            counts["first_new"],
            counts["first_new_hit"],
        )
        for mode in ("copy", "shift", "mass", "count", "align", PRIMARY):
            print(
                mode,
                *[
                    counts[mode + suffix]
                    for suffix in (
                        "",
                        "_next",
                        "_pair",
                        "_first_pair",
                        "_swapped",
                        "_same",
                    )
                ],
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--score", action="store_true")
    if parser.parse_args().score:
        score()
    else:
        generate()
