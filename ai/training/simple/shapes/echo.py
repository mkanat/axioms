"""Locate an earlier occupant by its signed position and repeat it after a boundary."""

from __future__ import annotations

import argparse
from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.shapes.align import Move
from ai.training.simple.shapes.derive import Ledger
from ai.training.simple.shapes.observe import load
from ai.training.simple.shapes.origins import Choice, Matrix
from ai.training.simple.shapes.rows import ARTICLES, WORK

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.simple.shapes.observe import Material
    from ai.training.simple.shapes.rows import Words
    from ai.training.simple.shapes.write import Answers

NAME = "echo"
GUESSES = (
    "anchor",
    "absolute",
    "first",
    "last",
    "opposite",
    "shift",
    "popular",
    "second",
    "ordinal",
)
ROLES = (
    *GUESSES,
    "bare",
    "bounded",
    "separate",
    "coupled",
    "reversed",
    "shared",
    "copied",
    "position",
    "literal",
    "signed",
    "global_signed",
    "free",
    "mark",
    "joint",
    "across",
    "keep",
)


class Anchor(NamedTuple):
    """A signed offset from the first appearance of one observed Mass."""

    mass: str
    delta: int

    def locate(self, text: Words) -> int | None:
        """Return no position if the origin or occupant is unavailable."""
        if self.mass not in text:
            return None
        i = text.index(self.mass) + self.delta
        return i if 0 <= i < len(text) else None


class Origin(NamedTuple):
    """An earlier word appeared again after a witnessed change of interval."""

    page: int
    shell: Choice
    word: str
    earlier: Words
    offset: int

    def relatives(self) -> Iterator[Anchor]:
        """Require the same visible origin to recover the earlier repeated spelling."""
        j = self.offset
        for i in range(max(0, j - 2), min(len(self.earlier), j + 3)):
            if j != i and self.earlier.index(self.earlier[i]) == i:
                yield Anchor(self.earlier[i], j - i)


def origins(data: Material) -> Iterator[Origin]:
    """Find an actual repeated word in the earlier source at a known occurrence."""
    for row in data.rows:
        m = row.alignment.exchange(row.one, row.two, split=True)
        slot = Choice.inspect(row.one, m, data.end)
        if not slot:
            continue
        shell, w = slot
        if not data.distinctive((w,)):
            continue
        before = row.one[: m.first]
        for j, x in enumerate(before):
            if x == w:
                yield Origin(row.page, shell, w, before, j)


class Placement:
    """Use distinct repeat spellings to select an anchor and a fixed position."""

    def __init__(self, rows: list[Origin]) -> None:
        """Give a recurrent spelling a single vote at each possible position."""
        relatives: dict[Anchor, set[str]] = defaultdict(set)
        fixed: dict[int, set[str]] = defaultdict(set)
        words: dict[str, set[int]] = defaultdict(set)
        for row in rows:
            for ref in row.relatives():
                relatives[ref].add(row.word)
            fixed[row.offset].add(row.word)
            words[row.word].add(row.page)
        self.anchor = max(relatives, key=lambda x: len(relatives[x]))
        self.index = max(fixed, key=lambda x: len(fixed[x]))
        self.popular = max(words, key=lambda x: len(words[x]))
        self.votes = len(relatives[self.anchor])
        self.ordinals = len(fixed[self.index])
        self.support = len(words)

    def guess(self, prior: Words) -> dict[str, str]:
        """Compare the learned position with a fixed ordinal and a moved origin."""
        i = self.anchor.locate(prior)
        if i is None:
            return {}
        other = Anchor(self.anchor.mass, -self.anchor.delta).locate(prior)
        out = {
            "anchor": prior[i],
            "first": prior[0],
            "last": prior[-1],
            "popular": self.popular,
        }
        if other is not None:
            out["opposite"] = prior[other]
        if len(prior) > self.index:
            out["absolute"] = prior[self.index]
        if i > 0:
            out["shift"] = prior[i - 1]
        return out


