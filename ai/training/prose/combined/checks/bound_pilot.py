"""Repeat all of the exposure and reachability screens directly on the pilot."""

from __future__ import annotations

from collections import Counter, defaultdict
from itertools import combinations
from typing import TYPE_CHECKING

from ai.training.prose.combined.checks.availability import (
    Sources,
    paragraphs,
    training_matches,
)
from ai.training.prose.combined.checks.manual import contains, pieces
from ai.training.prose.combined.checks.report import numbers, rows
from ai.training.prose.combined.checks.run import Trial

if TYPE_CHECKING:
    from ai.training.prose.combined.checks.report import Row, Seq

type Location = tuple[Seq, int]


def bit(v: int, w: int) -> int:
    """Compare the two changes of width."""
    return 1 if v < w else 2 if v == w else 4


def ordinary(text: Seq, origin: int) -> Seq:
    """Find the real positions of one literal reply."""
    if not origin:
        return ()
    words = text[origin + 1 : origin + 7]
    return words[: words.index(0)] if 0 in words else words


class Survey:
    """Keep all training passages containing any requested C."""

    def __init__(self, t: Trial) -> None:
        """Align at every training triple in original paragraph order."""
        text = t.home / "links" / "index" / "text"
        self.targets = list(paragraphs(t.inputs / "text"))
        self.sources = Sources(training_matches(text, self.targets))
        self.train = tuple(numbers(text))
        self.frequencies = Counter(self.train)
        self.mass: Counter[int] = Counter()
        self.triples: defaultdict[Seq, list[Location]] = defaultdict(list)
        sought = {r[i : i + 3] for r in self.targets for i in range(len(r) - 2)}
        for r in paragraphs(text):
            for i in range(len(r) - 2):
                c = r[i : i + 3]
                if c in sought:
                    self.triples[c].append((r, i))
        self.letters = (t.inputs / "letters").read_bytes()
        self.origin = numbers(t.home / "prose" / "literal" / "dev.one")
        self.sites = 0

    def allowed(self, t: Seq) -> bool:
        """Use the same generous threshold as the necessary-condition check."""
        return bool(
            self.letters[t[0]]
            and self.letters[t[-1]]
            and any(self.letters[x] and self.frequencies[x] < 1500000 for x in t)
        )

    def slot(self, n: int, previous: int, goal: Seq) -> int:
        """Compare the original ballots and all observed neighboring triples."""
        whole = ordinary(self.train, self.origin[n * 8 + 3])
        column = ordinary(self.train, self.origin[n * 8 + 5])
        if whole != column or len(whole) != 6:
            return 0
        changed = [i for i, x in enumerate(goal) if whole[i] != x]
        if len(changed) != 1 or changed[0] == 5:
            return 0
        i = changed[0]
        x, y = goal[i], whole[i]
        if (
            self.mass[x] < 2
            or self.mass[y]
            or not self.letters[x]
            or not self.letters[y]
        ):
            return 0
        triple = (previous, *goal)[i : i + 3]
        return (1 << i) if triple in self.sources.e or triple in self.sources.p else 0

    def frame(self, opener: Seq, goal: Seq, h: int, w: int) -> int:
        """Inspect every donor and every possible width, without a posting index."""
        d = goal[:h]
        b = goal[h + w :]
        status = 0
        for s, p in self.triples[opener[-3:]]:
            self.sites += 1
            left = p + 3
            if s[left : left + h] != d:
                continue
            start = left + h
            for v in range(1, 6):
                y = s[start : start + v]
                if len(y) != v or s[start + v : start + v + len(b)] != b:
                    continue
                if self.allowed(y) and contains(s[:p], y):
                    status |= bit(v, w)
        return status

    def recurring(self, opener: Seq, goal: Seq) -> tuple[int, int, int]:
        """Try every entire early X and compare all possible visible prefixes."""
        s = self.sources
        recipient = flank = edge = 0
        for x in pieces(opener[:-3]):
            if not self.allowed(x):
                continue
            w = len(x)
            for h in range(6):
                b = goal[h + w :]
                if (
                    goal[h : h + w] != x[: 6 - h]
                    or opener[-3:] + goal[:h] not in s.t
                    or (b and b not in s.t)
                ):
                    continue
                index = 1 << (h * 5 + w - 1)
                if recipient & index:
                    continue
                recipient |= index
                mask = self.frame(opener, goal, h, w)
                if b:
                    flank |= mask
                else:
                    edge |= mask
        return recipient, flank, edge

    def feasibility(self, n: int, opener: Seq, goal: Seq) -> tuple[int, ...]:
        """Try contiguous pieces in every source before searching candidate donors."""
        s = self.sources
        known = all(s.sources((x,)) != "absent" for x in goal)
        separate = attached = cover = False
        for i, j in combinations(range(1, 6), 2):
            if all(s.sources(x) != "absent" for x in (goal[:i], goal[i:j], goal[j:])):
                cover = True
        for i, j in combinations(range(7), 2):
            x = goal[i:j]
            if len(x) > 5 or (x not in s.e and x not in s.p):
                continue
            d, b = goal[:i], goal[j:]
            if (d and d not in s.t) or (b and b not in s.t):
                continue
            separate = True
            if len(opener) >= 3 and opener[-3:] + d in s.t:
                attached = True
        recipient, flank, edge = self.recurring(opener, goal) if attached else (0, 0, 0)
        slot = (
            self.slot(n, opener[-1], goal)
            if len(opener) >= 3 and opener[-3:] in s.t
            else 0
        )
        return (
            int(known),
            int(cover),
            int(separate),
            int(attached),
            recipient,
            slot,
            1,
            flank,
            edge,
        )

    def compare(self, r: Row, n: int, opener: Seq, goal: Seq) -> None:
        """Check every condition and the complete possible width sets."""
        expected = self.feasibility(n, opener, goal)
        columns = (
            "available",
            "cover",
            "separate",
            "attached",
            "recipient",
            "slot",
            "checked",
            "flank",
            "edge",
        )
        actual = tuple(int(r[x]) for x in columns)
        if int(r["cut"]) != n or actual != expected:
            raise ValueError((r, n, expected))


def verify(t: Trial) -> None:
    """Require identical results for every fresh target, including failed offers."""
    s = Survey(t)
    pages = numbers(t.inputs / "pages")
    observations = rows(t.work / "bound_cases.tsv")
    n = total = 0
    for row, (r, page) in enumerate(zip(s.targets, pages, strict=True)):
        initial = not row or pages[row - 1] != page
        if initial:
            s.mass.clear()
        s.sources.start(initial=initial)
        for p in range(1, len(r) + 1):
            s.sources.add(r, p)
            s.mass[r[p - 1]] += 1
            goal = r[p : p + 6]
            if len(goal) == 6 and s.sources.sources(goal) == "absent":
                s.compare(next(observations), n, r[:p], goal)
                total += 1
            n += 1
    if next(observations, None) is not None:
        raise ValueError("Unexpected additional targets")
    msg = f"{total} fresh targets, {s.sites} full-triple comparisons"
    print(msg)
    (t.work / "bound_pilot.log").write_text(msg + "\n", encoding="ascii")


if __name__ == "__main__":
    verify(Trial("dev", pilot=True))
