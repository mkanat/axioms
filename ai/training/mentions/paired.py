"""Hold a spelling fixed while changing either its extent or its surroundings."""

from __future__ import annotations

import argparse
from collections import defaultdict
from typing import TYPE_CHECKING

from ai.training.corpus.links.lookup import References
from ai.training.mentions.edges import (
    METHODS,
    Label,
    Observed,
    labelled,
    omitted,
    priority,
    rows,
)
from ai.training.mentions.prepare import OUT, PROSE, WIDTH

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

type Pair = tuple[Label, Label]
type Phrase = tuple[str, ...]


def order(q: Label) -> bytes:
    """Break ties between occurrences independently of our guesses."""
    return priority(q.row, q.start)


def different(links: list[Label], obs: Observed, *, fixed: bool) -> Iterator[Pair]:
    """Pair single and multiple words on different articles, once per anchor form."""
    possible: dict[str, list[Label]] = defaultdict(list)
    for q in links:
        possible[q.source[q.anchor]].append(q)
    idx = METHODS.index("Capital")
    for group in possible.values():
        group.sort(key=order)
        matches: dict[tuple[int, int], list[Label]] = defaultdict(list)
        for q in group:
            if len(q.phrase) == 1:
                case = obs.guesses_at(q.key + q.anchor)[idx] if fixed else (0, 0)
                matches[case].append(q)
        for q in group:
            if len(q.phrase) > 1:
                case = obs.guesses_at(q.key + q.anchor)[idx] if fixed else (0, 0)
                s = next((s for s in matches[case] if q.page != s.page), None)
                if s:
                    yield s, q
                    break


def transfer(
    split: str, links: list[Label], obs: Observed, flags: set[int]
) -> Iterator[Pair]:
    """Copy an extent as a hypothesis to identical words with no extracted label."""
    wanted: dict[Phrase, Label] = {}
    sizes: dict[str, set[int]] = defaultdict(set)
    for q in sorted(links, key=order):
        if 2 <= len(q.phrase) <= WIDTH:
            wanted.setdefault(q.phrase, q)
            sizes[q.phrase[0]].add(len(q.phrase))
    matches: dict[Phrase, Label] = {}
    pages = (PROSE / f"{split}.ids").read_text(encoding="utf-8").splitlines()
    with References(split) as refs:
        for key, row, words in rows(split):
            if row in flags:
                continue
            page = int(pages[row])
            used = {i for s in refs.links(row) for i in range(s.start, s.stop)}
            for i, token in enumerate(words):
                if i in used or token not in sizes:
                    continue
                for length in sizes[token]:
                    phrase = words[i : i + length]
                    source = wanted.get(phrase)
                    if source is None or len(phrase) != length or page == source.page:
                        continue
                    if not used.isdisjoint(range(i, i + length)):
                        continue
                    b = Label(
                        key,
                        page,
                        row,
                        i,
                        i + length,
                        i + source.actual[0],
                        words,
                        repeated=False,
                    )
                    if obs.reused(b):
                        continue
                    if phrase not in matches or order(b) < order(matches[phrase]):
                        matches[phrase] = b
    for phrase, partner in matches.items():
        yield wanted[phrase], partner


def score(name: str, obs: Observed, pairs: Iterable[Pair]) -> None:
    """Show how often the two judgments are simultaneously useful."""
    counts = [[0] * 4 for _ in METHODS]
    pages: set[int] = set()
    n = 0
    for a, b in pairs:
        pages.update([a.page, b.page])
        n += 1
        for c, x, y in zip(
            counts,
            obs.guesses_at(a.key + a.anchor),
            obs.guesses_at(b.key + b.anchor),
            strict=True,
        ):
            c[0] += x == a.actual
            c[1] += y == b.actual
            c[2] += x == a.actual and y == b.actual
            c[3] += x == y
    print(name, n, len(pages))
    for method, c in zip(METHODS, counts, strict=True):
        print(method, *c)


def check(split: str) -> None:
    """Use only the panel free of nine-token reuse and whole-row duplicates."""
    flags = omitted(split)
    obs = Observed(OUT / split)
    links = [q for q in labelled(split, flags) if not (q.repeated or obs.reused(q))]
    print("group pairs pages")
    print("method first second both same_prediction")
    score("single_multiple", obs, different(links, obs, fixed=False))
    score("same_capital", obs, different(links, obs, fixed=True))
    score("linked_unlabelled", obs, transfer(split, links, obs, flags))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    check(parser.parse_args().split)
