"""Test learning from independently recovered subjects."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING

from ai.training.simple.mobility.corroborate import spelling
from ai.training.simple.mobility.positions import entries
from ai.training.simple.mobility.train import HOME, OUT, assignments

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.simple.mobility.corroborate import Key
    from ai.training.simple.mobility.positions import Entry

ORDER = (
    ("mutual", "matched"),
    ("strict", "matched-strict"),
    ("hidden", "matched-hidden"),
    ("wrong", "matched"),
)


def supports(mapping: list[int], vocabulary: list[Entry], path: Path) -> Counter[Key]:
    """Use only observations available when each proposal first met publication."""
    lexicon = {spelling(e): e for e in vocabulary}
    verified: Counter[Key] = Counter()
    all_seen: Counter[Key] = Counter()
    with path.open(encoding="utf-8") as f:
        for raw in f:
            x, y, i, _, _, stage = raw.rstrip("\n").split("\t")
            key = x, y
            row = int(i)
            if mapping[row] < 0:
                raise ValueError("A rejected placement contributed to discovery")
            if int(stage) <= lexicon[key].round:
                verified[key] += mapping[row] == row
                all_seen[key] += 1
    if any(all_seen[key] != e.support for key, e in lexicon.items()):
        raise ValueError("Publication support differs")
    return verified


def main() -> None:
    """Compare discoveries on identical ordinary rows, and their actual witnesses."""
    reference = {spelling(e) for e in entries(OUT / "exchanges.tsv")}
    with (OUT / "recovery.tsv").open("w", encoding="utf-8") as f:
        print(
            "mapping",
            "scope",
            "matched_pages",
            "correct_pages",
            "published",
            "under_true_mapping",
            "overlap",
            "in_primary",
            "witnesses",
            "correct_witnesses",
            "none_correct",
            "below_three",
            "all_correct",
            sep="\t",
            file=f,
        )
        for method, control in ORDER:
            mapping = assignments(HOME, method)
            correct = sum(i == j for i, j in enumerate(mapping))
            known = sum(x >= 0 for x in mapping)
            selected = entries(OUT / method / "exchanges.tsv")
            verified = supports(mapping, selected, OUT / method / "witnesses.tsv")
            compared = entries(OUT / control / "exchanges.tsv")
            for r in (0, 1, 2, 3):
                links = [e for e in selected if r in {0, e.round}]
                keys = {spelling(e) for e in links}
                matched = {spelling(e) for e in compared if r in {0, e.round}}
                print(
                    method,
                    r or "all",
                    known,
                    correct,
                    len(keys),
                    len(matched),
                    len(keys & matched),
                    len(keys & reference),
                    sum(e.support for e in links),
                    sum(verified[k] for k in keys),
                    sum(verified[k] == 0 for k in keys),
                    sum(verified[k] < 3 for k in keys),
                    sum(verified[spelling(e)] == e.support for e in links),
                    sep="\t",
                    file=f,
                )


if __name__ == "__main__":
    main()
