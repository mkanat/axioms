"""Reconstruct every proposed blind comparison from its source and raw training counts."""

from __future__ import annotations

import argparse
from collections import Counter
from itertools import combinations, starmap
from typing import TYPE_CHECKING

from ai.training.revisions.meaning.assign import Evidence
from ai.training.revisions.meaning.blind import CONTEXT, SIZE, TARGETS, Duel, forbid
from ai.training.revisions.meaning.check_matrix import occupied
from ai.training.revisions.meaning.contexts import ordinary
from ai.training.revisions.meaning.evidence import Arc
from ai.training.revisions.meaning.positions import DATA, distinct
from ai.training.revisions.meaning.requests import numbers

if TYPE_CHECKING:
    from pathlib import Path

type Table = dict[tuple[int, int], str]


def packets(folder: Path) -> Table:
    """Check packet boundaries and uniqueness without revealing the article text."""
    submitted: Table = {}
    for f in folder.glob("[01]-*.txt"):
        rows = f.read_text(encoding="utf-8").splitlines()
        if not 1 <= len(rows) <= SIZE:
            raise ValueError("Invalid packet length")
        for row in rows:
            i, _, text = row.partition("  ")
            k = int(i), int(f.stem[0])
            if k in submitted:
                raise ValueError("Repeated substitution")
            submitted[k] = text
    return submitted


def confirm(d: Duel, data: Evidence) -> None:
    """Recalculate the independent agreements, frequencies and exchange supports."""
    names = data.lookup.names
    terms = [names[i] for i in (d.x, d.y, d.z)]
    if not all(starmap(distinct, combinations(terms, 2))) or terms[1].count(
        " "
    ) != terms[2].count(" "):
        raise ValueError("Insufficient spelling or width match")
    lo, hi = sorted((d.pages_y, d.pages_z))
    if (
        lo < 8
        or hi > 4 * lo
        or d.first < 2
        or d.first <= d.second
        or d.signed_y >= d.signed_z
    ):
        raise ValueError("Differences or prevalence outside declared range")
    for y, units, signed, pages in (
        (d.y, d.first, d.signed_y, d.pages_y),
        (d.z, d.second, d.signed_z, d.pages_z),
    ):
        link = data.lookup.by_id(d.x, y)
        if link is None or isinstance(link, Arc) != (d.role == "arcs"):
            raise ValueError("Unseen proposal")
        strength = link.pages if isinstance(link, Arc) else link.count
        usage = occupied(data.visits(d.x), data.visits(y))
        if (strength, usage.signed, data.spans[2 * y + 1]) != (units, signed, pages):
            raise ValueError("Incorrect comparison")
        if isinstance(link, Arc) and (not link.lower or (y == d.y and link.inner < 2)):
            raise ValueError("Insufficient lowercase or neighborhood evidence")


class Audit:
    """Compare observed packet text with independently retrieved source material."""

    def __init__(self, split: str) -> None:
        """Recover the addresses and retain just their corresponding source strings."""
        folder = DATA / (split + ".panels")
        self.submitted = packets(folder)
        self.keys = [
            line.split()
            for line in (folder / "key").read_text(encoding="ascii").splitlines()
        ]
        wanted = {int(row[-3]) for row in self.keys}
        self.sources = {k: (p, line) for p, k, line in ordinary(split) if k in wanted}
        self.data = Evidence(DATA / "train")
        self.names = self.data.lookup.names
        self.ids = numbers(DATA / "train" / "sides")
        self.forbidden = forbid(DATA / "train", {int(row[2]) for row in self.keys})

    def original(self, d: Duel, row: int, at: int) -> str:
        """Reconstruct the marked excerpt from unaltered tokens."""
        words = self.sources[row][1].split()
        name = self.names[d.x]
        end = at + len(name.split())
        if " ".join(words[at:end]) != name or at < 4 or len(words) < end + 4:
            raise ValueError("Missing source")
        pair = (
            self.ids.get(words[at - 1].casefold(), 0),
            self.ids.get(words[end].casefold(), 0),
        )
        if pair in self.forbidden[d.x]:
            raise ValueError("Repeated training neighbors")
        before = words[max(0, at - CONTEXT) : at]
        after = words[end : end + CONTEXT]
        return " ".join((*before, "[" + name + "]", *after))

    def check(self) -> None:
        """Substitute only the recorded occupant, without any article or word reused."""
        used: set[str] = set()
        pages: set[int] = set()
        counts: Counter[str] = Counter()
        for n, parts in enumerate(self.keys):
            i, role = parts[:2]
            page, row, at, which = map(int, parts[-4:])
            if (
                int(i) != n
                or which not in {0, 1}
                or self.sources[row][0] != page
                or page in pages
            ):
                raise ValueError("Incorrect or repeated article")
            pages.add(page)
            d = Duel._make((role, *map(int, parts[2:-4])))
            confirm(d, self.data)
            terms = {word for j in (d.x, d.y, d.z) for word in self.names[j].split()}
            if not used.isdisjoint(terms):
                raise ValueError("Reused constituent")
            used.update(terms)
            original = self.original(d, row, at)
            for side, j in ((which, d.y), (1 - which, d.z)):
                if (
                    self.submitted.pop((n, side))
                    != original + "  →  [" + self.names[j] + "]"
                ):
                    raise ValueError("Unexpected presentation")
            counts[role] += 1
        if self.submitted or any(n > TARGETS[k] for k, n in counts.items()):
            raise ValueError("Extra proposals")
        print(dict(counts), "articles", len(pages), "constituents", len(used))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    Audit(parser.parse_args().split).check()
