"""Determine possible and mandatory literal replies from a displacement matrix."""

from __future__ import annotations

import csv
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations, product
from typing import NamedTuple

from ai.training.prose.paths.matrix.closure import least, width

type Words = frozenset[str]
type Cell = tuple[str, str, int]
type Matrix = frozenset[Cell]

BINARY = tuple("".join(t) for n in (1, 2, 3) for t in product("ab", repeat=n))
END = "$"
START = "^"


class Markers(NamedTuple):
    """Mark the training rows only when constructing M."""

    name: str
    left: str
    right: str


MODES = (
    Markers("real", "", ""),
    Markers("end", "", END),
    Markers("both", START, END),
)


class Options(NamedTuple):
    """Union and intersection over all collections giving a specified M."""

    some: Words
    all: Words


type Widths = dict[int, Options]


def cells(row: str, markers: Markers) -> Matrix:
    """Treat a pair at opposite signed distances as one observation."""
    s = markers.left + row + markers.right
    return frozenset(
        (s[j], s[i], j - i) for i in range(len(s)) for j in range(i, len(s))
    )


def candidates(row: str, ending: str) -> Words:
    """All nonempty replies from occurrences of a fixed ending through End."""
    words = row + END
    return frozenset(
        words[p:stop]
        for p in range(len(ending), len(words))
        if words[p - len(ending) : p] == ending
        for stop in range(p + 1, len(words) + 1)
    )


@dataclass
class Problem:
    """All admissible rows and a set of candidate witnesses for each cell."""

    rows: Words
    witnesses: set[Words]

    @classmethod
    def construct(cls, observed: Matrix, library: dict[str, Matrix]) -> Problem:
        """Keep exactly rows whose displacements the supplied M admits."""
        rows = frozenset(s for s, m in library.items() if m <= observed)
        groups = {frozenset(s for s in rows if c in library[s]) for c in observed}
        return cls(rows, groups)

    def solve(self, q: str) -> Widths:
        """Derive all positive alignment widths and their response constraints."""
        result: Widths = {}
        for w in range(1, len(q) + 1):
            replies = {
                s: candidates(s, q[-w:])
                for s in self.rows
                if w == len(q) or q[-1 - w :] not in s
            }
            allowed = frozenset(replies)
            groups = {g & allowed for g in self.witnesses}
            groups.add(frozenset(s for s in replies if replies[s]))
            if not all(groups):
                continue
            some = frozenset().union(*replies.values())
            required = frozenset().union(
                *(frozenset.intersection(*(replies[s] for s in g)) for g in groups)
            )
            result[w] = Options(some, required)
        return result


def direct(rows: Words, q: str) -> tuple[int, Words]:
    """Independently read backwards from each physical site of one collection."""
    best = 0
    answers: set[str] = set()
    for s in rows:
        for p in range(1, len(s) + 1):
            w = 0
            while w < min(p, len(q)) and s[p - 1 - w] == q[-1 - w]:
                w += 1
            if not w or w < best:
                continue
            if w > best:
                best = w
                answers.clear()
            rest = s[p:] + END
            answers.update(rest[:h] for h in range(1, len(rest) + 1))
    return best, frozenset(answers)


def observe(collections: list[Words], q: str) -> Widths:
    """Measure the actual outcomes for every collection grouped by matrix."""
    groups: dict[int, list[Words]] = defaultdict(list)
    for rows in collections:
        w, paths = direct(rows, q)
        if w:
            groups[w].append(paths)
    if sum(map(len, groups.values())) not in {0, len(collections)}:
        raise ValueError("Silence has to be identifiable from M")
    return {
        k: Options(frozenset.union(*g), frozenset.intersection(*g))
        for k, g in groups.items()
    }


def minimum(cells: Matrix, rows: Words, q: str) -> int:
    """Take one shortest physical witness per offset and minimize its match."""
    cost = {
        s: max((i for i in range(1, len(q) + 1) if q[-i:] in s), default=0)
        for s in rows
    }
    return max(
        min(
            cost[s] for s in rows if len(s) == d + 1 and s[0] == left and s[-1] == right
        )
        for right, left, d in cells
    )


