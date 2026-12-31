"""Expose how much a few repeated roles and whole answers contribute."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from ai.training.descriptions.meaning.write.effects import observations
from ai.training.descriptions.meaning.write.score import text_table

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

    from ai.training.descriptions.meaning.lineage.history import Details
    from ai.training.descriptions.meaning.write.effects import Pair
    from ai.training.descriptions.meaning.write.score import Release, Table, Words


@dataclass
class Coverage:
    """Order exposed roles by issue count, resolving ties alphabetically."""

    top: list[Pair]
    roles: set[Pair] = field(default_factory=set)
    answers: set[Words] = field(default_factory=set)

    @classmethod
    def ranked(cls, pairs: Iterable[Pair]) -> Coverage:
        """No comparison to reference words is needed for this ordering."""
        c = Counter(pairs)
        return cls(sorted(c, key=lambda k: (-c[k], k)))

    def groups(self, key: Pair, proposed: Words) -> Iterator[str]:
        """Use the first scored occurrence of a repeated answer or role."""
        if key not in self.roles:
            self.roles.add(key)
            yield "first_role"
        if proposed not in self.answers:
            self.answers.add(proposed)
            yield "first_answer"
        if key not in self.top[:1]:
            yield "without_top"
        if key not in self.top[:10]:
            yield "without_ten"


def generated(root: Path) -> Iterator[Words]:
    """Collect whole replies for lookup in earlier short descriptions."""
    for method in (
        "answers/main",
        "answers/raw",
        "answers/fixed",
        "cross/cross",
        "cross/ordinary",
        "cross/frozen",
    ):
        file = root / (method + ".tsv")
        if not file.exists():
            continue
        with file.open(encoding="utf-8") as f:
            for line in f:
                _, cut, status, answer = line.removesuffix("\n").split("\t")
                if cut != "0":
                    raise ValueError("Expected whole replies")
                if status == "end":
                    yield tuple(answer.casefold().split())


def summarize(root: Path, ref: Release, history: Details) -> None:
    """Count article recoveries, concentrated roles and different sources of novelty."""
    summary: Table = []
    details: Table = []
    for name, raw in (("answers", "raw"), ("cross", "ordinary")):
        path = root / name
        if not path.is_dir():
            continue
        unchanged = ref.load(path / (raw + ".tsv"), "blank")
        selected = list(observations(ref, path, "blank"))
        coverage = Coverage.ranked(row.key for row in selected)
        groups: dict[str, Counter[str]] = defaultdict(Counter)
        individual: dict[Pair, Counter[str]] = defaultdict(Counter)
        for row in selected:
            i = int(row.row["page"])
            original = unchanged.get((i, 0))
            if original and original not in ref.seen:
                raise ValueError("Unseen answer under unchanged retrieval")
            c = row.scores()
            c["raw"] += int(bool(original))
            c["raw_exact"] += original == row.full
            c["raw_first"] += bool(original) and original[:1] == row.full[:1]
            c["new_answer"] += row.proposed not in ref.seen
            c["new_answer_exact"] += (
                row.full not in ref.seen and row.full == row.proposed
            )
            individual[row.key].update(c)
            for k in coverage.groups(row.key, row.proposed):
                groups[k].update(c)
            for k in history[row.key].sizes():
                groups[k].update(c)
        for label, c in sorted(groups.items()):
            summary.append(
                {
                    "group": name,
                    "scope": label,
                    **{
                        k: c[k]
                        for k in (
                            "requests",
                            "exact",
                            "same_neighbors",
                            "raw",
                            "raw_exact",
                            "next",
                            "fixed_next",
                            "raw_first",
                            "new_answer",
                            "new_answer_exact",
                            "role_at",
                            "alternative_at",
                            "changed",
                            "moves",
                            "move_hit",
                            "fixed_hit",
                        )
                    },
                }
            )
        for pair in coverage.top:
            result = individual[pair]
            details.append(
                {
                    "group": name,
                    "x": pair[0],
                    "y": pair[1],
                    "stage": history[pair].first,
                    "strict": int(history[pair].strict),
                    **{
                        k: result[k]
                        for k in (
                            "requests",
                            "exact",
                            "same_neighbors",
                            "raw_exact",
                            "role_at",
                            "moves",
                            "move_hit",
                            "fixed_hit",
                            "new_answer",
                            "new_answer_exact",
                        )
                    },
                }
            )
    text_table(root / "breadth.tsv", summary)
    text_table(root / "by_role.tsv", details)
