"""Recheck the primary label calculation and the independent summary identities."""

from __future__ import annotations

from collections import defaultdict
from itertools import product
from statistics import mean
from typing import TYPE_CHECKING

from ai.training.corpus.entries.lookup import connect
from ai.training.lexicon.opposites.screen import OUT

if TYPE_CHECKING:
    from collections.abc import Iterator


def labels() -> Iterator[tuple[str, str, int]]:
    """Resolve both spellings and both kinds together in the evaluation database."""
    sql = """
    SELECT min(e.head,r.target), max(e.head,r.target),
           count(distinct r.kind), max(r.sense), min(r.kind)
    FROM entries AS e JOIN relations AS r ON e.id=r.entry
    WHERE e.source='' AND r.source='' AND r.kind IN ('antonyms','synonyms')
          AND r.target<>e.head AND r.target<>''
    GROUP BY 1,2
    """
    with connect() as db:
        for x, y, n, sense, kind in db.execute(sql):
            if n == 1 and sense >= 0:
                yield x, y, int(kind == "synonyms")


def compare() -> None:
    """Check the macro calculation without the normal inventory or scorer."""
    kinds = {(x, y): i for x, y, i in labels()}
    choices: dict[str, tuple[list[int], list[int]]] = defaultdict(lambda: ([], []))
    links = [0, 0]
    with (OUT / "evidence").open() as f:
        j = next(f).split().index("joint_books")
        for line in f:
            fields = line.split()
            x, y = fields[1:3]
            if (x, y) in kinds:
                i = kinds[(x, y)]
                links[i] += 1
                for anchor in (x, y):
                    choices[anchor][i].append(int(fields[j]))
    values = []
    heads = []
    for a, s in choices.values():
        if a and s:
            votes = [
                1 if left > right else 0 if left < right else 0.5
                for left, right in product(a, s)
            ]
            heads.append(mean(votes))
            values.extend(votes)
    scores = [
        len(heads),
        len(values),
        values.count(1),
        values.count(0.5),
        f"{mean(heads) * 100:.4f}",
    ]
    with (OUT / "lexical.txt").open() as f:
        main = next(row for row in f if row.startswith("all joint ")).split()
    if main[2:7] != list(map(str, scores)):
        raise ValueError("Direct link or score mismatch")
    print("local links", *links)
    print("heads comparisons wins ties macro", *scores)


def writing() -> None:
    """Compare arithmetic, retained coverage, and unchanged control counts."""
    count = 0
    for path in ("articles", "speech", "unseen"):
        panels: dict[tuple[str, ...], tuple[int, int, int]] = {}
        with (OUT / (path + ".txt")).open() as f:
            names = next(f).split()
            for line in f:
                row = dict(zip(names, line.split(), strict=True))
                group = tuple(row[k] for k in names[: names.index("method")])
                n = int(row["total"] if "total" in row else row["n"])
                hits = int(row["hits"])
                first = hits + int(row["losses"]) - int(row["gains"])
                suffix = (
                    hits
                    + int(row.get("vs_suffix_minus", 0))
                    - int(row.get("vs_suffix_plus", 0))
                    if path == "unseen"
                    else 0
                )
                if panels.setdefault(group, (n, first, suffix)) != (n, first, suffix):
                    raise ValueError("Different exposure or control")
                count += 1
    print("writing rows", count)


def extensions() -> None:
    """Verify equality of the majority and interval actions on every issued prompt."""
    total = changed = 0
    with (OUT / "choices").open() as f:
        labels = next(f).split()
        majority = labels.index("majority")
        expand = labels.index("expand")
        jump = labels.index("extension")
        for line in f:
            row = line.split()
            if row[majority] != row[expand]:
                raise ValueError("Distinct forecasts")
            total += 1
            changed += int(row[jump])
    print("majority and expansion agree", total, "licensed", changed)


if __name__ == "__main__":
    compare()
    writing()
    extensions()