def verify_interval(system: Problem, q: str, possible: Widths, m: Matrix) -> None:
    """When only real offsets are given, even the possible widths form intervals."""
    first = minimum(m, system.rows, q)
    if first != min(possible, default=0):
        raise ValueError("Shortest witness lower bound differs")
    if not first:
        return
    words = set(system.rows)
    if set(possible) != set(range(first, width(q, words) + 1)):
        raise ValueError("Opening widths have a gap")
    for r in BINARY:
        top = width(q + r, words) - len(r)
        low = least(tuple(q), tuple(r), first, top)
        actual = {w for w, choices in possible.items() if r in choices.some}
        if actual != set(range(low, top + 1)):
            raise ValueError("Reply widths differ from the predicted interval")


def properties(options: Widths) -> dict[str, int]:
    """Check all widths together, with End as one possible next choice."""
    if not options:
        return {"silent": 1}
    available = frozenset.union(*(item.some for item in options.values()))
    required = frozenset.intersection(*(item.all for item in options.values()))
    next_some = {x for x in available if len(x) == 1}
    next_all = {x for x in required if len(x) == 1}
    real = next_some - {END}
    complete = {x for x in available if x.endswith(END)}
    if not next_some or not complete:
        raise ValueError("Every positive opening has a complete path")
    return {
        "width_varies": len(options) > 1,
        "same_choices": next_some == next_all,
        "no_common": not next_all,
        "only_end": next_some == {END},
        "only_real": len(next_some) == 1 and END not in next_some,
        "real_agree": len(real) == 1 and real <= next_all,
        "same_finish_real": len(complete) == 1 and END not in complete,
    }


def classes(markers: Markers) -> dict[Matrix, list[Words]]:
    """Group all nonempty subsets using full signed observations in both directions."""
    groups: dict[Matrix, list[Words]] = defaultdict(list)
    for n in range(1, len(BINARY) + 1):
        for rows in combinations(BINARY, n):
            observed = frozenset(
                (a, b, i - j)
                for s in rows
                for i, a in enumerate(markers.left + s + markers.right)
                for j, b in enumerate(markers.left + s + markers.right)
            )
            groups[observed].append(frozenset(rows))
    return groups


def compare(markers: Markers) -> tuple[Counter[str], Counter[str]]:
    """Solve once per matrix and compare with every underlying collection."""
    library = {s: cells(s, markers) for s in BINARY}
    summary: Counter[str] = Counter()
    weighted: Counter[str] = Counter()
    for full, collections in classes(markers).items():
        m = frozenset(c for c in full if c[2] >= 0)
        problem = Problem.construct(m, library)
        if problem.rows != frozenset.union(*collections):
            raise ValueError("Compatible collection differs")
        summary["groups"] += 1
        weighted["groups"] += len(collections)
        for q in BINARY:
            answers = problem.solve(q)
            direct_answers = observe(collections, q)
            if answers != direct_answers:
                raise ValueError(f"Different replies after {q}")
            if markers.name == "real":
                verify_interval(problem, q, answers, m)
            row = {"questions": 1, **properties(answers)}
            summary.update(row)
            weighted.update({k: v * len(collections) for k, v in row.items()})
    if weighted["groups"] != 2 ** len(BINARY) - 1:
        raise ValueError("Missing collections")
    return summary, weighted


def examples() -> None:
    """Recreate a forced placement and the ambiguity introduced by a new width."""
    for markers in MODES:
        library = {s: cells(s, markers) for s in BINARY}
        problem = Problem.construct(library["aab"], library)
        choices = problem.solve("aa")
        if (
            list(choices) != [2]
            or choices[2].all != {"b", "b$"}
            or (END in choices[2].some) != (markers.name == "real")
        ):
            raise ValueError("Unexpected alternative")
        if markers.name != "real":
            group = library["ab"] | library["abb"]
            prefixes = Problem.construct(group, library).solve("a")
            if prefixes[1].some != {"b", "b$", "bb", "bb$"}:
                raise ValueError("Unexpected complete placement")
        if markers.name == "real":
            group = library["aa"] | library["aba"] | library["aab"]
            example = Problem.construct(group, library).solve("aaa")
            if "b" not in example[2].some or example[3].some != {END}:
                raise ValueError("Opening width effect lost")


def main() -> None:
    """Print two counts, equal weight per observed matrix and per collection."""
    examples()
    labels = [
        "groups",
        "questions",
        "silent",
        "width_varies",
        "same_choices",
        "no_common",
        "only_end",
        "only_real",
        "real_agree",
        "same_finish_real",
    ]
    table = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
    table.writerow(("markers", "unit", *labels))
    for markers in MODES:
        for unit, counts in zip(
            ("matrix", "collection"), compare(markers), strict=True
        ):
            table.writerow((markers.name, unit, *(counts[k] for k in labels)))


if __name__ == "__main__":
    main()
