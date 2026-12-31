"""Evaluate reordering, its inverse and the independent evidence for a new opening."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.simple.shapes.family import NAME, ROLES, Family, popular, training
from ai.training.simple.shapes.observe import load
from ai.training.simple.shapes.probe import Tally
from ai.training.simple.shapes.reorder import Transfer, transfers
from ai.training.simple.shapes.repetition import digest, known
from ai.training.simple.shapes.rows import ARTICLES, SIMPLE, WORK, bodies, pairs
from ai.training.simple.shapes.sheet import pages, trials
from ai.training.simple.shapes.write import visible

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.simple.shapes.family import Use
    from ai.training.simple.shapes.rows import Words
    from ai.training.simple.shapes.sheet import Page, Trial


def following(x: Words | None, end: str) -> str | None:
    """Pick the first word of a second unit when present."""
    if x is None or end not in x:
        return None
    i = x.index(end) + 1
    return x[i] if i < len(x) else None


def next_openings(part: str, end: str, *, mirror: bool) -> Iterator[str | None]:
    """Open the originally withheld continuation from the source account for scoring."""
    if part == "prompts":
        for _ in pages(part, end, mirror=False):
            yield None
        return
    for _, first, second in pairs(SIMPLE, part):
        rows = bodies(second if mirror else first, end)
        yield rows[1][0] if len(rows) > 1 and rows[1] else None


def given_order(article: Page, f: Family) -> set[str]:
    """Check whether this pair exhibits the same movement, even with different tails."""
    if not (article.issue_one and article.issue_two):
        return set()
    one, two = article.source(split=True), article.source(split=False)
    i = two.index(f.end)
    earlier, later = two[:i], two[i + 1 :]
    found = transfers(one, earlier, later)
    if not found:
        return set()
    if len(found) != 1:
        return {"ambiguous"}
    m = found[0]
    labels = {"reordered"}
    if m.complete(one, earlier, later):
        labels.add("reordered_complete")
    if (m.links.left, m.links.right) == (f.left, f.right):
        labels.add("member")
        if "reordered_complete" in labels:
            labels.add("member_complete")
    return labels


def positions(f: Family, text: Words, back: Words) -> dict[str, bool]:
    """Try to undo the movement with a discovered or fixed first length."""
    if text.count(f.end) != 1:
        return {"inverse": False, "constant": False, "first_invariant": False}
    choices = list(f.join_options(text))
    if len(choices) != 1:
        return {"inverse": False, "constant": False, "first_invariant": False}
    pieces, links = choices[0]
    fixed = Transfer(f.a.lengths[0], len(pieces.b), len(pieces.c), links)
    i = text.index(f.c[0])
    invariant = Transfer(i, len(pieces.b), len(pieces.c), links)
    return {
        "first_invariant": invariant.join(text, f.end) == back,
        "inverse": f.join(text) == back,
        "constant": fixed.join(text, f.end) == back,
    }


class Study:
    """Count each direction and score a next word without reading it during construction."""

    def __init__(self, rows: list[Use], end: str) -> None:
        """Record training payloads only for checking later repetitions."""
        self.f = Family(rows, end)
        self.a = {r.parts.a for r in rows}
        self.b = {r.parts.b for r in rows}
        self.units = known(WORK)
        with (WORK / "counts.tsv").open(encoding="utf-8") as file:
            self.masses = {line.split("\t", 1)[0] for line in file}
        self.counts: Counter[str] = Counter()
        self.measure: dict[str, Tally] = {}

    def record(self, name: str, out: dict[str, bool], labels: set[str]) -> None:
        """Compare each method to the declared signed decision on the same questions."""
        if name not in self.measure:
            self.measure[name] = Tally("signed")
        self.measure[name].submit(labels, out)

    def lexical(
        self,
        guesses: dict[str, str | None],
        target: str | None,
        label: str,
        groups: set[str],
    ) -> None:
        """Separate unrestricted and restricted written continuations."""
        labels = set(groups)
        if target is not None:
            labels.add("available")
        if target in self.f.options:
            labels.add("competing")
            labels.add("observed_" + target)
            labels.update({"competing_" + s for s in groups})
        self.record(
            label,
            {role: target is not None and w == target for role, w in guesses.items()},
            labels,
        )

    def openings(self, trial: Trial, word: str | None, labels: set[str]) -> None:
        """Check both future texts and the inverse on every eligible single opening."""
        p = trial.article
        x = p.source(split=True)
        (parts,) = self.f.split_options(x)
        initial = parts.a[0]
        other = following(p.two, self.f.end)
        groups = set(labels)
        if parts.a not in self.a and parts.b not in self.b:
            groups.add("new_payloads")
        if p.clean and digest(x) not in self.units:
            groups.add("fresh")
        if initial not in self.masses:
            groups.add("new_mass")
        if word in self.f.options and other in self.f.options:
            groups.add("agree" if word == other else "conflict")
        self.counts.update("split_" + label for label in groups)
        rendered = {r: visible(m, x) for r, m in trial.split_answers.items()}
        predicted = {r: following(value, self.f.end) for r, value in rendered.items()}
        self.lexical(predicted, word, "continuation", groups)
        self.lexical(predicted, other, "parallel", groups)
        self.quality(p, rendered, groups)

    def quality(self, p: Page, rendered: dict[str, Words], groups: set[str]) -> None:
        """Measure exact agreement, novel text and recovery separately."""
        x = p.source(split=True)
        checks = {name: positions(self.f, y, x) for name, y in rendered.items()}
        for label in ("inverse", "constant", "first_invariant"):
            self.record(label, {r: vals[label] for r, vals in checks.items()}, groups)
        self.record(
            "split_seen",
            {r: digest(y) in self.units for r, y in rendered.items()},
            groups,
        )
        self.record("split_whole", {r: y == p.two for r, y in rendered.items()}, groups)
        first = {
            r: y[: y.index(self.f.end)] if self.f.end in y else y
            for r, y in rendered.items()
        }
        self.record("first", {r: z == p.start for r, z in first.items()}, groups)
        self.record(
            "first_seen", {r: digest(z) in self.units for r, z in first.items()}, groups
        )

    def issued(self, trial: Trial, following_word: str | None) -> None:
        """Retain all eligible sources in denominators, even without another account."""
        p = trial.article
        groups = given_order(p, self.f)
        self.counts.update(groups)
        self.counts["pages"] += 1
        self.counts["issued_split"] += p.issue_one
        self.counts["issued_join"] += p.issue_two
        for label, split in (("split", True), ("join", False)):
            answers = trial.responses(split=split)
            if answers:
                source, target = p.source(split=split), p.other(split=split)
                self.record(
                    label + "_issued",
                    {r: visible(m, source) == target for r, m in answers.items()},
                    groups,
                )
        if trial.split_answers.get("signed") is not None:
            self.counts["split"] += 1
            self.openings(trial, following_word, groups)
        if trial.join_answers.get("signed") is not None:
            self.counts["join"] += 1
            self.counts.update("join_" + label for label in groups)
            x = p.source(split=False)
            rendered = {r: visible(m, x) for r, m in trial.join_answers.items()}
            self.record(
                "join_whole", {r: y == p.one for r, y in rendered.items()}, groups
            )
            self.record(
                "join_seen",
                {r: digest(y) in self.units for r, y in rendered.items()},
                groups,
            )

    def publish(self, out: Path) -> None:
        """Keep alternate publication orders separate."""
        out.mkdir(parents=True, exist_ok=True)
        with (out / "population.tsv").open("w", encoding="utf-8") as file:
            for key, n in sorted(self.counts.items()):
                print(key, n, sep="\t", file=file)
        print(out, self.counts, flush=True)
        for label, tally in self.measure.items():
            tally.report(out / f"{label}.tsv")


def run(part: str, rows: list[Use], end: str) -> None:
    """Check decisions on both orientations before opening the hidden continuations."""
    for mirror in (False,) if part == "prompts" else (False, True):
        study = Study(rows, end)
        decisions = trials(part, end, mirror=mirror, roles=ROLES, folder=NAME)
        later = next_openings(part, end, mirror=mirror)
        for trial, later_word in zip(decisions, later, strict=True):
            study.issued(trial, later_word)
        study.publish(WORK / part / NAME / ("mirror" if mirror else "main"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", nargs="+", choices=(*ARTICLES, "prompts"))
    args = parser.parse_args()
    mark = load().end
    examples = popular(training(WORK, SIMPLE, mark))
    for split_name in args.part:
        run(split_name, examples, mark)
