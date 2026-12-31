"""Check actual later openings and independent evidence for a reusable split or join."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.simple.shapes.echo import GUESSES, NAME, ROLES, Repetition, origins
from ai.training.simple.shapes.family_score import following, next_openings
from ai.training.simple.shapes.observe import load
from ai.training.simple.shapes.origins import Choice
from ai.training.simple.shapes.probe import Tally
from ai.training.simple.shapes.repetition import digest, known
from ai.training.simple.shapes.rows import ARTICLES, WORK
from ai.training.simple.shapes.sheet import trials
from ai.training.simple.shapes.write import visible

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.simple.shapes.align import Move
    from ai.training.simple.shapes.observe import Material
    from ai.training.simple.shapes.rows import Words
    from ai.training.simple.shapes.sheet import Trial

STEPS = ("copied", "bare", "bounded", "separate", "coupled", "reversed", "shared")


class Check:
    """Reuse a fully observed procedure without looking up other evaluation pages."""

    def __init__(self, data: Material) -> None:
        """Keep exact earlier contexts for the novelty checks."""
        self.policy = Repetition(data)
        self.words = {r.word for r in origins(data)}
        self.units = known(WORK)
        self.end = data.end

    def member(self, trial: Trial) -> bool:
        """Allow any occupant of the post-boundary position at this particular change."""
        m = trial.local(split=True)
        if m is None:
            return False
        slot = Choice.inspect(trial.article.source(split=True), m, self.end)
        return slot is not None and slot[0] == self.policy.scope.form.shell

    def returned(self, y: Words, x: Words, *, split: bool) -> dict[str, bool]:
        """Check reversibility using only the proposed output as the new question."""
        p = self.policy
        results = p.join(y) if split else p.split(y)
        m = results.get("copied")
        if m is not None:
            results.update(p.scope.limits(y, m, split=not split))
        return {role: visible(results.get(role), y) == x for role in STEPS}


class Study:
    """Record every source and distinguish a lexical question from an entire passage."""

    def __init__(self, c: Check) -> None:
        """Use separate denominators for splits and joins."""
        self.c = c
        self.pop: Counter[str] = Counter()
        self.tables: dict[str, Tally] = {}

    def add(
        self, name: str, base: str, labels: set[str], hits: dict[str, bool]
    ) -> None:
        """Compare registered answers on exactly the same rows."""
        if name not in self.tables:
            self.tables[name] = Tally(base)
        self.tables[name].submit(labels, hits)

    def reference_groups(
        self, x: Words, target: str | None, labels: set[str]
    ) -> set[str]:
        """Define the repeat question independently of the chosen copy position."""
        groups = set(labels)
        if target is not None:
            groups.add("available")
            groups.update("available_" + label for label in labels)
            if target in x and self.c.policy.valid(target):
                groups.add("repeat")
                groups.update("repeat_" + label for label in labels)
                if target not in self.c.words:
                    groups.add("unobserved_repeat")
                if target not in self.c.policy.independent.vocabulary.words:
                    groups.add("unobserved_mass")
        return groups

    def lexical(self, trial: Trial, next_word: str | None, labels: set[str]) -> None:
        """Compare the spelling after the actual first mark with our held-out proposal."""
        x = trial.article.source(split=True)
        guesses = {
            r: following(visible(m, x), self.c.end)
            for r, m in trial.split_answers.items()
            if r in GUESSES
        }
        anchor = guesses["anchor"]
        groups = set(labels)
        if anchor is not None:
            groups.add("anchored")
            if self.c.policy.valid(anchor):
                groups.add("letter")
        other = following(trial.article.two, self.c.end)
        for name, target in (("continuation", next_word), ("parallel", other)):
            hits = {r: target is not None and w == target for r, w in guesses.items()}
            self.add(name, "anchor", self.reference_groups(x, target, groups), hits)

    def passage(self, trial: Trial, groups: set[str], *, split: bool) -> None:
        """Separate physical sites from all words inserted there and the whole passage."""
        task = "split" if split else "join"
        self.pop[task] += 1
        article = trial.article
        x = article.source(split=split)
        target = article.other(split=split)
        ref = trial.local(split=split)
        answers = {
            r: m for r, m in trial.responses(split=split).items() if r not in GUESSES
        }
        actions = {r: m is not None for r, m in answers.items()}
        labels = set(groups)
        for name in STEPS:
            if actions[name]:
                labels.add(name)
                self.pop[task + "_" + name] += 1
        if actions["shared"] and not actions["separate"]:
            labels.add("additional")
        if actions["shared"] and not actions["coupled"]:
            labels.add("separated_flanks")
        self.add(task + "_coverage", "shared", labels, actions)
        self.add(
            task + "_whole",
            "shared",
            labels,
            {r: visible(m, x) == target for r, m in answers.items()},
        )
        if ref is not None:
            self.site(task, labels, ref, answers)
        m = answers["copied"]
        if m is not None:
            y = m.apply(x)
            self.repeat(task, x, y, labels)

    def site(
        self, task: str, labels: set[str], ref: Move, answers: dict[str, Move | None]
    ) -> None:
        """Evaluate only where a unique placement exists in the two renderings."""
        self.add(
            task + "_location",
            "shared",
            labels,
            {r: m is not None and m[:2] == ref[:2] for r, m in answers.items()},
        )
        self.add(
            task + "_exact", "shared", labels, {r: m == ref for r, m in answers.items()}
        )

    def repeat(self, task: str, x: Words, y: Words, labels: set[str]) -> None:
        """Check the dynamic word and output against the earlier corpus."""
        split = task == "split"
        form = following(y if split else x, self.c.end)
        if form is None:
            raise ValueError("No opening after movement")
        if form not in self.c.words:
            labels.add("new_word")
        if form not in self.c.policy.independent.vocabulary.words:
            labels.add("new_mass")
        if digest(y) not in self.c.units:
            labels.add("new_output")
        recovered = self.c.returned(y, x, split=split)
        self.add(task + "_recovered", "shared", labels, recovered)

    def record(self, row: Trial, word: str | None) -> None:
        """Keep every underlying page including those too short to supply."""
        self.pop["pages"] += 1
        groups: set[str] = set()
        if self.c.member(row):
            self.pop["member"] += 1
            groups.add("member")
        if row.article.issue_one:
            self.lexical(row, word, groups)
            self.passage(row, groups, split=True)
        if row.article.issue_two:
            self.passage(row, groups, split=False)

    def publish(self, folder: Path) -> None:
        """Save anonymous counts, keeping unpublished wording in local ledgers."""
        folder.mkdir(parents=True, exist_ok=True)
        print(folder, self.pop, flush=True)
        with (folder / "population.tsv").open("w", encoding="utf-8") as f:
            for label, n in sorted(self.pop.items()):
                print(label, n, sep="\t", file=f)
        for name, table in self.tables.items():
            table.report(folder / f"{name}.tsv")


def run(check: Check, part: str) -> None:
    """Check both publication orders without mixing denominators."""
    for mirror in (False,) if part == "prompts" else (False, True):
        study = Study(check)
        read = trials(part, check.end, mirror=mirror, roles=ROLES, folder=NAME)
        later = next_openings(part, check.end, mirror=mirror)
        for row, word in zip(read, later, strict=True):
            study.record(row, word)
        study.publish(WORK / part / NAME / ("mirror" if mirror else "main"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", nargs="+", choices=(*ARTICLES, "prompts"))
    args = parser.parse_args()
    replay = Check(load())
    for which in args.part:
        run(replay, which)
