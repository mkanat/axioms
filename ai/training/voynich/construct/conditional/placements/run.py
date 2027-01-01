"""Place one EVA word per held line copy with the English count rule."""

from __future__ import annotations

from collections import Counter, defaultdict
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.voynich.construct import data
from ai.training.voynich.construct.conditional.depth.matrix import (
    Matrix,
    Work,
    decisions,
)
from ai.training.voynich.construct.conditional.depth.measure import index, questions
from ai.training.voynich.construct.conditional.grammar.score import read
from ai.training.voynich.construct.score import save

if TYPE_CHECKING:
    from ai.training.voynich.construct.score import Values

HERE = Path(__file__).parent
OUTPUT = data.WORK / "placements.tsv"
HEADER = "fold locus clear offset recorded rival path triple_output"
type Key = tuple[str, data.Line]


def choose(panel: str) -> tuple[data.Records, dict[Key, tuple[str, str]]]:
    """Compute one path per eligible center and ordered four origins."""
    train, test = data.divide(data.SOURCE, panel)
    sites = index(data.lines(train))
    _, matches = questions(sites, data.lines(test))
    work = {d: Work() for d in range(2, 6)}
    matrices = {w: Matrix(sites[w]) for pair in matches for w in pair}
    result = {}
    for (a, b), contexts in matches.items():
        for o in contexts:
            ranks = decisions(
                matrices[a].counts(o, work),
                matrices[b].counts(o, work),
                use_counts=True,
            )
            result[(a, o)] = (b, "".join({1: "R", -1: "A", 0: "T"}[i] for i in ranks))
    return test, result


def place(panel: str) -> list[Values]:
    """Reinsert one candidate at a time without changing later questions."""
    test, lookup = choose(panel)
    result: list[Values] = []
    for record in test:
        row = record.line
        for i in range(2, len(row) - 2):
            key = row[i], row[i - 2 : i] + row[i + 1 : i + 3]
            if key not in lookup:
                continue
            b, h = lookup.pop(key)
            word = {"R": row[i], "A": b, "T": "_"}[h[1]]
            shown = " ".join((*row[:i], f"[{word}]", *row[i + 1 :]))
            result.append(
                (panel, record.name, int(record.clear), i, row[i], b, h, shown)
            )
    if lookup:
        raise ValueError("Missing held question")
    return result


def main() -> None:
    """Check all depth counts and save constructions, summaries and revisions."""
    outputs = [r for p in data.MAIN + data.JOIN for r in place(p)]
    save(OUTPUT, HEADER, outputs)
    save(
        HERE / "changes.tsv",
        HEADER,
        (r for r in outputs if str(r[6])[0] != str(r[6])[1]),
    )
    paths: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    for r in outputs:
        p = str(r[0])
        for name in (p, p[0]):
            paths[(name, "all")][str(r[6])] += 1
            if r[2]:
                paths[(name, "clear")][str(r[6])] += 1
    for line in read(HERE.parent / "depth/scores.tsv"):
        if (
            line["sample"] in {"eva", "joined"}
            and line["mode"] == "count"
            and line["group"] == "all"
        ):
            for letter, col in zip("RAT", ("right", "wrong", "abstain"), strict=True):
                n = sum(
                    v
                    for h, v in paths[(line["panel"], "all")].items()
                    if h[int(line["depth"]) - 2] == letter
                )
                if n != int(line[col]):
                    raise ValueError("Disagrees with depth study")
    save(
        HERE / "paths.tsv",
        "panel subset path count",
        (
            (p, s, h, n)
            for (p, s), c in sorted(paths.items())
            for h, n in sorted(c.items())
        ),
    )


if __name__ == "__main__":
    main()
