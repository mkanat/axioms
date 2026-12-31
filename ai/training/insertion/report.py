"""Score all openings and pairs, preserving the failures to answer."""

from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass
from typing import TYPE_CHECKING

from ai.training.completion.evaluate import key
from ai.training.insertion.blind import groups, question, ratings, status
from ai.training.insertion.run import METHODS

if TYPE_CHECKING:
    from ai.training.insertion.blind import Group, Ratings


@dataclass
class Readers:
    """Require two independent decisions on each question and two more on a recheck."""

    whole: Ratings
    match: Ratings
    strict: Ratings

    def evaluate(self, group: Group, method: str, side: int) -> set[str]:
        """Preserve assignments by individual ending without elimination."""
        p, rows = group[side]
        q, _ = group[1 - side]
        if method not in rows:
            return set()
        ending = rows[method].ending
        label = key(f"{p} {ending}")
        outcomes = {"answered"}
        if min(self.whole[label]) >= "1":
            outcomes.add("formed")
        if self.whole[label] == ("2", "2"):
            outcomes.add("accepted")
            if self.strict[label] == ("1", "1"):
                outcomes.add("strict")
                if self.strict[key(f"{q} {ending}")] == ("0", "0"):
                    outcomes.add("contrast")
        if status(group, method) == "eligible":
            decision = self.match[key(question(p, q, ending))]
            expected = "A" if p < q else "B"
            if decision == (expected, expected):
                outcomes.add("right")
                if "accepted" in outcomes:
                    outcomes.add("joint")
                if "strict" in outcomes:
                    outcomes.add("checked")
                if "contrast" in outcomes:
                    outcomes.add("exclusive")
            elif decision[0] == decision[1] != "?":
                outcomes.add("wrong")
            else:
                outcomes.add("unclear")
        return outcomes


def decisions(*, again: bool = False) -> Readers:
    """Validate display identities and print reader agreement on distinct displays."""
    data = Readers(
        ratings("whole", again=again),
        ratings("match", again=again),
        ratings("strict", again=again),
    )
    for task, answers in (
        ("whole", data.whole),
        ("match", data.match),
        ("strict", data.strict),
    ):
        print(
            task, sum(a == b for a, b in answers.values()), "of", len(answers), "agreed"
        )
    yes = {k for k, pair in data.whole.items() if pair == ("2", "2")}
    kept = {k for k, pair in data.strict.items() if pair == ("1", "1")}
    print("Confirmed approvals", len(kept & yes), "of", len(yes))
    return data


def report(*, examples: bool, again: bool = False) -> None:
    """Compare every method at the same 96 openings and 48 pairs."""
    readers = decisions(again=again)
    rows = groups(again=again)
    baseline = [readers.evaluate(group, "inside", j) for group in rows for j in (0, 1)]
    for m in ("inside", "screened") if again else METHODS:
        total: Counter[str] = Counter()
        paired: Counter[str] = Counter()
        comparison: Counter[str] = Counter()
        for i, group in enumerate(rows):
            paired[status(group, m)] += 1
            first, second = (readers.evaluate(group, m, j) for j in (0, 1))
            paired.update(first & second)
            for j, outcome in enumerate((first, second)):
                total.update(outcome)
                if "checked" in outcome:
                    total[f"author_{i // 24 + 1}"] += 1
                previous = baseline[2 * i + j]
                p, r = group[j]
                if examples and "joint" in outcome:
                    print(i, j, m, p, r[m].ending, sorted(outcome))
                if "answered" not in outcome or "answered" not in previous:
                    continue
                comparison["same_output"] += r[m].ending == r["inside"].ending
                for grade in ("accepted", "strict", "checked"):
                    comparison[f"inside_gain_{grade}"] += grade in previous - outcome
                    comparison[f"inside_loss_{grade}"] += grade in outcome - previous
        print(m, "openings", dict(sorted(total.items())))
        print(m, "pairs", dict(sorted(paired.items())))
        print(m, "shared", dict(sorted(comparison.items())))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--examples", action="store_true")
    parser.add_argument("--again", action="store_true")
    args = parser.parse_args()
    report(examples=args.examples, again=args.again)
