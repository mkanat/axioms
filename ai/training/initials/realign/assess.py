"""Compare assignments with independent titles and with two prompted readings."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import Articles
from ai.training.initials.novel import locations
from ai.training.initials.realign.panel import FLAGS, reviewed
from ai.training.initials.realign.paths import WORK, paths
from ai.training.initials.realign.predict import read
from ai.training.initials.scan import examples
from ai.training.initials.score import Comparison

if TYPE_CHECKING:
    from ai.training.initials.novel import Location
    from ai.training.initials.realign.grid import Selection
    from ai.training.initials.realign.panel import Vote
    from ai.training.initials.realign.predict import Index
    from ai.training.initials.scan import Example


type Labels = dict[Index, str]
TITLES = Path("tmp/symbols/encyclopedia")
BENCHMARKS = (
    "near",
    "far",
    "caps",
    "keep",
    "both",
    "of",
    "global",
    "case",
    "reversed",
    "four",
    "exact",
    "spellings",
    "otherS",
)
CONTRAST = (
    *(("single", x) for x in BENCHMARKS),
    ("cross", "single"),
    ("once", "single"),
    ("cross", "use-near"),
    ("cross", "use-keep"),
    ("later", "cross"),
    ("later", "previous"),
    ("forward", "fresh"),
    ("otherS", "near"),
)


def digits(mask: str) -> str:
    """Express the mask using the reader's printed position numbers."""
    return "".join(str(i) for i, b in enumerate(mask, 10 - len(mask)) if b == "1")


class Trial(NamedTuple):
    """Carry the location and selected words through scoring."""

    e: Example
    where: Location
    answers: Selection
    names: dict[str, str]

    def output(self, *, start: bool) -> Selection:
        """Compare the complete set of positions, or only its first position."""
        return {w: (s[0] if start else s) for w, s in self.answers.items()}

    def groups(self) -> list[str]:
        """Inspect fixed sources of ambiguity and reuse without changing predictions."""
        w = self.e.answer()
        possible_of = any(self.e.prior[int(n) - 10] == "of" for n in self.names)
        return [
            "O" if w[0] == "O" else "other",
            "of" if possible_of else "outside",
            "same" if len(self.names) == 1 else "different",
            *(
                x
                for x in self.where.groups
                if x in {"novel", "folded", "clear", "fresh"}
            ),
        ]


def trials(split: str) -> dict[Index, Trial]:
    """Join by coordinate after assignments have been saved."""
    selected = dict(read(split))
    result = {}
    for e, place in zip(examples(split), locations(split), strict=True):
        key = (e.row, e.column)
        if (place.row, place.col) != key:
            raise ValueError("Location mismatch")
        options = paths(e.prior, e.answer())
        if len(options) <= 1:
            continue
        chosen = selected.pop(key)
        if not set(chosen.values()) <= set(options):
            raise ValueError("Unexpected mask")
        names = {digits(m)[0]: " ".join(e.prior[-len(m) :]) for m in options}
        result[key] = Trial(e, place, {k: digits(m) for k, m in chosen.items()}, names)
    if selected:
        raise ValueError("Extraneous prediction")
    return result


def title_names(split: str, rows: dict[Index, Trial]) -> set[str]:
    """Collect exact page titles matching any whole candidate after case folding."""
    wanted = {
        name.casefold()
        for t in rows.values()
        if len(t.names) > 1
        for name in t.names.values()
    }
    titles = set()
    for s in ("train", split):
        with (TITLES / f"{s}.titles").open(encoding="utf-8") as f:
            for line in f:
                key = line.removesuffix("\n").casefold()
                if key in wanted:
                    titles.add(key)
    return titles


class Summary:
    """Count exact readings per method and signed changes within pages."""

    def __init__(self) -> None:
        """Preserve vote disagreements and absent witnesses separately."""
        self.hits: dict[str, Counter[str]] = defaultdict(Counter)
        self.n: Counter[str] = Counter()
        self.cover: Counter[str] = Counter()
        self.paired: dict[tuple[str, str, str], Comparison] = defaultdict(Comparison)

    def add(
        self, task: str, t: Trial, goal: str, *, start: bool, breakdown: bool = True
    ) -> None:
        """Include every definite label, even one outside the admissible starts."""
        choices = t.output(start=start)
        groups = [task]
        if breakdown:
            groups.extend(task + "." + g for g in t.groups())
        for group in groups:
            self.n[group] += 1
            for name, value in choices.items():
                self.hits[group][name] += value == goal
            for a, b in CONTRAST:
                if choices[a] != choices[b]:
                    self.paired[(group, a, b)].add(
                        t.where.page, choices[a], choices[b], goal
                    )

    def report(self) -> None:
        """Show unchanged and changed rows separately."""
        print("coverage n")
        for k, n in sorted(self.cover.items()):
            print(k, n)
        methods = list(next(iter(self.hits.values())))
        print("task n", *methods)
        for group, n in self.n.items():
            print(group, n, *(self.hits[group][m] for m in methods))
        print(
            "task method versus changed won lost net pages+ pages0_changed pages- omit_min omit_max"
        )
        for keys, paired in sorted(self.paired.items()):
            print(*keys, *paired.totals())


