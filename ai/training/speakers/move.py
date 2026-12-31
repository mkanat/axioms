"""Find changing openings, then move the origin inside the turn."""

from __future__ import annotations

import argparse
from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.speech.prepare import turns

from .observe import END, ENTER, OPENING, RETURN, SIDES, windows
from .write import MIN_PEOPLE, Alignment, Openings, Prompt

if TYPE_CHECKING:
    from .observe import Row, Words


class Occurrence(NamedTuple):
    """The original turn and the position following a chosen Collection."""

    turn: Row
    start: int
    actual: str


type Matches = dict[Words, list[Occurrence]]


def changes(rows: list[Row], width: int) -> dict[Words, tuple[str, str, int]]:
    """Rank exact openings by the extra training hits earned on their two sides."""
    matched: dict[Words, list[Row]] = defaultdict(list)
    for r in rows:
        if len(r.words) > width:
            matched[r.words[:width]].append(r)
    contrasts: dict[Words, tuple[str, str, int]] = {}
    for words, group in matched.items():
        if len(group) < 2 * MIN_PEOPLE:
            continue
        cell = Alignment(group, width)
        a, b = cell.sides
        if min(a.people(""), b.people("")) < MIN_PEOPLE:
            continue
        x, y = a.best(""), b.best("")
        gain = a.counts[x] + b.counts[y] - max(cell.pooled.counts.values())
        if gain > 0:
            contrasts[words] = (x, y, gain)
    return contrasts


def choose(train: list[Row]) -> list[Words]:
    """Choose three changing openings per width with independent early evidence."""
    probes: list[Words] = []
    for width in (3, 5):
        old = changes([r for r in train if r.date < "2018"], width)
        recent = changes([r for r in train if r.date >= "2018"], width)
        gains = {
            words: min(old[words][2], recent[words][2])
            for words in old.keys() & recent.keys()
            if old[words][:2] == recent[words][:2]
        }
        for words in sorted(gains, key=lambda w: (-gains[w], w))[:3]:
            probes.append(words)
            print("Opening", " ".join(words), *old[words], "later", *recent[words])
    return probes


def moved(part: str, rows: list[Row], probes: list[Words]) -> Matches:
    """Take the first interior occurrence of each chosen Collection per turn."""
    active = {r.row: r for r in rows}
    inside: Matches = defaultdict(list)
    patterns: dict[str, list[Words]] = defaultdict(list)
    for probe in probes:
        patterns[probe[0]].append(probe)
    for turn in turns(part):
        if turn.row not in active:
            continue
        text = (*[w.casefold() for w in turn.words], END)
        seen: set[Words] = set()
        for i, word in enumerate(text):
            if not i or word not in patterns:
                continue
            for probe in patterns[word]:
                if probe not in seen and text[i : i + len(probe)] == probe:
                    seen.add(probe)
                    inside[probe].append(
                        Occurrence(active[turn.row], i, text[i + len(probe)])
                    )
    return inside


def transfer(
    cell: Alignment,
    language: Openings,
    probe: Words,
    matches: list[Occurrence],
) -> list[int]:
    """Apply the same forecast using the position or an earlier word-derived guess."""
    totals: list[int] = []
    for side in (RETURN, ENTER):
        n = plain = ordered = disjoint = inferred = base = known = 0
        for r, start, gold in matches:
            if r.pattern != side:
                continue
            options = cell.options(Prompt(r.person, probe), len(probe), controls=False)
            n += 1
            plain += options.direct == gold
            ordered += options.choose(side) == gold
            if start >= OPENING:
                guess = language.infer(r.words[:OPENING], r.person)
                disjoint += 1
                inferred += options.choose(guess) == gold
                base += options.direct == gold
                known += options.choose(side) == gold
        totals.extend((n, plain, ordered, disjoint, base, known, inferred))
    return totals


def move(part: str) -> None:
    """Compare aligned openings and interior matches with the same predictions."""
    train = [r for r in windows(turns("train")) if r.pattern in SIDES]
    probes = choose(train)
    language = Openings([r for r in train if r.date < "2018"])
    recent = [r for r in train if r.date >= "2018"]
    held = [r for r in windows(turns(part)) if r.pattern in SIDES]
    internal = moved(part, held, probes)
    print("ABACA then ABCBD. n pooled ordered nDisjoint pooled ordered inferred")
    totals: dict[str, list[int]] = defaultdict(lambda: [0] * 7)
    for probe in probes:
        width = len(probe)
        cell = Alignment([r for r in recent if r.words[:width] == probe], width)
        start = [
            Occurrence(r, 0, r.words[width]) for r in held if r.words[:width] == probe
        ]
        for label, matches in (("Start", start), ("Inside", internal[probe])):
            counts = transfer(cell, language, probe, matches)
            print(label, " ".join(probe), *counts)
            for j, count in enumerate(counts):
                totals[label][j % 7] += count
    for label, counts in totals.items():
        print("All", label, *counts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--part", choices=("dev", "test"), required=True)
    move(parser.parse_args().part)
