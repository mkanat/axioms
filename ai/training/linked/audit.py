"""Separate metadata, spelling, word count and repeated substitution effects."""

from __future__ import annotations

import argparse
import csv
import itertools
from collections import Counter, defaultdict
from fractions import Fraction
from typing import TYPE_CHECKING

from ai.training.linked.questions import OUT, read, residue, utterances
from ai.training.linked.run import credit

if TYPE_CHECKING:
    from ai.training.linked.questions import Table, Trial, Words
    from ai.training.linked.run import Scores

type Item = tuple[Trial, Scores]
type Parts = tuple[Words, Words]


def metadata(trial: Trial, rows: Table) -> Scores:
    """Use concealed numbers or contributors alone to flag sampling associations."""
    candidates = []
    for order in itertools.permutations(trial.answers, len(trial.prompts)):
        costs = owners = 0
        for x, y in zip(trial.prompts, order, strict=True):
            costs += abs(x - y)
            owners += rows[x].owner == rows[y].owner
        candidates.append({"near_id": Fraction(-costs), "owner": Fraction(owners)})
    return credit(candidates)


def load(part: str, seed: int, name: str = "score") -> list[Scores]:
    """Read saved fractions, checking that every panel and index still agrees."""
    trials = read(part, seed)
    answers = []
    with (OUT / f"{name}-{part}-{seed}.tsv").open(encoding="utf-8") as stream:
        for i, (t, row) in enumerate(
            zip(trials, csv.DictReader(stream, delimiter="\t"), strict=True)
        ):
            if int(row.pop("i")) != i or row.pop("panel") != t.panel:
                raise ValueError("Changed question order")
            answers.append({k: Fraction(v) for k, v in row.items()})
    return answers


def parts(trial: Trial, rows: Table) -> Parts:
    """Keep the ordered residual words of the first linked pair."""
    a, b = rows[trial.prompts[0]].words, rows[trial.answers[0]].words
    return residue(a, b), residue(b, a)


def unique(questions: list[Item], rows: Table) -> list[Scores]:
    """Weight each unordered pair of changes equally within a panel."""
    groups: dict[tuple[Words, ...], list[Scores]] = defaultdict(list)
    for trial, scores in questions:
        groups[tuple(sorted(parts(trial, rows)))].append(scores)
    return [
        {m: sum((r[m] for r in values), Fraction()) / len(values) for m in values[0]}
        for values in groups.values()
    ]


def strata(items: list[Item], rows: Table) -> dict[str, list[Scores]]:
    """Depend only on the visible questions and their authors for this breakdown."""
    cuts: dict[str, list[Scores]] = defaultdict(list)
    for t, scores in items:
        cuts["all"].append(scores)
        if t.panel == "crossed":
            continue
        a, b = parts(t, rows)
        prompt, answer = rows[t.prompts[0]], rows[t.answers[0]]
        cuts["single" if len(a) == len(b) == 1 else "multiple"].append(scores)
        if min(len(a), len(b)) >= 2:
            cuts["both_multiple"].append(scores)
        if all(x not in answer.words for x in prompt.words if x[0].isalnum()):
            cuts["no_words"].append(scores)
        if scores["near_id"] == 0:
            cuts["not_nearest"].append(scores)
        if all(rows[i].owner != "CK" for i in t.answers + t.prompts):
            cuts["outside_CK"].append(scores)
        if prompt.owner != answer.owner:
            cuts["owners_differ"].append(scores)
    if items[0][0].panel != "crossed":
        cuts["per_change"] = unique(items, rows)
    return cuts


def results(rows: Table, part: str, seed: int) -> dict[str, list[Item]]:
    """Keep controls out of the prediction step."""
    panels: dict[str, list[Item]] = defaultdict(list)
    for t, scores in zip(read(part, seed), load(part, seed), strict=True):
        scores.update(metadata(t, rows))
        panels[t.panel].append((t, scores))
    return panels


def summarize(rows: Table, part: str, seed: int) -> None:
    """Report paired changes of the primary rule and descriptive controls."""
    panels = results(rows, part, seed)
    methods = (
        "near_id",
        "owner",
        "length",
        "letters",
        "frequency",
        "row",
        "signed",
        "both",
        "interval",
        "pieces",
        "backward",
        "pieces_frequency",
        "pieces_product",
        "spell_pieces",
    )
    print("panel", "group", "n", *methods, "wins/losses/ties", sep="\t")
    for panel, items in panels.items():
        for label, group in strata(items, rows).items():
            rates = [
                f"{float(sum(d[k] for d in group) / len(group) * 100):.2f}"
                for k in methods
            ]
            counts = Counter(d["pieces"] for d in group)
            win, loss = counts[Fraction(1)], counts[Fraction(0)]
            print(
                panel,
                label,
                len(group),
                *rates,
                f"{win}/{loss}/{len(group) - win - loss}",
                sep="\t",
            )
        for other in (
            "letters",
            "both",
            "interval",
            "backward",
            "pieces_signed",
            "pieces_product",
        ):
            wins = sum(s["pieces"] > s[other] for _, s in items)
            loss = sum(s["pieces"] < s[other] for _, s in items)
            print(panel, "vs_" + other, wins, loss, len(items) - wins - loss, sep="\t")


def stability(part: str, seeds: list[int]) -> None:
    """Compare independently shuffled panels on the same held-out components."""
    values: dict[str, list[float]] = defaultdict(list)
    for seed in seeds:
        totals: Counter[str] = Counter()
        mass: dict[str, Fraction] = defaultdict(Fraction)
        for t, scores in zip(read(part, seed), load(part, seed), strict=True):
            totals[t.panel] += 1
            mass[t.panel] += scores["pieces"]
        for panel, n in totals.items():
            values[panel].append(float(mass[panel] / n * 100))
    for panel, s in values.items():
        print(panel, *[f"{v:.2f}" for v in s], sep="\t")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=["dev", "test"])
    parser.add_argument("seeds", type=int, nargs="*", default=[0])
    args = parser.parse_args()
    if len(args.seeds) > 1:
        stability(args.part, args.seeds)
    else:
        summarize(utterances(args.part), args.part, args.seeds[0])
