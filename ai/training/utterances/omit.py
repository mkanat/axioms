"""Recalculate the responses without votes from the selected training component."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.completion.index import Index
from ai.training.utterances.changes import cells, load
from ai.training.utterances.concentration import OWNERS, tally, training_groups
from ai.training.utterances.measure import absent, cases
from ai.training.utterances.observe import DATA, OUT, records
from ai.training.utterances.run import Source, spell
from ai.training.utterances.study import panel

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.utterances.measure import Row
    from ai.training.utterances.study import Trial

type Origin = tuple[int, int, int]
type VoteTable = dict[Origin, Counter[int]]
type Decision = dict[Origin, int | None]


def majority(counts: Counter[int]) -> int | None:
    """Require a repeated winner with strictly more votes than all others."""
    total = counts.total()
    for word, n in counts.items():
        if n >= 2 and 2 * n > total:
            return word
    return None


def votes(book: Index, path: Path = OUT / "pairs") -> VoteTable:
    """Retain countervotes and potential winners from every pair of aligned rows."""
    counts = Counter(cells(book, path, "after"))
    table: VoteTable = {}
    for (x, y, u, v, _), n in counts.items():
        if n >= 2:
            table[(x, y, u)] = Counter()
            table[(y, x, v)] = Counter()
    for (x, y, u, v, _), n in counts.items():
        if (x, y, u) in table:
            table[(x, y, u)][v] = n
        if (y, x, v) in table:
            table[(y, x, v)][u] = n
    return table


def exclusions(
    book: Index,
    table: VoteTable,
    groups: list[int],
    wanted: set[int],
    path: Path = OUT / "pairs",
) -> dict[int, VoteTable]:
    """Mark both directions once per component touched by a recorded row pair."""
    deficits: dict[int, VoteTable] = defaultdict(
        lambda: defaultdict[(Origin, Counter[int])](Counter)
    )
    for a, b, left, right in records(path):
        omit = {groups[a], groups[b]} & wanted
        if not omit:
            continue
        i, j = book.starts[a], book.starts[b]
        x, y = book.text[i + left], book.text[j + left]
        if x == y:
            continue
        u, v = book.text[i + right], book.text[j + right]
        for g in omit:
            if (x, y, u) in table:
                deficits[g][(x, y, u)][v] += 1
            if (y, x, v) in table:
                deficits[g][(y, x, v)][u] += 1
    return deficits


def revised(table: VoteTable, remove: VoteTable) -> Decision:
    """Reconsider every touched decision, including cells without a prior majority."""
    result: Decision = {}
    for key, taken in remove.items():
        if not taken <= table[key]:
            raise ValueError("Double-counted a vote")
        result[key] = majority(table[key] - taken)
    return result


def predict(
    book: Index, source: Source, base: Decision, patch: Decision
) -> tuple[str, str]:
    """Supply the old ending and allow any resulting change to become an origin."""
    first = last = source.old, source.new
    direct: list[int] = []
    walk: list[int] = []
    for u in source.ending:
        here = (*first, u)
        recent = (*last, u)
        v = patch.get(here, base.get(here)) or u
        w = patch.get(recent, base.get(recent)) or v
        direct.append(v)
        walk.append(w)
        if w != u:
            last = u, w
    return spell(book, tuple(direct)), spell(book, tuple(walk))


def original(book: Index, q: Trial, row: Row) -> Source:
    """Reconstitute the source from its position and the visible prefix alone."""
    n, i = int(row["row"]), int(row["at"])
    start, stop = book.starts[n : n + 2]
    prefix = book.encode(q.prompt.split())
    old = book.text[start + i]
    tail = tuple(book.text[start + len(prefix) : stop - 1])
    if old == prefix[i] or spell(book, tail) != row["copy"]:
        raise ValueError("Misidentified original")
    return Source(n, i, old, prefix[i], tail)


def changes_to(changes: Counter[str], q: Trial, row: Row, result: Row) -> None:
    """Check the identities, including reversals, of affected predictions."""
    for method in ("oneway", "walk"):
        if row[method] != result[method]:
            changes[method] += 1
            changes[method + "_was_right"] += row[method] == q.target
            changes[method + "_now_right"] += result[method] == q.target
    for key, win, other in (("gained", "walk", "oneway"), ("lost", "oneway", "walk")):
        if row[win] == q.target != row[other]:
            changes[key + "_retained"] += result[win] == q.target != result[other]


def selections(groups: list[int]) -> dict[int, list[tuple[Trial, Row]]]:
    """Group the observations by the training component to remove."""
    trials = panel("test", 4)
    batches: dict[int, list[tuple[Trial, Row]]] = defaultdict(list)
    for q, row in cases(OUT, trials, "test-4", earlier=False):
        g = groups[int(row["row"])] if row["row"] else -1
        batches[g].append((q, row))
    return batches


def main() -> None:
    """Compare every response after dropping the relevant component's votes."""
    groups = training_groups()
    book = Index(DATA / "index")
    table = votes(book)
    base = {key: majority(c) for key, c in table.items()}
    if {key: w for key, w in base.items() if w} != {
        (x, y, u): v.word for (x, y, u, _), v in load("after").items()
    }:
        raise ValueError("Unchanged decisions differ")
    batches = selections(groups)
    remove = exclusions(book, table, groups, set(batches))
    norm = Index(OUT / "normalized")
    overall: Counter[str] = Counter()
    other: Counter[str] = Counter()
    changes: Counter[str] = Counter()
    for group, batch in batches.items():
        patch = revised(table, remove.get(group, {}))
        for q, row in batch:
            result = row.copy()
            if row["row"]:
                source = original(book, q, row)
                if predict(book, source, base, {}) != (row["oneway"], row["walk"]):
                    raise ValueError("Original prediction mismatch")
                result["oneway"], result["walk"] = predict(book, source, base, patch)
            novel = absent(norm, q.target)
            tally(overall, q, result, novel=novel)
            if q.owner not in OWNERS:
                tally(other, q, result, novel=novel)
            changes_to(changes, q, row, result)
    print("All", dict(overall))
    print("Other owners", dict(other))
    print("Changed vs original", dict(changes))


if __name__ == "__main__":
    main()
