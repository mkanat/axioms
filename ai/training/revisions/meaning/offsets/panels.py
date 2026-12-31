"""Issue disjoint follow-up substitution readings without inspecting any actual verdict."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.revisions.meaning.blind import Finder, forbid, issue
from ai.training.revisions.meaning.offsets.contrasts import selected
from ai.training.revisions.meaning.offsets.inventory import DIR, SOURCE, read
from ai.training.revisions.meaning.positions import DATA

if TYPE_CHECKING:
    from ai.training.revisions.meaning.blind import Card, Duel

TARGETS = {"position": 128, "other": 128, "joint": 128}


def blocked(split: str, names: list[str]) -> tuple[set[int], set[str]]:
    """Protect every article and every constituent of any primary panel expression."""
    pages: set[int] = set()
    terms: set[str] = set()
    with (DATA / (split + ".panels") / "key").open(encoding="ascii") as f:
        for line in f:
            fields = line.split()
            pages.add(int(fields[-4]))
            for i in fields[2:5]:
                terms.update(names[int(i)].split())
    return pages, terms


def words(d: Duel, names: list[str]) -> set[str]:
    """Count every constituent, including inside each Collection."""
    return {w for i in (d.x, d.y, d.z) for w in names[i].split()}


class Cases(Finder):
    """Reuse the literal lowercase site and nearest-neighbor novelty rules unchanged."""

    def __init__(self, split: str) -> None:
        """Keep only the new matched comparisons outside all earlier reading panels."""
        super().__init__(SOURCE)
        self.pages, self.used = blocked(split, self.names)
        self.duels.clear()
        for x, group in selected().items():
            for d in group:
                if self.used.isdisjoint(words(d, self.names)):
                    self.duels[x].append(d)
        self.stop = forbid(SOURCE, set(self.duels))
        self.start.clear()
        self.center.clear()
        for i in self.duels:
            name = self.names[i]
            self.center[name] = i
            self.start[name.split()[0]].add(len(name.split()))

    def pick(self) -> list[Card]:
        """Exclude reuse of both acquisition pages as well as the unseen query page."""
        origins = {e.line: e.page for e in read()}
        out: list[Card] = []
        counts: Counter[str] = Counter()
        for role, n in TARGETS.items():
            for card in sorted(self.selected.values(), key=lambda c: c.seed("extra")):
                d, u = card
                if d.role != role:
                    continue
                articles = (u.page, origins[d.first], origins[d.second])
                terms = words(d, self.names)
                if not self.pages.isdisjoint(articles) or not self.used.isdisjoint(
                    terms
                ):
                    continue
                self.used.update(terms)
                self.pages.update(articles)
                out.append(card)
                counts[role] += 1
                if counts[role] >= n:
                    break
        return sorted(out, key=lambda c: c.seed("mix"))


def run(split: str) -> None:
    """Select one article and both alternatives before opening any responses."""
    data = Cases(split)
    print(
        "eligible",
        dict(Counter(d.role for group in data.duels.values() for d in group)),
    )
    data.collect(split)
    print("source", dict(Counter(d.role for d in data.selected)))
    cards = data.pick()
    print("selected", dict(Counter(c.duel.role for c in cards)))
    issue(DIR / (split + ".panels"), data.names, cards)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    run(parser.parse_args().split)