class Form(NamedTuple):
    """One recurrent placement and its distinct spelling support."""

    shell: Choice
    earlier: Placement

    def movable(self, text: Words) -> Iterator[int]:
        """Expose each possible location of the single-unit interval."""
        old = self.shell.old
        for i in range(2, len(text) - len(old) - 1):
            if text[i : i + len(old)] == old:
                yield i


class Flanks:
    """Register occupants of the two nearest positions as independent sets."""

    def __init__(self) -> None:
        """Retain the contributing pages as well as the Masses."""
        self.left: set[str] = set()
        self.right: set[str] = set()
        self.pages: set[int] = set()
        self.pairs: set[tuple[str, str]] = set()

    def add(self, p: int, left: str, right: str) -> None:
        """Add one observation adjacent to a replaced interval."""
        self.pages.add(p)
        self.pairs.add((left, right))
        self.left.add(left)
        self.right.add(right)

    def accepts(self, last: str, first: str) -> bool:
        """Require both neighboring Masses at their respective observed positions."""
        return last in self.left and first in self.right


class Scope:
    """Ask whether alternate occupants can teach a repeated word where to occur."""

    def __init__(self, data: Material, form: Form) -> None:
        """Compare observations of the repeat alone with all uses of its slot."""
        self.form = form
        self.direct = Flanks()
        self.pool = Flanks()
        self.anchor = form.earlier.anchor
        between = []
        for row in data.rows:
            m = row.alignment.exchange(row.one, row.two, split=True)
            slot = Choice.inspect(row.one, m, data.end)
            if not slot or slot[0] != form.shell:
                continue
            first = row.one[m.stop]
            prior = row.one[: m.first]
            self.pool.add(row.page, prior[-1], first)
            q = self.anchor.locate(prior)
            if q is not None and prior[q] == slot[1] and data.distinctive((slot[1],)):
                self.direct.add(row.page, prior[-1], first)
                between.append(prior[prior.index(self.anchor.mass) + 1 :])
        self.always = set.intersection(*(set(x) for x in between))
        self.short = min(map(len, between))
        self.long = max(map(len, between))

    def limits(self, text: Words, m: Move, *, split: bool) -> Answers:
        """Require the strongest form, then test progressively more evidence."""
        if (text[m.first : m.stop] if split else m.insert) != self.form.shell.old:
            return {}
        prior = text[: m.first]
        q = self.anchor.locate(prior)
        later = m.insert if split else text[m.first : m.stop]
        if q is None or self.form.shell.propose(m, prior[q]).insert != later:
            return {}
        out: Answers = {"bare": m}
        middle = prior[prior.index(self.anchor.mass) + 1 :]
        if not self.short <= len(middle) <= self.long or not self.always.issubset(
            middle
        ):
            return out
        out["bounded"] = m
        if self.direct.accepts(prior[-1], text[m.stop]):
            out["separate"] = m
        if (prior[-1], text[m.stop]) in self.pool.pairs:
            out["coupled"] = m
        if self.pool.accepts(text[m.stop], prior[-1]):
            out["reversed"] = m
        if self.pool.accepts(prior[-1], text[m.stop]):
            out["shared"] = m
        return out


