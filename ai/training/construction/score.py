"""Check blind IDs against the rated outputs and report matched comparisons."""

from __future__ import annotations

from collections import defaultdict
from hashlib import sha256
from statistics import mean
from typing import NamedTuple

from ai.training.construction.run import HERE, OUT

# Ratings belong only to the corresponding blind pack.
PACKS = {
    "2": "7b9765b4e3388426b66ca7cc2e7696cdee0829e71dc22f05b67203d72e512353",
    "": "1a8a68b0924bd7e9a5a17f2b3f1e5dea03727afb8987b00e1f3a055e6623e6bb",
}


def read_ratings(suffix: str, digest: str) -> dict[str, tuple[int, int]]:
    """Guard against silently assigning judgments to different sentences."""
    pack = (OUT / f"blind{suffix}.tsv").read_bytes()
    if sha256(pack).hexdigest() != digest:
        raise ValueError("Blind pack differs from the one judged")
    ratings = {
        i: (int(a), int(b))
        for i, a, b in (
            r.split() for r in (HERE / f"ratings{suffix}.tsv").read_text().splitlines()
        )
    }
    if set(ratings) != {row.split("\t")[0] for row in pack.decode().splitlines()}:
        raise ValueError("Ratings do not cover all blind IDs")
    print(
        "Exact judge agreement",
        sum(a == b for a, b in ratings.values()),
        "of",
        len(ratings),
    )
    return ratings


class Grade(NamedTuple):
    """The two judgments, longest run fraction and construction details."""

    labels: tuple[int, int]
    run: float
    group: int
    unseen: bool


def _grades(suffix: str) -> dict[str, dict[str, Grade]]:
    ratings = read_ratings(suffix, PACKS[suffix])
    grades: dict[str, dict[str, Grade]] = defaultdict(dict)
    for line in (OUT / f"key{suffix}.tsv").read_text().splitlines():
        request, method, i, origin, n, k, _, _, detail, status = line.split("\t")
        if 4 * int(k) > 3 * int(n):
            raise ValueError("A construction broke the longest-run bound")
        group = int(detail != "0") if " " in origin else int(detail)
        grades[method][request] = Grade(
            ratings[i], int(k) / int(n), group, status == "new"
        )
    return grades


def summarize(suffix: str) -> None:
    """Show agreement and paired successes using the same requests for every rule."""
    grades = _grades(suffix)
    common = set.intersection(*(set(data) for data in grades.values()))
    accepted = {
        m: {q for q, g in data.items() if g.labels == (2, 2)}
        for m, data in grades.items()
    }
    print("Matched requests", len(common))
    print(
        "rule generated matched-complete matched2 single2 pair2 beat-mass lost-to-mass mean-run accepted/new"
    )
    for method, data in grades.items():
        yes = accepted[method]
        unseen = {q for q, g in data.items() if g.unseen}
        groups: dict[int, set[str]] = defaultdict(set)
        for q, g in data.items():
            groups[g.group].add(q)
        print(
            method,
            len(data),
            sum(min(data[q].labels) >= 1 for q in common),
            len(yes & common),
            sum(" " not in q for q in yes & common),
            sum(" " in q for q in yes & common),
            len((yes - accepted["mass"]) & common),
            len((accepted["mass"] - yes) & common),
            f"{mean(g.run for g in data.values()):.3f}",
            f"{len(yes & unseen)}/{len(unseen)}",
            *(f"{g}={len(req & yes)}/{len(req)}" for g, req in sorted(groups.items())),
        )


if __name__ == "__main__":
    for name in sorted(PACKS):
        summarize(name)
