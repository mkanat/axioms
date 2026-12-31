"""Recover the pair and its orientation from each reader's two visible paragraphs."""

from __future__ import annotations

import json
from collections import defaultdict
from itertools import product
from math import ceil
from typing import TYPE_CHECKING

from ai.training.descriptions.checks.reading.replay.contrast import METHODS
from ai.training.descriptions.checks.reading.replay.records import Card, manifest
from ai.training.descriptions.checks.reading.replay.sample import digest, require

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.descriptions.checks.reading.replay.contrast import Contrast, Frame
    from ai.training.descriptions.checks.reading.replay.records import Display


def _offers(cases: list[Contrast]) -> dict[Display, list[str]]:
    offers: dict[Display, list[str]] = defaultdict(list)
    for i, c in enumerate(cases):
        for role, side in product(METHODS, range(2)):
            status, text = c.output(role, side)
            if text:
                offers[(i, text)].append(f"{role}.{side}.{status}")
    return offers


def _packet(
    path: Path,
    split: str,
    reader: int,
    prompts: dict[str, tuple[int, int]],
) -> list[Card]:
    rows = path.read_bytes().splitlines(keepends=True)
    require(0 < len(rows) <= 40, "Invalid number of pair tickets")
    cards: list[Card] = []
    previous = ""
    for raw in rows:
        code, first, second, text = json.loads(raw)
        require(
            raw == (json.dumps([code, first, second, text]) + "\n").encode(),
            "Extra pair fields",
        )
        require(first in prompts and second in prompts, "Unexpected paragraph")
        k, orientation = prompts[first]
        require(prompts[second] == (k, 1 - orientation), "Wrong paragraph pair")
        require(
            code == digest("pair code", split, reader, k, text)[:12],
            "Invalid pair ticket",
        )
        order = digest("pair display", split, code)
        require(order > previous, "Wrong display order")
        previous = order
        cards.append(Card(reader, code, (k, text), orientation))
    return cards


def _allocation(
    split: str,
    cases: list[Contrast],
    frames: dict[Frame, list[Display]],
    cards: list[Card],
) -> None:
    assignment = {(c.display, c.reverse): c.reader for c in cards}
    require(
        len(assignment) == len(cards) == 2 * sum(map(len, frames.values())),
        "Incomplete or duplicate orientation",
    )
    require(len({c.ticket for c in cards}) == len(cards), "Repeated pair ticket")
    loads = {c.reader: (0, 0) for c in cards}
    for frame in sorted(frames, key=lambda f: digest("pair shuffle", split, *f)):
        available = set(loads)
        for k, text in sorted(
            frames[frame], key=lambda d: digest("pair order", split, *d)
        ):
            flip = int(digest("pair flip", split, k, text), 16) & 1
            for orientation in (flip, 1 - flip):
                j = min(
                    available,
                    key=lambda r: (loads[r], digest("pair reader", split, *frame, r)),
                )
                require(
                    assignment.get(((k, text), orientation)) == j,
                    "Reader or orientation changed",
                )
                available.remove(j)
                n, chars = loads[j]
                loads[j] = (
                    n + 1,
                    chars + len(text) + sum(len(s.prompt) for s in cases[k].sides),
                )


def paired_cards(work: Path, split: str, cases: list[Contrast]) -> list[Card]:
    """Check candidate sources, both orders and isolation across the entire frame."""
    offers = _offers(cases)
    frames: dict[Frame, list[Display]] = defaultdict(list)
    for key in offers:
        frames[cases[key[0]].frame].append(key)
    readers = max(ceil(len(offers) / 20), 2 * max(map(len, frames.values()), default=0))
    names = manifest(work, readers, "pairs.tsv")
    prompts = {
        s.prompt: (i, side)
        for i, c in enumerate(cases)
        for side, s in enumerate(c.sides)
    }
    cards = [
        card
        for j, name in enumerate(names)
        for card in _packet(work / name, split, j, prompts)
    ]
    _allocation(split, cases, frames, cards)
    private = ["code\treader\tpair\treverse\torigins\n"]
    for c in cards:
        origins = ",".join(offers[c.display])
        private.append(
            f"{c.ticket}\t{c.reader}\t{c.display[0]}\t{c.reverse}\t{origins}\n"
        )
    require(
        (work / "private.tsv").read_bytes() == "".join(private).encode(),
        "Incorrect recorded origins",
    )
    return cards
