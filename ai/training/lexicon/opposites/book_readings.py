"""Compare paired judgments in the books and in whole-utterance substitutions."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.lexicon.opposites.book_packets import BOOK, Passage, edge
from ai.training.lexicon.opposites.exclude import vocabulary
from ai.training.lexicon.opposites.readings import (
    BALLOTS,
    compact,
    matches,
    read,
    responses,
)
from ai.training.lexicon.opposites.screen import OUT

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.lexicon.opposites.book_packets import Edge

NAME = "book_ballots.txt"
LABELS = "ASCDOR?"
type Assignments = dict[Passage, str]
type Compared = list[tuple[str, str]]


def align(table: Path) -> Assignments:
    """Check complete independent responses and exclusion of shared positions."""
    data = responses(table, BOOK, LABELS, "passage")
    votes: dict[Passage, dict[int, str]] = defaultdict(dict)
    sessions: dict[str, list[Passage]] = defaultdict(list)
    with (BOOK / "keys").open() as f:
        for line in f:
            packet, number, index, *where, digest = line.split()
            fingerprint, label = data.pop((packet.zfill(2), number))
            p = Passage(*map(int, where))
            if digest != fingerprint or int(index) in votes[p]:
                raise ValueError("Mismatched reading")
            if any(p.intersects(old) for old in sessions[packet]):
                raise ValueError("Repeated evidence in one packet")
            sessions[packet].append(p)
            votes[p][int(index)] = label
    if data or any(set(v) != {0, 1} for v in votes.values()):
        raise ValueError("Missing rating")
    return {p: v[0] + v[1] for p, v in votes.items()}


def paired(data: Assignments) -> tuple[dict[Edge, str], Compared]:
    """Require a different book and an identical directed pair and interior."""
    first = {}
    fixed = []
    with (BOOK / "pairs").open() as f:
        for line in f:
            v = list(map(int, line.split()))
            a = Passage(*v[:6])
            p = edge(a.x, a.y)
            if p in first:
                raise ValueError("Duplicate evidence")
            first[p] = data.pop(a)
            if len(v) > 6:
                b = Passage(*v[6:])
                if (
                    not a.marker
                    or b.marker
                    or a.doc == b.doc
                    or (a.x, a.gap, a.y) != (b.x, b.gap, b.y)
                ):
                    raise ValueError("Wrong matched use")
                fixed.append((first[p], data.pop(b)))
    if data:
        raise ValueError("Unused rating")
    return first, fixed


def label(tags: str) -> str:
    """Keep a disagreement distinct from jointly uncertain or incidental."""
    return tags[0] if tags[0] == tags[1] else "-"


def compare(name: str, ratings: Compared) -> Iterator[str]:
    """Report agreement for each label, preserving disagreement on either side."""
    table = Counter((label(x), label(y)) for x, y in ratings)
    for k in LABELS + "-":
        left = sum(n for (x, _), n in table.items() if x == k)
        right = sum(n for (_, y), n in table.items() if y == k)
        both = table[(k, k)]
        yield " ".join(
            map(
                str,
                (
                    name,
                    k,
                    len(ratings),
                    left,
                    right,
                    both,
                    left - both,
                    right - both,
                    table[(k, "-")],
                    table[("-", k)],
                ),
            )
        )


def score(data: Assignments) -> Iterator[str]:
    """Retain separate matched and high-support panels even for reused book uses."""
    first, fixed = paired(data)
    utterances = read(BALLOTS)
    vocab = vocabulary()
    book = {c: first[edge(vocab[c.x].code, vocab[c.y].code)] for c in utterances}
    yield "comparison label n first second both first_only second_only first_vs_disagreement disagreement_vs_second"
    for g in ("joint", "control", "high"):
        yield from compare(
            g + "_book_utterance",
            [(book[c], u) for c, u in utterances.items() if c.group == g],
        )
    yield from compare(
        "matched_book", [(book[a], book[b]) for a, b in matches(utterances)]
    )
    yield from compare("fixed_book", fixed)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--collect", action="store_true", help="Use individual local responses."
    )
    if parser.parse_args().collect:
        compact(BOOK, NAME, LABELS)
        path = OUT / NAME
    else:
        path = Path(__file__).with_name(NAME)
    (OUT / "book_readings.txt").write_text("\n".join(score(align(path))) + "\n")
