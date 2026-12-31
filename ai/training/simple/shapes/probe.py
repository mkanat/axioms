"""Separate a missing position from a missing expression after unrestricted writing."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.simple.shapes.align import Move
from ai.training.simple.shapes.ballot import LIMIT, Bank, Candidates
from ai.training.simple.shapes.observe import load
from ai.training.simple.shapes.origins import Choice, Matrix
from ai.training.simple.shapes.outcomes import Knowledge, Slices
from ai.training.simple.shapes.rows import ARTICLES, WORK
from ai.training.simple.shapes.sheet import trials
from ai.training.simple.shapes.write import direct, nominate

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.simple.shapes.rows import Words
    from ai.training.simple.shapes.sheet import Trial
    from ai.training.simple.shapes.write import Answers


class Tally:
    """Count paired disagreements on identical questions."""

    def __init__(self, primary: str) -> None:
        """Preselect a method for comparisons."""
        self.base = primary
        self.groups: Counter[str] = Counter()
        self.hits: dict[str, Counter[str]] = defaultdict(Counter)
        self.wins: dict[str, Counter[str]] = defaultdict(Counter)
        self.loss: dict[str, Counter[str]] = defaultdict(Counter)

    def submit(self, labels: set[str], hits: dict[str, bool]) -> None:
        """Record hits, gains and losses against each rival."""
        for g in labels | {"all"}:
            self.groups[g] += 1
            for role, hit in hits.items():
                self.hits[g][role] += hit
                self.wins[g][role] += hits[self.base] and not hit
                self.loss[g][role] += hit and not hits[self.base]

    def report(self, path: Path) -> None:
        """Export aggregate outcomes including zero cells."""
        with path.open("w", encoding="utf-8") as out:
            print(
                "group",
                "n",
                "role",
                "correct",
                "base",
                "won",
                "lost",
                sep="\t",
                file=out,
            )
            for g, n in sorted(self.groups.items()):
                for role, x in self.hits[g].items():
                    print(
                        g,
                        n,
                        role,
                        x,
                        self.base,
                        self.wins[g][role],
                        self.loss[g][role],
                        sep="\t",
                        file=out,
                    )


class Observer:
    """Count when providing an observed interval or its remaining words can help."""

    def __init__(self, k: Knowledge) -> None:
        """Keep both directional banks and the separate opening witnesses."""
        self.k = k
        data = k.data
        self.matrix = Matrix(data)
        self.split = Bank(direct(data, split=True), data.end, split=True)
        self.join = Bank(direct(data, split=False), data.end, split=False)

    def options(self, text: Words, site: tuple[int, int], *, split: bool) -> Answers:
        """Supply the exact replaced interval without revealing its replacement."""
        i, j = site
        holder = self.split if split else self.join
        c = Candidates()
        old = text[i:j]
        if old in holder.buckets:
            left = text[max(0, i - LIMIT) : i][::-1]
            right = text[j : j + LIMIT]
            bucket = holder.buckets[old]
            c.record(i, j, bucket, bucket.matches(left, right))
        a = {
            name: nominate(c, text, name)
            for name in ("prior", "later", "neighbors", "joint", "across")
        }
        a["mode"] = c.frequent(len(text))
        a["mark"] = Move(i, j, (holder.end,) if split else ())
        if split:
            m = a["across"]
            changed = self.matrix.adapt(text, m)
            a["adapted"] = changed.get("signed", m)
            a["override"] = changed.get("override", m)
        return a

    def interval(
        self, trial: Trial, tally: Tally, labels: set[str], *, split: bool
    ) -> None:
        """Compare unrestricted decisions against decisions made given the site."""
        m = trial.local(split=split)
        if m is None:
            raise ValueError("Missing interval")
        text = trial.article.source(split=split)
        answers = self.options(text, (m.first, m.stop), split=split)
        decisions = trial.responses(split=split)
        answers.update(
            {"free_" + name: decisions[name] for name in ("joint", "across", "guarded")}
        )
        tally.submit(labels, {role: m == choice for role, choice in answers.items()})

    def opening(self, trial: Trial, tally: Tally, labels: set[str]) -> None:
        """Supply all but the first symbol after the mark and the competing alternatives."""
        ref = trial.local(split=True)
        if ref is None:
            raise ValueError("Missing interval")
        matrix = self.matrix
        text = trial.article.source(split=True)
        slot = Choice.inspect(text, ref, matrix.end)
        if slot is None:
            return
        frame, actual = slot
        options = matrix.choices.get(frame)
        if not options:
            return
        earlier = (*text[: ref.first], *frame.left[:-1])
        answers = matrix.compare(earlier, options)
        groups = set(labels)
        if actual in options:
            groups.update({"available", "actual_" + actual})
            if actual != answers["mode"]:
                groups.add("minority")
        else:
            groups.add("unavailable")
        if any(c.offset for c in matrix.evidence(earlier, options)):
            groups.add("signed_evidence")
        if earlier[0] not in matrix.vocabulary.words:
            groups.add("unseen_start")
        if all(w not in options for w in earlier):
            groups.add("no_prior_answer")
        tally.submit(groups, {role: w == actual for role, w in answers.items()})

    def conduct(self, part: str) -> None:
        """Submit the two constrained tests only after sealing the unrestricted test."""
        for mirror in (False,) if part == "prompts" else (False, True):
            folder = WORK / part / ("mirror" if mirror else "main")
            folder.mkdir(parents=True, exist_ok=True)
            opening = Tally("signed")
            splits = Tally("across")
            joins = Tally("across")
            slices = Slices(self.k)
            for row in trials(part, self.matrix.end, mirror=mirror):
                m = row.local(split=True)
                if m is None:
                    continue
                labels = slices.aligned(row, m)
                self.interval(row, splits, labels, split=True)
                self.interval(row, joins, labels, split=False)
                self.opening(row, opening, labels)
            opening.report(folder / "given_opening.tsv")
            splits.report(folder / "given_split.tsv")
            joins.report(folder / "given_join.tsv")
            print(folder, opening.groups["all"], dict(opening.hits["all"]), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", nargs="+", choices=(*ARTICLES, "prompts"))
    args = parser.parse_args()
    observation = Observer(Knowledge.training(load()))
    for name in args.part:
        observation.conduct(name)
