"""Check each secondary comparison from the original counts and unrepeated text."""

from __future__ import annotations

import argparse
from collections import Counter
from itertools import combinations, starmap
from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.meaning.assign import Evidence
from ai.training.revisions.meaning.blind import CONTEXT, Card, Duel, Use, forbid
from ai.training.revisions.meaning.check_matrix import occupied
from ai.training.revisions.meaning.check_packets import packets
from ai.training.revisions.meaning.contexts import ordinary
from ai.training.revisions.meaning.evidence import NA, Arc
from ai.training.revisions.meaning.offsets.inventory import DIR, SOURCE, read
from ai.training.revisions.meaning.offsets.panels import TARGETS, blocked, words
from ai.training.revisions.meaning.positions import DISTINCT, distinct
from ai.training.revisions.meaning.requests import numbers

if TYPE_CHECKING:
    from ai.training.revisions.meaning.offsets.inventory import Exchange


class Item(NamedTuple):
    """Stored word and source addresses with the alternatives' presentation order."""

    index: int
    d: Duel
    page: int
    row: int
    start: int
    side: int

    @classmethod
    def parse(cls, line: str) -> Item:
        """Restore the exact proposed comparison and article address."""
        index, role, *parts = line.split()
        d = Duel._make((role, *map(int, parts[:-4])))
        page, row, start, side = map(int, parts[-4:])
        return cls(int(index), d, page, row, start, side)


def confirm(role: str, a: Exchange, b: Exchange) -> None:
    """Require temporal direction and both intended comparison conditions."""
    kind = {
        "position": ("displaced", "aligned"),
        "other": ("aligned", "isolated"),
        "joint": ("displaced", "isolated"),
    }
    if kind[role] != (a.kind, b.kind):
        raise ValueError("Incorrect offset category")
    if role == "position" and (a.left, a.right) != (b.left, b.right):
        raise ValueError("The altered sides do not match")
    if not (a.x == b.x or a.y == b.y) or a.page == b.page or a.signed != b.signed:
        raise ValueError("Mismatched order, page or ordinary agreement")


class Audit:
    """Recover evidence independently for every elicited held-out judgment."""

    def __init__(self, split: str) -> None:
        """Recover only the selected addresses, without any actual reading."""
        folder = DIR / (split + ".panels")
        self.items = [
            Item.parse(s)
            for s in (folder / "key").read_text(encoding="ascii").splitlines()
        ]
        self.text = packets(folder)
        rows = {i.row for i in self.items}
        self.sources = {k: (p, t) for p, k, t in ordinary(split) if k in rows}
        lines = {line for i in self.items for line in (i.d.first, i.d.second)}
        self.observed = {e.line: e for e in read() if e.line in lines}
        self.data = Evidence(SOURCE)
        self.names = self.data.lookup.names
        self.ids = numbers(SOURCE / "sides")
        self.stop = forbid(SOURCE, {i.d.x for i in self.items})
        self.used_pages, self.used_terms = blocked(split, self.names)

    def witness(self, x: int, y: int, line: int, score: int, pages: int) -> Exchange:
        """Recheck a one-use link and the exact signed score from the sampled pages."""
        e = self.observed[line]
        link = self.data.lookup.by_id(x, y)
        if (
            not isinstance(link, Arc)
            or not link.flags & DISTINCT
            or link.changes != 1
            or link.lower != 1
        ):
            raise ValueError("Expected an isolated lowercase observation")
        original = (y, x) if link.first == NA else (x, y)
        if original != (e.x, e.y) or min(link.first, link.second) != line:
            raise ValueError("Incorrect occurrence address")
        visits = occupied(self.data.visits(x), self.data.visits(y))
        if (
            visits.signed != score
            or score != e.signed
            or pages != self.data.spans[2 * y + 1]
        ):
            raise ValueError("Unexpected signed overlap or ordinary exposure")
        return e

    def claim(self, d: Duel, page: int) -> None:
        """Reject overlap between items or either of the primary panels."""
        a = self.witness(d.x, d.y, d.first, d.signed_y, d.pages_y)
        b = self.witness(d.x, d.z, d.second, d.signed_z, d.pages_z)
        confirm(d.role, a, b)
        pages = {a.page, b.page, page}
        terms = words(d, self.names)
        if (
            len(pages) != 3
            or not self.used_pages.isdisjoint(pages)
            or not self.used_terms.isdisjoint(terms)
        ):
            raise ValueError("Repeated article or constituent")
        self.used_pages.update(pages)
        self.used_terms.update(terms)
        x, y, z = (self.names[j] for j in (d.x, d.y, d.z))
        if y.count(" ") != z.count(" ") or not all(
            starmap(distinct, combinations((x, y, z), 2))
        ):
            raise ValueError("Width or spelling conflict")
        lo, hi = sorted((d.pages_y, d.pages_z))
        if not d.signed_y or lo < 8 or self.data.spans[2 * d.x + 1] < 8 or hi > 2 * lo:
            raise ValueError("No overlap or mismatched exposure")

    def site(self, o: Item) -> Use:
        """Read the ordinary occurrence in the original capitalization."""
        page, line = self.sources[o.row]
        x = self.names[o.d.x]
        tokens = line.split()
        i = o.start
        j = i + len(x.split())
        if page != o.page or i < 4 or len(tokens) < j + 4 or " ".join(tokens[i:j]) != x:
            raise ValueError("Incorrect occurrence or distance")
        full = " " + line.casefold() + " "
        needle = " " + x + " "
        if full.find(needle) != full.rfind(needle) or any(
            " " + self.names[t] + " " in full for t in (o.d.y, o.d.z)
        ):
            raise ValueError("Another use or proposal in the paragraph")
        key = (
            self.ids.get(tokens[i - 1].casefold(), 0),
            self.ids.get(tokens[j].casefold(), 0),
        )
        if key in self.stop[o.d.x]:
            raise ValueError("Previously observed exchange neighbors")
        return Use(
            page,
            o.row,
            i,
            " ".join(tokens[max(0, i - CONTEXT) : i]),
            " ".join(tokens[j : j + CONTEXT]),
        )

    def verify(self) -> None:
        """Confirm both presentations of every independent query."""
        groups: Counter[str] = Counter()
        for n, item in enumerate(self.items):
            d = item.d
            self.claim(d, item.page)
            u = self.site(item)
            if n != item.index or Card(d, u).seed("offer")[0] % 2 != item.side:
                raise ValueError("Incorrect pairing order")
            for side, t in ((item.side, d.y), (1 - item.side, d.z)):
                expected = (
                    f"{u.before} [{self.names[d.x]}] {u.after}  →  [{self.names[t]}]"
                )
                if self.text.pop((n, side)) != expected:
                    raise ValueError("Unexpected reader text")
            groups[d.role] += 1
        if self.text or any(n > TARGETS[k] for k, n in groups.items()):
            raise ValueError("Extra questions")
        print(
            dict(groups),
            "pages_including_primary_sources",
            len(self.used_pages),
            "constituents",
            len(self.used_terms),
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    Audit(parser.parse_args().split).verify()
