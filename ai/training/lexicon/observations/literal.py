"""Recheck three principal results against plain fields in the original markup."""

from __future__ import annotations

from collections import defaultdict
from typing import TYPE_CHECKING

from ai.training.bridges.sets import ORDERS, read
from ai.training.corpus.entries.markup.scan import read as templates
from ai.training.lexicon.observations.derive import CORPORA, METHODS
from ai.training.lexicon.observations.labels import Labels, Marks, rows
from ai.training.lexicon.observations.passes import blocks, compare
from ai.training.lexicon.observations.tally import Tally, show
from ai.training.reciprocity.align import ordered

if TYPE_CHECKING:
    from collections.abc import Iterable

    from ai.training.corpus.entries.markup.scan import Link


def literal(fields: Iterable[Link]) -> Labels:
    """Keep explicit near-synonym fields separate from ordinary synonym fields."""
    result = Labels()
    for field in fields:
        x, y = field.head, field.target
        if x and y and x != y:
            if field.kind == "near":
                result.expanded.add(ordered(x, y))
            elif field.kind in {"synonyms", "antonyms"}:
                result.add(x, y, field.kind, 0, local=True)
            else:
                raise ValueError("Unexpected template")
    return result


def write(name: str, method: str, result: Tally, *, cases: str = "-") -> None:
    """Print the comparable columns using their original fractional credit."""
    fields = ("synonym", "mutual", "expanded", "antonym", "both")
    values = [result.value(1 + Marks._fields.index(label)) for label in fields]
    print(name, method, show(result.value(0)), *map(show, values), cases, sep="\t")


def fixed(witnesses: Labels) -> None:
    """Compare each selected assignment directly with the other two."""
    for panel in ("main", "mixed"):
        chosen, other = Tally(), Tally()
        for g in read(panel):
            if g.winner < 0:
                continue
            for j, order in enumerate(ORDERS):
                for a, b in order:
                    m = witnesses.marks(g.words[a], g.words[b])
                    if g.winner == j:
                        chosen.add(m)
                    else:
                        other.add(m, 2)
        write(panel, "chosen", chosen)
        write(panel, "other", other)


def open_choices(witnesses: Labels) -> None:
    """Count the same open proposals and their five fixed sets of replacements."""
    by_target: defaultdict[tuple[str, str], list[list[str]]] = defaultdict(list)
    for method, x, y, _, *others in rows("ranked"):
        by_target[(method, x)].append([y, *others])
    for method in METHODS:
        for key, offsets in (("chosen", [0]), ("replaced", [1, 2, 3, 4, 5])):
            result = Tally()
            targets = 0
            for (label, x), groups in by_target.items():
                if label != method:
                    continue
                for i in offsets:
                    marks = [witnesses.marks(x, items[i]) for items in groups]
                    targets += any(m.synonym for m in marks)
                    for mark in marks:
                        result.add(mark, len(marks) * len(offsets))
            write(method, key, result, cases=show(targets / len(offsets)))


def recursive(witnesses: Labels) -> None:
    """Retain the matched quotas while changing only the external witness."""
    for corpus in CORPORA:
        guard, candidates = next(blocks(corpus, witnesses))
        if guard:
            raise ValueError("Expected unguarded search")
        for mode in ("all", "strict"):
            for key, (result, _) in compare(candidates, 2, mode).items():
                write(f"{corpus}-{mode}", key, result)


if __name__ == "__main__":
    print(
        "panel\trule\tcount\tsynonym\tmutual\tincluding_near\tantonym\tboth\tany_synonym"
    )
    source = literal(templates())
    fixed(source)
    open_choices(source)
    recursive(source)
