"""Test new joint positions in books, keeping transfer offers separate from proofs."""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import chain
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.reciprocity.align import Matrix, neighbors, ordered

from .proofs import graph, index, partial, separate, sides, walks, windows

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.reciprocity.align import Pair

    from .proofs import Triple

ROOT = Path("tmp/symbols")
BROWN = ROOT / "brown"


class Scores(NamedTuple):
    """Training-only evidence for a proposed substitution."""

    fixed: int
    rows: int
    common: int
    walks: int
    later: int
    unique: int
    separate: int


type Candidates = dict[Pair, Scores]
type Group = list[tuple[Triple, Scores]]
type Report = dict[str, object]


def learn(m: Matrix) -> tuple[Candidates, Report]:
    """Compare walk counts, direct witnesses and concrete cross-document supports."""
    with (BROWN / "train.ids").open() as ids, (BROWN / "train.txt").open() as lines:
        positions = index(zip(ids, lines, strict=True), m)
    shared, edges = graph(m)
    layers = walks(shared, edges)
    proofs, cross = separate(shared, edges, positions)
    unique = Counter(
        {
            key: sum(src in layers[-1] for src, _, _ in incoming)
            for key, incoming in edges.items()
        }
    )
    report: Report = {
        "nodes": len(shared),
        "edges": sum(map(len, edges.values())),
        "walks": [layer.total() for layer in layers],
        "links": [len(layer) for layer in layers],
        "unique": unique.total(),
        "separate": cross.total(),
        "separate_depth": dict(
            sorted(Counter(len(p) // 4 for p in proofs.values()).items())
        ),
    }
    del edges, proofs
    indices = sides(positions)
    scores = {
        key: Scores(
            *partial(indices, key, frames[0]),
            sum(m.common(*key)),
            layers[-3][key],
            layers[-1][key],
            unique[key],
            cross[key],
        )
        for key, frames in shared.items()
        if len(frames) == 1
    }
    report["single_frame"] = [
        len(scores),
        sum(bool(s.unique) for s in scores.values()),
        sum(bool(s.separate) for s in scores.values()),
    ]
    return scores, report


def groups(m: Matrix, scores: Candidates, report: Report) -> Iterator[Group]:
    """Match on the offer and exposure in Brown without consulting book data."""
    offers: set[Triple] = set()
    for split in "dev", "test":
        with (BROWN / f"{split}.txt").open() as lines:
            offers.update(chain.from_iterable(map(windows, lines)))
    links = neighbors(scores)
    report["offers"] = len(offers)
    eligible = 0
    for a, y, b in sorted(offers):
        if y not in links:
            continue
        left, right = m.after[a], m.before[b]
        blocked = m.frames.get((a, b), Counter[str]())
        bands: defaultdict[tuple[int, int, int], Group] = defaultdict(list)
        for x in links[y]:
            if x not in left and x not in right:
                continue
            if x in blocked or (a, x, b) in offers:
                continue
            band = (m.uses[x].bit_length(), left[x].bit_length(), right[x].bit_length())
            bands[band].append(((a, x, b), scores[ordered(x, y)]))
            eligible += 1
        for group in bands.values():
            if len(group) > 1:
                yield group
    report["eligible"] = eligible


def check(targets: set[Triple]) -> tuple[Counter[Triple], int]:
    """Count each PG-19 book containing a target once."""
    counts: Counter[Triple] = Counter()
    folder = ROOT / "pg19"
    total = 0
    with (folder / "train.ids").open() as ids, (folder / "train.txt").open() as lines:
        last = ""
        books = 0
        seen: set[Triple] = set()
        for doc, line in zip(ids, lines, strict=True):
            if doc != last:
                counts.update(seen)
                seen.clear()
                books += 1
                if books > 1218:
                    break
                last = doc
            total += len(line.split())
            seen.update(t for t in windows(line) if t in targets)
        else:
            raise ValueError("Need more than 1218 books")
    return counts, total


def rank(group: Group) -> dict[str, Triple]:
    """Pick one per method, using the same reproducible tie order."""
    options = sorted(
        group, key=lambda item: sha256(" ".join(item[0]).encode()).digest()
    )
    result = {"hash": options[0][0]}
    for i, name in enumerate(Scores._fields):
        result[name] = max(options, key=lambda item, i=i: item[1][i])[0]
        if i >= 3:
            result["fixed_" + name] = max(
                options, key=lambda item, i=i: (item[1].fixed, item[1][i])
            )[0]
    return result


class Panel:
    """Accumulate paired differences against the same fixed-origin control."""

    def __init__(self) -> None:
        """Begin with no transfers."""
        self.results: defaultdict[str, Counter[str]] = defaultdict(Counter)
        self.outputs: defaultdict[str, set[Triple]] = defaultdict(set)
        self.n = 0
        self.options = 0
        self.supported = 0
        self.linked = 0

    def add(self, group: Group, counts: Counter[Triple]) -> None:
        """Count hits and changes at one and two books."""
        self.n += 1
        self.options += len(group)
        self.supported += sum(s.separate > 0 for _, s in group)
        self.linked += sum(s.unique > 0 for _, s in group)
        selected = rank(group)
        reference = selected["fixed"]
        for method, target in selected.items():
            row = self.results[method]
            self.outputs[method].add(target)
            row["different"] += target != reference
            row["one"] += counts[target] >= 1
            row["two"] += counts[target] >= 2
            row["wins"] += counts[target] >= 2 > counts[reference]
            row["losses"] += counts[target] < 2 <= counts[reference]
        self.results["later"]["changed_from_walks"] += (
            selected["walks"] != selected["later"]
        )

    def report(self, counts: Counter[Triple]) -> Report:
        """Include counts for deduplicated predictions."""
        for method, targets in self.outputs.items():
            self.results[method].update(
                outputs=len(targets), confirmed=sum(counts[t] >= 2 for t in targets)
            )
        return {
            "groups": self.n,
            "choices": self.options,
            "linked": self.linked,
            "separate": self.supported,
            "methods": self.results,
        }


def run() -> Report:
    """Freeze candidate opportunities before reading confirmation data."""
    with (BROWN / "train.txt").open() as lines:
        m = Matrix(lines)
    scores, report = learn(m)
    # Recreate matched groups after confirmation to avoid retaining all choices.
    targets = {t for group in groups(m, scores, report) for t, _ in group}
    report["targets"] = len(targets)
    counts, total = check(targets)
    del targets
    report["tokens"] = total
    report["confirmed"] = sum(v >= 2 for v in counts.values())
    overall, covered, exact = Panel(), Panel(), Panel()
    for group in groups(m, scores, report):
        overall.add(group, counts)
        if any(s.separate for _, s in group):
            covered.add(group, counts)
        subsets: defaultdict[int, Group] = defaultdict(list)
        for target, s in group:
            subsets[s.fixed].append((target, s))
        for sub in subsets.values():
            if len(sub) > 1:
                exact.add(sub, counts)
    for name, panel in [("all", overall), ("covered", covered), ("exact", exact)]:
        report[name] = panel.report(counts)
    return report


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
