"""Predict the inserted Mass from an unfinished restatement without its source."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import Index
from ai.training.completion.positions import next_mass
from ai.training.discover_movements.discovery import observe
from ai.training.discover_movements.mine import DATA
from ai.training.discover_movements.replay import sources
from ai.training.discover_movements.write import (
    Boundary,
    choose,
    edges,
    majority,
    priority,
    slots,
    split,
)

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

    from ai.training.discover_movements.mine import Aligned, Words
    from ai.training.discover_movements.replay import Probe
    from ai.training.discover_movements.write import Parts, Scores


class Opening(NamedTuple):
    """The visible beginning, and the withheld next Masses for scoring."""

    prompt: Words
    answers: frozenset[str]


def examples(panel: Sequence[Probe]) -> list[Opening]:
    """Remove the source and allow each available reference for that opening."""
    out: dict[Words, set[str]] = defaultdict(set)
    for q in panel:
        for reference in q.expected:
            out[q.prefix].add(reference[len(q.prefix)])
    return [Opening(k, frozenset(a)) for k, a in out.items()]


def rank(x: Words) -> bytes:
    """Order eligible controls independently of their next word."""
    return sha256(("displaced/" + " ".join(x)).encode()).digest()


def controls(part: str, known: Sequence[Opening]) -> dict[str, list[Opening]]:
    """Find ordinary prompts, including controls matched on final word and length."""
    slots = {(len(x.prompt), x.prompt[-1]) for x in known}
    hidden = {x.prompt for x in known}
    lines = []
    by_last: dict[tuple[int, str], list[Opening]] = defaultdict(list)
    with (DATA / f"{part}.txt").open(encoding="utf-8") as f:
        for s in f:
            w = tuple(s.casefold().split())
            if not 4 <= len(w) <= 16:
                continue
            for p in range(2, len(w)):
                k = p, w[p - 1]
                if p != 4 and k not in slots:
                    continue
                pref = w[:p]
                if pref in hidden:
                    continue
                hidden.add(pref)
                q = Opening(pref, frozenset([w[p]]))
                if k in slots:
                    by_last[k].append(q)
                if p == 4:
                    lines.append(q)
    for rows in by_last.values():
        rows.sort(key=lambda q: rank(q.prompt), reverse=True)
    good = []
    matching = []
    for x in sorted(known, key=lambda q: rank(q.prompt)):
        names = by_last[(len(x.prompt), x.prompt[-1])]
        if names:
            good.append(x)
            matching.append(names.pop())
    return {
        "movement": list(known),
        "matched": good,
        "other": matching,
        "ordinary": sorted(lines, key=lambda q: rank(q.prompt))[:1024],
    }


class Prefix:
    """Drop every Collection after the inserted Mass from the alignment."""

    def __init__(self, items: Sequence[Aligned]) -> None:
        """Retain the edges and the most specific origin in the visible part."""
        order = items[0].order.after
        self.parts = order[: order.index(0)]
        projected = [
            (tuple(t.pieces[i - 1] for i in self.parts), t.order.add) for t in items
        ]
        self.table, self.prior = slots(projected)
        self.clues, self.order = priority(self.table, 2 * len(self.parts))
        self.edges = Boundary([parts for parts, _ in projected])
        self.most = majority(self.prior)
        self.raw: dict[tuple[str, int], Counter[str]] = {}

    def divide(self, words: Words) -> Parts:
        """Infer the visible cuts from an opening alone."""

        def order(item: tuple[Parts, str]) -> Scores:
            parts, _ = item
            matches = self.edges.matches(edges(parts), (1 << self.edges.size) - 1)
            return (*matches, self.edges.widths[tuple(map(len, parts))])

        return max(split(words, self.parts), key=order)[0]

    def next(self, parts: Parts, which: Scores | None = None) -> str:
        """Use the indicated origins among all observed insertions."""
        return choose(
            self.table, self.prior, edges(parts), self.order if which is None else which
        )

    def directs(self, pieces: Parts) -> Iterator[tuple[str, int]]:
        """Read the signed position from the leading origin and from the last word."""
        j = self.order[0]
        p = sum(map(len, pieces[j // 2 + 1 :]))
        yield edges(pieces)[j], p + (1 if j % 2 else len(pieces[j // 2]))
        yield pieces[-1][-1], 1

    def observe_raw(self, cases: Sequence[Parts]) -> None:
        """Count the exact same positions in all training rows, using no changes."""
        offsets: dict[str, set[int]] = defaultdict(set)
        for parts in cases:
            for word, dist in self.directs(parts):
                offsets[word].add(dist)
                self.raw[(word, dist)] = Counter()
        with (DATA / "train.txt").open(encoding="utf-8") as f:
            for line in f:
                words = line.casefold().split()
                for i, x in enumerate(words):
                    if x not in offsets:
                        continue
                    for d in offsets[x]:
                        if i + d < len(words) and words[i + d] in self.prior:
                            self.raw[(x, d)][words[i + d]] += 1

    def predictions(self, prompt: Words, parts: Parts, index: Index) -> dict[str, str]:
        """Keep informed and unrestricted position choices separate."""
        a, c = self.directs(parts)
        found = next_mass(index, index.encode(prompt)).get("nearest")
        return {
            "movement": self.next(parts),
            "drop": self.next(parts, self.order[1:]),
            "first": self.next(parts, self.order[:1]),
            "last": self.next(parts, (len(edges(parts)) - 1,)),
            "prior": self.most,
            "raw": majority(self.raw[a] or self.prior),
            "raw_last": majority(self.raw[c] or self.prior),
            "nearest": (index.words[found] or "<End>") if found is not None else "",
        }


def report(writer: Prefix, panels: dict[str, list[Opening]]) -> None:
    """Limit references to evaluation after ranking the original prompt."""
    index = Index(DATA / "index")
    data = {
        x.prompt: writer.divide(x.prompt) for panel in panels.values() for x in panel
    }
    writer.observe_raw(list(data.values()))
    answers = {p: writer.predictions(p, z, index) for p, z in data.items()}
    print("origin", writer.clues, writer.order, len(writer.prior))
    for title, items in panels.items():
        counts = Counter()
        for req in items:
            counts["possible"] += bool(req.answers & writer.prior.keys())
            counts["available"] += bool(answers[req.prompt]["nearest"])
            for mode, guess in answers[req.prompt].items():
                counts[mode] += guess in req.answers
        print(title, len(items), dict(counts))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=("dev", "test"))
    split_name = parser.parse_args().part
    rules, training = observe()
    cases = sources(split_name, rules, training)
    report(
        Prefix(training["insert"]), controls(split_name, examples(cases["complete"]))
    )