def titles(split: str, rows: dict[Index, Trial], summary: Summary) -> Labels:
    """Count ambiguous, unique and missing references, and separate the query title."""
    labels = {}
    valid = title_names(split, rows)
    pages = Articles(split)
    seen = set()
    for key, t in rows.items():
        if len(t.names) == 1:
            continue
        matches = [k for k, v in t.names.items() if v.casefold() in valid]
        summary.cover["titles." + str(len(matches))] += 1
        if len(matches) != 1:
            continue
        goal = matches[0]
        labels[key] = goal
        summary.add("title", t, goal, start=True)
        page = pages.by_row(t.e.row)
        name = t.names[goal].casefold()
        kind = "own" if name == page.title.casefold() else "elsewhere"
        summary.add("title." + kind, t, goal, start=True, breakdown=False)
        pair = (t.e.answer(), name)
        if pair not in seen:
            seen.add(pair)
            summary.add("title.first", t, goal, start=True, breakdown=False)
    return labels


def reverse(split: str) -> Labels:
    """Use the separately verified reverse labels only for measuring reader agreement."""
    lookup = {}
    with (WORK / "witnesses" / f"{split}.labels.tsv").open(encoding="utf-8") as f:
        header = f.readline().split()
        for line in f:
            r = dict(zip(header, line.removesuffix("\n").split("\t"), strict=True))
            if r["source"] == "train" and r["channel"] == "reverse":
                lookup[(int(r["row"]), int(r["column"]))] = str(10 - int(r["width"]))
    return lookup


def agreement(a: str, b: str) -> str:
    """Preserve both uncertainty and lack of a link."""
    if a == b:
        return a if a in FLAGS else "both"
    if a in FLAGS:
        return "only_b" if b not in FLAGS else "flags"
    return "only_a" if b in FLAGS else "disagree"


def audit(
    summary: Summary, t: Trial, votes: tuple[Vote, Vote], title: str, rev: str
) -> None:
    """Check both the expression start and every contributing position."""
    a, b = votes
    for task, answers in (
        ("name", (a.start, b.start)),
        ("letters", (a.letters, b.letters)),
    ):
        grade = agreement(*answers)
        summary.cover[task + "." + grade] += 1
        for side, x in zip(("a", "b"), answers, strict=True):
            if x not in FLAGS:
                summary.add(
                    task + "." + side, t, x, start=task == "name", breakdown=False
                )
        if grade != "both":
            continue
        goal = answers[0]
        summary.add(task, t, goal, start=task == "name")
        if task == "letters":
            summary.add("initial", t, goal[0], start=True, breakdown=False)
        if goal[0] not in t.names or (task == "letters" and goal[-1] != "9"):
            summary.cover[task + ".unavailable"] += 1
        for kind, ref in (("reverse", rev), ("title", title)):
            if ref:
                summary.cover[f"{task}.{kind}.{ref == goal[0]}"] += 1
        if not rev and not title:
            summary.add(
                task + ".neither", t, goal, start=task == "name", breakdown=False
            )
    if a == b and a.start not in FLAGS and a.letters not in FLAGS:
        summary.cover[f"joint.same_start.{a.start == a.letters[0]}"] += 1


def run(split: str, *, blind: bool) -> None:
    """Analyze titles independently, then compare with reading judgments if present."""
    rows = trials(split)
    summary = Summary()
    labels = titles(split, rows, summary)
    if blind:
        if split != "test":
            raise ValueError("Reading panel was reserved for test articles")
        independent = reverse(split)
        for key, pair in reviewed().items():
            audit(
                summary, rows[key], pair, labels.get(key, ""), independent.get(key, "")
            )
    summary.report()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--blind", action="store_true")
    args = parser.parse_args()
    run(args.split, blind=args.blind)
