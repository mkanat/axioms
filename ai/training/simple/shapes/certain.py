"""Test whether agreements that reach both ends support useful new constructions."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.simple.shapes.align import Move
from ai.training.simple.shapes.ballot import Bank
from ai.training.simple.shapes.derive import Ledger
from ai.training.simple.shapes.observe import load
from ai.training.simple.shapes.origins import Matrix
from ai.training.simple.shapes.rows import ARTICLES
from ai.training.simple.shapes.write import direct, nominate

if TYPE_CHECKING:
    from ai.training.simple.shapes.ballot import Candidates
    from ai.training.simple.shapes.observe import Material
    from ai.training.simple.shapes.rows import Words
    from ai.training.simple.shapes.write import Answers

NAME = "certain"
ROLES = (
    "whole",
    "paired",
    "shared",
    "conserve",
    "seen",
    "echo",
    "strict",
    "repeat",
    "consistent",
    "site_mark",
    "adapt",
    "override",
    "global",
    "keep",
    "middle",
    "joint",
    "across",
    "guarded",
)


def spelling(text: Words, common: frozenset[str]) -> Counter[str]:
    """Preserve multiplicity of every uncommon word and every token with a digit."""
    return Counter(
        w
        for w in text
        if (w.isalpha() and w not in common) or any(map(str.isdecimal, w))
    )


def restricted(c: Candidates, text: Words, common: frozenset[str]) -> Answers:
    """Require progressively stronger evidence from full training agreements."""
    answers: Answers = {}
    for m in c.ordered("across"):
        v = c.votes[m]
        if not (v.left and v.right and v.total >= 2):
            continue
        answers.setdefault("shared", m)
        old = text[m.first : m.stop]
        if spelling(old, common) != spelling(m.insert, common):
            continue
        answers.setdefault("conserve", m)
        if m.width() > 0:
            answers.setdefault("seen", m)
        if v.both:
            answers.setdefault("echo", m)
        if v.left + v.right >= 4:
            answers.setdefault("strict", m)
        if len(v.both) >= 2:
            answers.setdefault("repeat", m)
        if len(answers) == 6:
            break
    return answers


def punctuation(
    text: Words, chosen: Move | None, end: str, *, split: bool
) -> Move | None:
    """Insert or remove only the boundary mark, retaining every other token."""
    if not split:
        i = text.index(end)
        return Move(i, i + 1, ())
    if chosen is None:
        return None
    return Move(chosen.first, chosen.first, (end,))


class Writer:
    """Select only those observations that retained everything outside one interval."""

    def __init__(self, data: Material) -> None:
        """Hold the complete witnesses separately, keeping both orientations."""
        self.common = data.frequent
        self.end = data.end
        self.matrix = Matrix(data)
        rows = tuple(
            row for row in data.rows if row.alignment.complete(row.one, row.two)
        )
        complete = data._replace(rows=rows)
        self.tables = {
            split: Bank(direct(complete, split=split), data.end, split=split)
            for split in (True, False)
        }

    def propose(self, text: Words, old: Answers, *, split: bool) -> Answers:
        """Compare whole witnesses, support, conservation and independent openings."""
        out: Answers = dict.fromkeys(ROLES)
        c = self.tables[split].compare(text)
        out["whole"] = nominate(c, text, "joint")
        out["paired"] = nominate(c, text, "across")
        out.update(restricted(c, text, self.common))
        m = out["conserve"]
        if m is not None:
            built = m.apply(text)
            back = self.tables[not split].compare(built)
            undo = restricted(back, built, self.common).get("conserve")
            if undo is not None and undo.apply(built) == text:
                out["consistent"] = m
        out["site_mark"] = punctuation(text, old["joint"], self.end, split=split)
        changes = self.matrix.adapt(text, m) if split else {}
        out["adapt"] = changes.get("signed", m)
        out["override"] = changes.get("override", m)
        out["global"] = changes.get("global_signed", m)
        for key in ("keep", "middle", "joint", "across", "guarded"):
            out[key] = old[key]
        return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", nargs="+", choices=(*ARTICLES, "prompts"))
    parser.add_argument("--score", action="store_true")
    args = parser.parse_args()
    if args.score:
        from ai.training.simple.shapes.outcomes import Knowledge
        from ai.training.simple.shapes.score import score

        knowledge = Knowledge.training(load())
        for name in args.part:
            score(knowledge, name, ROLES, "conserve", NAME)
    else:
        rule = Writer(load())
        for name in args.part:
            Ledger(NAME, ROLES, rule.end).record(name, rule.propose)
