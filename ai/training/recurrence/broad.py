"""Count every nonempty opening including those for which X is not available."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.recurrence.ledger import SIMPLE, load, records, trials
from ai.training.recurrence.measure import Score, methods
from ai.training.recurrence.policy import use

if TYPE_CHECKING:
    from ai.training.recurrence.ledger import Seq, Trial


class Totals(NamedTuple):
    """The first four horizons with full through End reported separately."""

    one: int
    two: int
    three: int
    six: int
    full: int


def fixed(split: str, index: int) -> dict[str, Totals]:
    """Use the separately verified, all-openings totals for unchanged replies."""
    source = SIMPLE / f"{split}.all.score"
    rows = source.read_text(encoding="utf-8").splitlines()
    if rows[0] != "measure all clear":
        raise ValueError("Unexpected suffix table")
    values = {r.split()[0]: int(r.split()[index]) for r in rows[1:]}
    return {
        "n": Totals(
            values["cuts"],
            values["actual_2"],
            values["actual_3"],
            values["actual_6"],
            values["cuts"],
        ),
        **{
            name: Totals(
                *(
                    values[k + "_" + name]
                    for k in ("one", "real_2", "real_3", "real_6", "full")
                )
            )
            for name in ("whole", "column")
        },
    }


def changes(t: Trial, p: dict[str, Seq]) -> dict[tuple[str, str], Seq]:
    """Compare using all six positions as a unit with keeping a column at a time."""
    result = {}
    if use(t.vote("move")):
        result[("whole", "prefer")] = p["move"]
        result[("whole", "share")] = p["share"]
        result[("column", "use_move")] = p["move"]
        result[("column", "use_step")] = p["step"]
    if use(t.vote("step")):
        result[("column", "step_vote")] = p["step"]
    return result


def score_panel(
    split: str, index: int, scores: dict[tuple[str, str], tuple[Score, Score]]
) -> None:
    """Add paired differences to the appropriate literal baseline."""
    cells = fixed(split, index)
    print("all" if index == 1 else "clear")
    print("rule one two three six full changed6 gains6 losses6 pages+ pages-")
    for name, t in cells.items():
        print(name, *t)
    for (base, name), (old, new) in scores.items():
        counts = new.counts()
        now = [
            a + b - c
            for a, b, c in zip(cells[base], counts[:5], old.counts()[:5], strict=True)
        ]
        print(name, *now, *counts[5:])


def rate(t: Trial, hits: Counter[str]) -> None:
    """Check the location itself, even when neighboring Masses are wrong."""
    v = t.vote("move")
    if not use(v):
        return
    w = int(t.data["w"])
    if v.step + w > 6:
        return
    x = t.visible[:w]
    positions = [j for j in range(7 - w) if t.answer[j : j + w] == x]
    hits["n"] += 1
    hits["one"] += bool(positions)
    hits["placed"] += v.step in positions
    hits["first"] += positions[:1] == [v.step]
    hits["initial"] += 0 in positions
    hits["adjacent"] += (v.step + 1) % (7 - w) in positions
    hits["first_run"] += t.replies["move"][: v.step + w] == t.answer[: v.step + w]
    hits["exact"] += t.replies["move"] == t.answer


def run(split: str) -> None:
    """Compare all predictions and the set with no flagged training overlap."""
    scores: list[dict[tuple[str, str], tuple[Score, Score]]] = [
        defaultdict(lambda: (Score(), Score())) for _ in range(2)
    ]
    rates: dict[str, Counter[str]] = defaultdict(Counter)
    info = records(SIMPLE / f"{split}.evidence")
    for t, evidence in zip(trials(split, load(split)), info, strict=True):
        p = methods(t, evidence)
        n = len(t.answer) - int(0 in t.answer)
        for k, proposed in changes(t, p).items():
            old = p["end_" + k[0]]
            for panel in scores[: 1 + int(t.clear)]:
                before, after = panel[k]
                before.add(t.row, n, t.answer, old, old)
                after.add(t.row, n, t.answer, proposed, old)
        rate(t, rates["all"])
        rate(t, rates["one_word" if t.data["w"] == "1" else "multiword"])
        if t.clear:
            rate(t, rates["clear"])
    for index, panel in enumerate(scores, 1):
        score_panel(split, index, panel)
    print("panel n one placed first initial adjacent first_run exact")
    for key, hits in rates.items():
        print(
            key,
            *(
                hits[k]
                for k in (
                    "n",
                    "one",
                    "placed",
                    "first",
                    "initial",
                    "adjacent",
                    "first_run",
                    "exact",
                )
            ),
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    run(parser.parse_args().split)
