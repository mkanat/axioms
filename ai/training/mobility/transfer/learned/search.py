"""Select new triples with and without the two-sided positional check."""

from __future__ import annotations

from collections import Counter
from itertools import combinations
from typing import TYPE_CHECKING, NamedTuple

from ai.training.mobility.transfer.compose.books.generate import (
    Row,
    eligible,
    evidence,
    fingerprint,
    mapping,
)
from ai.training.mobility.transfer.compose.run import Case
from ai.training.mobility.transfer.single.books import BOOKS
from ai.training.mobility.transfer.single.encode import digest

from .place import choices, packet, read_train, titles
from .score import export
from .triples import passes

if TYPE_CHECKING:
    from collections.abc import Iterator

    from .place import Sides


class Training(NamedTuple):
    """Keep the frozen choices and the two observed positional indexes."""

    fixed: dict[str, str]
    ids: dict[str, int]
    pairs: list[list[int]]
    exposure: Sides


class Opportunity(NamedTuple):
    """A previously unseen triple of replacements at their specified offsets."""

    row: Row
    admitted: bool
    original: str
    changed: str


def candidates(
    doc: str,
    j: int,
    t: list[str],
    training: Training,
) -> Iterator[Opportunity]:
    """Enumerate all triples to find the best with and without the check."""
    fixed, ids, pairs, exposure = training
    replacements = {i: ids[fixed[w]] for i, w in enumerate(t) if w in fixed}
    for h, i, k in combinations(replacements, 3):
        if i - h > 1 and k - i > 1:
            continue
        x, y, z = replacements[h], replacements[i], replacements[k]
        if len({x, y, z}) < 3:
            continue
        if (
            pairs[x][y] & (1 << (i - h))
            or pairs[x][z] & (1 << (k - h))
            or pairs[y][z] & (1 << (k - i))
        ):
            continue
        missing = tuple(
            not (pairs[a][b] or pairs[b][a]) for a, b in ((x, y), (x, z), (y, z))
        )
        flags = sum(1 << m for m, v in enumerate(missing) if v)
        row = Row(doc, j, h, i, k, flags)
        changed = t.copy()
        for index in (h, i, k):
            changed[index] = fixed[t[index]]
        example = Case("search", j, doc, (h, i, k), t, changed, (True,) * 3, missing)
        ok = passes(example, 7, exposure, result=False) and passes(
            example, 7, exposure, result=True
        )
        yield Opportunity(row, ok, " ".join(t), " ".join(changed))


def choose(
    rows: list[Opportunity], seen: Counter[bytes]
) -> list[tuple[str, Opportunity]]:
    """Remove repeated sources and retain one question per book and procedure."""
    unique = sorted(
        (x for x in rows if seen[fingerprint(x.original.split())] == 1),
        key=lambda x: x.row.rank(),
    )
    if not unique:
        return []
    result = [("first", unique[0])]
    result.extend(("search", x) for x in unique if x.admitted)
    return result[:2]


def main() -> None:
    """Use a fresh slice after all the single and previous composition panels."""
    fixed = mapping()
    ids = {w: i for i, w in enumerate(fixed)}
    pairs, train = evidence(ids)
    _, views = read_train({k: choices(k) for k in (1, 10, 100)})
    training = Training(fixed, ids, pairs, views[100])
    data = {}
    seen: Counter[bytes] = Counter()
    counts: Counter[str] = Counter()
    for doc in titles(7000, 11000):
        counts["books"] += 1
        rows = []
        for j, line in enumerate(
            (BOOKS / "parts" / doc).read_text(encoding="utf-8").splitlines()
        ):
            t = line.split()
            counts["all_rows"] += 1
            if not eligible(t):
                continue
            counts["eligible_rows"] += 1
            key = fingerprint(t)
            seen[key] += 1
            if key in train:
                continue
            rows.extend(candidates(doc, j, t, training))
        data[doc] = rows
    counts["unique_rows"] = sum(v == 1 and k not in train for k, v in seen.items())
    write(data, seen, counts)


def write(
    data: dict[str, list[Opportunity]], seen: Counter[bytes], counts: Counter[str]
) -> None:
    """Publish source coordinates and blinded packets separately."""
    out: list[list[str | int | float]] = []
    shown = {}
    controls = {}
    for rows in data.values():
        for item in rows:
            if seen[fingerprint(item.original.split())] == 1:
                counts["triples"] += 1
                counts["admissible"] += int(item.admitted)
        for method, op in choose(rows, seen):
            r = op.row
            counts[method] += 1
            key = digest(op.changed)[:20]
            if shown.setdefault(key, op.changed) != op.changed:
                raise ValueError(key)
            controls[digest(op.original)[:20]] = op.original
            out.append(
                [method, r.doc, r.line, r.i, r.j, r.k, r.apart, int(op.admitted), key]
            )
    print(counts, flush=True)
    export("search-coverage", "key n", [[k, v] for k, v in counts.items()])
    export("search", "group doc row i j k apart admitted id", out)
    packet(shown, controls, stage="search", n=120)


if __name__ == "__main__":
    main()
