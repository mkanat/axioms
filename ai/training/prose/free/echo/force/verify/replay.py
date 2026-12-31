"""Compare all openings and a preselected set of decisions against source data."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING

from .decisions import LENSES, RULES, Vote, flags, trial, vary
from .ordinary import Ordinary
from .source import Training, openings, padded, same

if TYPE_CHECKING:
    from .source import Files, Opening, Words


TRIAL_WIDTH = 112
CHOICE_WIDTH = 220


def sample(i: int, *, overlap: bool) -> bool:
    """Use the one-based rank within one h and one overlap status."""
    if overlap:
        return i <= 32 or i % 131 == 0
    return i <= 256 or i % 521 == 0


def verify_record(kind: str, q: Opening, stored: Words, expected: Words) -> None:
    """Locate the first differing field in a binary record."""
    for i, (value, reference) in enumerate(zip(stored, expected, strict=True)):
        if value != reference:
            raise ValueError((kind, q.n, q.h, "index", i, value, reference))


def check_offers(q: Opening, t: Words) -> None:
    """Require every offered position to come from its stated visible candidate."""
    candidates = {c.d: c.g for c in q.candidates}
    same(("distinct candidates", q.n), t[4], len(set(candidates.values())))
    protect = flags(x != 0 for x in t[13:37:3])
    for i, rule in enumerate(RULES):
        start = 37 + 5 * i
        d = t[start]
        if not d:
            same((rule, q.n), t[start : start + 5], (0,) * 5)
            continue
        if i < RULES.index("first"):
            same((rule, q.n), d, q.candidates[0].d)
        g = candidates[d]
        words = g[q.h - 1 : 5] if rule == "shift" else g[q.h :]
        mask = 255 if rule == "free" else protect
        same((rule, q.n), t[start + 1 : start + 5], (*padded(words, 3), mask))


def check_gates(q: Opening, t: Words, v: Words) -> None:
    """Recover every gate from vote totals, including accepted unchanged replies."""
    both = [t[13:16], t[25:28]]
    used = flags(bool(t[71] & bit) for bit in (1, 16))
    same(("parent flags", q.n), v[219], used)
    same(("repeat", q.n), v[3:13], (t[5], *t[7:13], *t[38:41]))
    for i, ordinary in enumerate(both):
        same(("ordinary", q.n, i), v[13 + 3 * i : 16 + 3 * i], ordinary)
        expected = t[68:71] if used & (1 << i) else ordinary
        same(("parent", q.n, i), v[19 + 3 * i : 22 + 3 * i], expected)
    for i in range(25, 215, 19):
        a = v[i : i + 19]
        vote = Vote(a[:7], a[7:14], a[14], a[15], a[16])
        same(("gate", q.n, i), a[17:], vote.record(both)[17:])
    same(("gap partition", q.n), v[40], v[40 + 19 * 4] + v[40 + 19 * 5])
    same(("shift partition", q.n), v[40 + 19], v[40] + v[40 + 19 * 2])


class Replay:
    """Keep the issued records separate from their independent reconstruction."""

    def __init__(self, files: Files) -> None:
        """Open only the source inputs and the commitment ledgers."""
        self.files = files
        self.train = Training(files)
        self.ordinary = Ordinary(files, self.train)
        self.questions = files.read(files.folder / "questions", stream=True)
        self.trials = files.read(files.folder / "trials", stream=True)
        self.choices = files.read(files.folder / "vary/choices", stream=True)
        self.coverage: Counter[str] = Counter()
        self.offset = 0

    def check_questions(self, q: Opening) -> None:
        """Check every candidate and its hypothetical span, including collisions."""
        for c in q.candidates:
            expected = (q.n, q.h, c.d, int(c.head), *c.span)
            stop = self.offset + len(expected)
            verify_record(
                "question", q, tuple(self.questions[self.offset : stop]), expected
            )
            self.offset = stop
            self.coverage["candidates"] += 1

    def count_votes(self, q: Opening, v: Words) -> None:
        """Report coverage of competing replies, ties, End and suppressed positions."""
        h = str(q.h)
        for i, name in enumerate(LENSES):
            offset = 25 + 19 * i
            a = v[offset : offset + 19]
            if not a[15]:
                continue
            self.coverage[f"{h}_{name}_votes"] += 1
            if name == "same":
                self.coverage[f"{h}_competing"] += a[16] > 1
                self.coverage[f"{h}_ties"] += a[3] == a[4]
                self.coverage[f"{h}_early_end"] += a[5 - q.h] == 0
            self.coverage[f"{h}_article_site_disagreements"] += a[:3] != a[7:10]
        self.coverage[f"{h}_pivotal"] += bool(v[215] or v[216])

    def run(self) -> Counter[str]:
        """Verify eligibility exhaustively and re-elect sampled replies from scratch."""
        if self.files.pilot:
            self.train.check_index()
            self.coverage["training_positions"] = len(self.train.positions)
        for j, q in enumerate(openings(self.files)):
            self.check_questions(q)
            overlap = q.candidates[0].d < 6
            label = f"{q.h}_{'overlap' if overlap else 'apart'}"
            self.coverage[label] += 1
            start = j * TRIAL_WIDTH
            t = tuple(self.trials[start : start + TRIAL_WIDTH])
            nearest = q.candidates[0]
            same(("trial order", j), t[:4], (q.n, q.h, overlap, len(q.candidates)))
            same(
                ("nearest", j),
                (t[5], t[7:13], t[37]),
                (nearest.head, nearest.g, nearest.d),
            )
            self.coverage["trials"] += 1
            check_offers(q, t)
            v: Words = ()
            if not overlap:
                pos = self.coverage["choices"] * CHOICE_WIDTH
                v = tuple(self.choices[pos : pos + CHOICE_WIDTH])
                same(("vary order", j), v[:3], (q.n, q.h, nearest.d))
                check_gates(q, t, v)
                self.coverage["choices"] += 1
            if not self.files.pilot and not sample(
                self.coverage[label], overlap=overlap
            ):
                continue
            self.files.checkpoint()
            ordinary = self.ordinary.read(q)
            expected, sites = trial(q, ordinary, self.train)
            verify_record("trial", q, t, expected)
            self.coverage[f"{label}_checked"] += 1
            if not overlap:
                decision = vary(q, ordinary, sites)
                verify_record("vary", q, v, decision)
                self.count_votes(q, decision)
        same("questions length", self.offset, len(self.questions))
        same("trials length", self.coverage["trials"] * TRIAL_WIDTH, len(self.trials))
        same(
            "choices length", self.coverage["choices"] * CHOICE_WIDTH, len(self.choices)
        )
        return self.coverage
