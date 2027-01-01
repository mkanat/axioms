"""Compare support from two to five simultaneous positions in held relationships."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import astuple, dataclass
from hashlib import sha256
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.voynich.construct.conditional.corpus import keys, load, rows
from ai.training.voynich.construct.score import save

from .matrix import DEPTHS, MASKS, Matrix, Work, decisions, inspect

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.voynich.construct.score import Values

    from .matrix import Counts, Row, Site

type Pair = tuple[str, str]
type Matches = dict[Pair, list[Row]]
type Index = dict[str, list[Site]]
type Comparison = tuple[str, str, int, int]

OUT = Path(__file__).parent
GROUPS = ("all", "partial", "same", "four")


@dataclass(slots=True)
class Coverage:
    """Account for each distinct held relationship."""

    windows: int = 0
    distinct: int = 0
    unknown: int = 0
    unpaired: int = 0
    both: int = 0
    eligible: int = 0


@dataclass(slots=True)
class Changes:
    """Compare the same questions at two depths."""

    right: int = 0
    wrong: int = 0
    abstain: int = 0
    new_right: int = 0
    new_wrong: int = 0
    gains: int = 0
    losses: int = 0

    def record(self, before: int, after: int) -> None:
        """Positive means preferred the held relationship."""
        self.right += after > 0
        self.wrong += after < 0
        self.abstain += after == 0
        self.new_right += before == 0 and after > 0
        self.new_wrong += before == 0 and after < 0
        self.gains += before < 0 and after > 0
        self.losses += before > 0 and after < 0


def index(training: list[Row]) -> Index:
    """Collect sites for building one matrix at a time."""
    sites: Index = defaultdict(list)
    for row in training:
        for i, mass in enumerate(row):
            sites[mass].append((row, i))
    return sites


def match(sites: Index) -> dict[str, str]:
    """Pair adjacent Masses by training count, before seeing held relationships."""
    ordered = sorted(sites, key=lambda w: (-len(sites[w]), sha256(w.encode()).digest()))
    rivals = {}
    i = 0
    while i + 1 < len(ordered):
        a, b = ordered[i : i + 2]
        if len(sites[a]) <= 2 * len(sites[b]):
            rivals[a], rivals[b] = b, a
            i += 1
        i += 1
    return rivals


def questions(sites: Index, held: list[Row]) -> tuple[Coverage, Matches]:
    """Deduplicate first, then exclude ambiguous answers and missing candidates."""
    rivals = match(sites)
    coverage = Coverage()
    known = set()
    for row in held:
        for i in range(2, len(row) - 2):
            coverage.windows += 1
            known.add((row[i], row[i - 2 : i] + row[i + 1 : i + 3]))
    coverage.distinct = len(known)
    matches: Matches = defaultdict(list)
    for answer, origins in sorted(known):
        if answer not in sites:
            coverage.unknown += 1
        elif answer not in rivals:
            coverage.unpaired += 1
        elif (rivals[answer], origins) in known:
            coverage.both += 1
        else:
            matches[(answer, rivals[answer])].append(origins)
            coverage.eligible += 1
    return coverage, matches


def groups(a: Counts, b: Counts) -> Iterator[str]:
    """Subsets overlap. None changes between compared depths."""
    yield "all"
    if not a[-1] and not b[-1]:
        yield "partial"
    first = {m for m in MASKS[2] if a[m]}
    second = {m for m in MASKS[2] if b[m]}
    if first == second and len(first) >= 2:
        yield "same"
        if len(first) == 4:
            yield "four"


def comparisons() -> dict[Comparison, Changes]:
    """Compare each depth to the preceding depth and also directly to pairs."""
    return {
        (group, mode, baseline, d): Changes()
        for group in GROUPS
        for mode in ("support", "count")
        for d in DEPTHS
        for baseline in ([d - 1] if d <= 3 else [d - 1, 2])
    }


def record(results: dict[Comparison, Changes], a: Counts, b: Counts) -> None:
    """Evaluate both tie rules against the same stored evidence."""
    for mode in ("support", "count"):
        choices = [0, *decisions(a, b, use_counts=mode == "count")]
        for group in groups(a, b):
            for d in DEPTHS:
                results[(group, mode, d - 1, d)].record(choices[d - 2], choices[d - 1])
                if d > 3:
                    results[(group, mode, 2, d)].record(choices[1], choices[d - 1])


def evaluate(sample: str, panel: str) -> tuple[Values, list[Values], list[Values]]:
    """Build only the pair matrices needed for this fold, reusing both directions."""
    train, held = load(sample, panel)
    training = rows(train)
    sites = index(training)
    coverage, matches = questions(sites, rows(held))
    work = {d: Work() for d in DEPTHS}
    results = comparisons()
    storage = run(training, sites, matches, work, results)
    inventory = (
        sample,
        panel,
        sum(map(len, training)),
        len(sites),
        *storage,
        *astuple(coverage),
    )
    costs: list[Values] = [
        (sample, panel, d, *astuple(cost)) for d, cost in work.items()
    ]
    scores: list[Values] = [
        (sample, panel, *k, *astuple(v)) for k, v in results.items()
    ]
    return inventory, costs, scores


def run(
    training: list[Row],
    sites: Index,
    matches: Matches,
    work: dict[int, Work],
    results: dict[Comparison, Changes],
) -> tuple[int, int, int, int]:
    """Evaluate held relationships and return index sizes and oracle check count."""
    cells = postings = checked = 0
    pairs = sorted({(min(x, y), max(x, y)) for x, y in matches})
    for x, y in pairs:
        matrices = {w: Matrix(sites[w]) for w in (x, y)}
        for matrix in matrices.values():
            cells += len(matrix.cells)
            postings += sum(map(len, matrix.cells.values()))
        for a, b in ((x, y), (y, x)):
            for origins in matches.get((a, b), []):
                first = matrices[a].counts(origins, work)
                second = matrices[b].counts(origins, work)
                if checked < 4:
                    if first != inspect(training, a, origins) or second != inspect(
                        training, b, origins
                    ):
                        raise ValueError("Oracle disagreement")
                    checked += 1
                record(results, first, second)
                for depth in DEPTHS:
                    work[depth].projections(depth, first, second)
    return len(pairs), cells, postings, checked


def main() -> None:
    """Save only aggregate results, with one identifier per held panel."""
    inventories: list[Values] = []
    costs: list[Values] = []
    scores: list[Values] = []
    for sample, panel in keys():
        print(sample, panel, flush=True)
        inventory, cost, score = evaluate(sample, panel)
        inventories.append(inventory)
        costs.extend(cost)
        scores.extend(score)
    save(
        OUT / "inventory.tsv",
        "sample panel tokens types pairs cells postings checked windows distinct unknown unpaired both eligible",
        inventories,
    )
    save(
        OUT / "work.tsv",
        "sample panel depth probes smaller hits witnesses held_hits held_missing rival_missing",
        costs,
    )
    save(
        OUT / "scores.tsv",
        "sample panel group mode baseline depth right wrong abstain new_right new_wrong gains losses",
        scores,
    )


if __name__ == "__main__":
    main()