class Repetition:
    """Find a recurrent way of replacing an interval by an earlier occupant."""

    def __init__(self, data: Material, work: Path = WORK) -> None:
        """Require support both for a literal opening and a new repeated one."""
        rows = list(origins(data))
        self.total = len(rows)
        self.global_rule = Placement(rows)
        self.end = data.end
        self.frequent = data.frequent
        self.independent = Matrix(data, work)
        groups: dict[Choice, list[Origin]] = defaultdict(list)
        for row in rows:
            shell = row.shell
            if (
                shell.old
                and shell.left == (data.end,)
                and shell in self.independent.choices
                and not data.distinctive((*shell.old, *shell.right))
            ):
                groups[shell].append(row)
        forms = [Form(q, Placement(group)) for q, group in groups.items()]
        self.forms = sorted(
            (f for f in forms if f.earlier.votes >= 3),
            key=lambda f: (f.earlier.votes, f.earlier.support),
            reverse=True,
        )

        self.scope = Scope(data, self.forms[0])

    def valid(self, w: str) -> bool:
        """Use only words outside the most frequent Masses for repetition."""
        return w.isalpha() and w not in self.frequent

    def first_slot(self, text: Words) -> tuple[Form, int] | None:
        """Take the strongest recurring observation, then its earliest legal site."""
        for form in self.forms:
            for i in form.movable(text):
                j = form.earlier.anchor.locate(text[:i])
                if j is not None and self.valid(text[j]):
                    return form, i
        return None

    def split(self, text: Words) -> Answers:
        """Repeat a prior spelling or select a recurrent literal for the same slot."""
        guesses = self.global_rule.guess(text)
        n = len(text)
        guesses.update(
            first=text[0],
            last=text[-1],
            second=text[1],
            popular=self.global_rule.popular,
        )
        for name, rank in (
            ("absolute", self.global_rule.index),
            ("ordinal", self.forms[0].earlier.index),
        ):
            if n > rank:
                guesses[name] = text[rank]
        answers: Answers = {
            name: Move(n, n, (self.end, w)) for name, w in guesses.items()
        }
        slot = self.first_slot(text)
        if slot is None:
            return answers
        form, i = slot
        place = form.shell
        prior = form.earlier.guess(text[:i])
        choices = self.independent.choices[place]
        opening = self.independent.compare(text[:i], choices)
        pos = Move(i, i + len(place.old), ())
        answers["copied"] = place.propose(pos, prior["anchor"])
        if "absolute" in prior:
            answers["position"] = place.propose(pos, prior["absolute"])
        answers["literal"] = place.propose(pos, opening["mode"])
        answers["mark"] = Move(pos.first, pos.stop, (self.end,))
        for name in ("signed", "global_signed", "free"):
            answers[name] = place.propose(pos, opening[name])
        return answers

    def join(self, text: Words) -> Answers:
        """Match the dynamic opening without having seen the repeated word before."""
        m = text.index(self.end)
        if m + 1 >= len(text):
            return {}
        repeated = text[m + 1]
        if not self.valid(repeated):
            return {}
        proposals: Answers = {}
        for form in self.forms:
            tail = form.shell.right
            j = m + 2 + len(tail)
            if text[m + 2 : j] != tail or j + 2 > len(text):
                continue
            guess = form.earlier.guess(text[:m])
            if form.earlier.index < m:
                guess["absolute"] = text[form.earlier.index]
            for name, role in (("anchor", "copied"), ("absolute", "position")):
                if guess.get(name) == repeated:
                    proposals.setdefault(role, Move(m, j, form.shell.old))
        if proposals.get("copied") is not None:
            proposals["mark"] = Move(m, m + 2, ())
        return proposals

    def propose(self, text: Words, old: Answers, *, split: bool) -> Answers:
        """Apply the same decisions to every eligible query, before scoring."""
        answers: Answers = dict.fromkeys(ROLES)
        answers.update(self.split(text) if split else self.join(text))
        m = answers["copied"]
        if m is not None:
            answers.update(self.scope.limits(text, m, split=split))
        for label in ("joint", "across", "keep"):
            answers[label] = old[label]
        return answers


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", nargs="+", choices=(*ARTICLES, "prompts"))
    args = parser.parse_args()
    policy = Repetition(load())
    print(policy.total, vars(policy.global_rule))
    for case in policy.forms:
        print(case.shell, vars(case.earlier))
    width = policy.scope
    print(width.short, width.long, width.always)
    for flanks in (width.direct, width.pool):
        print(len(flanks.pages), len(flanks.left), len(flanks.right))
    for name in args.part:
        Ledger(NAME, ROLES, policy.end).record(name, policy.propose)
