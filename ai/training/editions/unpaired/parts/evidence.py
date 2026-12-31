"""Check the proposed alignments and emit matched controls after discovery."""

from __future__ import annotations

from collections import Counter
from csv import DictWriter
from typing import TYPE_CHECKING

from ai.training.editions.unpaired import cohort, controls
from ai.training.editions.unpaired.align.run import CORE
from ai.training.editions.unpaired.parts.design import CASES, OUT, trials

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.corpus.editions.lookup import Ref
    from ai.training.editions.unpaired.align.run import Pair
    from ai.training.editions.unpaired.cohort import Words
    from ai.training.editions.unpaired.parts.design import Case, Side


def conditions(case: Case) -> tuple[str, ...]:
    """Use controls for errors alone when no correct pairing is possible."""
    common = (*CORE, "shuffle", "thin_first", "thin")
    if case.quarters:
        return (*common, "verified", "shuffle_errors", "oracle")
    return (*common, "remote", "remote_shuffle")


def read_ids(folder: Path, name: str) -> list[Pair]:
    """Read discovery's own index pairs in independent text order."""
    return controls.load(folder / "aligned" / f"{name}.ids")


def exact(left: Side, right: Side) -> list[Pair]:
    """Reveal all possible same-address pairs as a positive control."""
    lookup = {r: j for j, r in enumerate(right.refs)}
    return [(i, lookup[r]) for i, r in enumerate(left.refs) if r in lookup]


def unique(side: Side) -> set[int]:
    """Exclude positions whose alphabetic projection ties another row."""
    projected = [tuple(w for w in line if w.isalpha()) for line in side.words]
    counts = Counter(projected)
    return {i for i, x in enumerate(projected) if counts[x] == 1}


def check(rows: list[Pair], a: set[int], b: set[int]) -> None:
    """Verify reciprocity's uniqueness consequences, including projected twins."""
    xs, ys = {i for i, _ in rows}, {j for _, j in rows}
    if not (len(rows) == len(xs) == len(ys) and xs <= a and ys <= b):
        raise ValueError("Repeated selection, out of range, or ambiguous wording")


def runs(x: Words, width: int) -> set[Words]:
    """Find consecutive alphabetic words after removing other tokens."""
    words = tuple(w for w in x if w.isalpha())
    return {words[i : i + width] for i in range(len(words) - width + 1)}


def remote(x: Ref, y: Ref, complete: dict[Ref, cohort.Pair]) -> bool:
    """Screen even the unavailable versions for a repeated phrase across addresses."""
    if x.book == y.book:
        return False
    a, b = (runs(s, 4) for s in complete[x])
    c, d = (runs(s, 4) for s in complete[y])
    return all((a, b, c, d)) and (a | b).isdisjoint(c | d)


def audit(
    left: Side,
    right: Side,
    all_pairs: set[cohort.Pair],
    chosen: list[Pair],
    previous: list[Pair],
) -> dict[str, int]:
    """Locate wrong pairs and distinguish other kinds of shared material."""
    common = set(left.refs) & set(right.refs)
    correct = {i for i, j in chosen if left.refs[i] == right.refs[j]}
    before = {i for i, j in previous if left.refs[i] == right.refs[j]}
    errors = [0, 0, 0]
    same_book = same_chapter = adjacent = identical_pair = eight = 0
    for i, j in chosen:
        x, y = left.refs[i], right.refs[j]
        if x == y:
            continue
        errors[int(x in common) + int(y in common)] += 1
        same_book += x.book == y.book
        same_chapter += x[:2] == y[:2]
        adjacent += x.follows(y) or y.follows(x)
        a, b = left.words[i], right.words[j]
        identical_pair += (a, b) in all_pairs
        eight += bool(runs(a, 8) & runs(b, 8))
    return {
        "left": len(left.refs),
        "right": len(right.refs),
        "shared": len(common),
        "pairs": len(chosen),
        "correct": len(correct),
        "gained": len(correct - before),
        "lost": len(before - correct),
        "neither": errors[0],
        "one": errors[1],
        "both": errors[2],
        "same_book": same_book,
        "same_chapter": same_chapter,
        "adjacent": adjacent,
        "attested": identical_pair,
        "eight": eight,
    }


def interventions(
    left: Side,
    right: Side,
    proposed: dict[str, list[Pair]],
    size: int,
    complete: dict[Ref, cohort.Pair],
) -> dict[str, list[Pair]]:
    """Compare reassignment, reduced evidence, removing errors and full supervision."""
    second = proposed["second"]

    if not 0 < size <= min(len(proposed["first"]), len(second)):
        raise ValueError("No positive common size for thinning")
    shuffled = controls.shuffle(second, left.words, right.words)
    for index in (0, 1):
        if sorted(r[index] for r in second) != sorted(r[index] for r in shuffled):
            raise ValueError("Shuffle changed the inventory")
    data = controls.Inventories(left.words, right.words)
    result = {
        **proposed,
        "shuffle": shuffled,
        "thin_first": data.sample(proposed["first"], size),
        "thin": data.sample(second, size),
    }
    oracle = exact(left, right)
    if oracle:
        result["verified"] = sorted(set(second) & set(oracle))
        wrong = sorted(set(second) - set(oracle))
        exchanged = (
            controls.shuffle(wrong, left.words, right.words)
            if len(wrong) > 1
            else wrong
        )
        result["shuffle_errors"] = sorted(result["verified"] + exchanged)
        result["oracle"] = oracle
    else:
        selected = [
            (i, j) for i, j in second if remote(left.refs[i], right.refs[j], complete)
        ]
        result["remote"] = selected
        result["remote_shuffle"] = controls.shuffle(selected, left.words, right.words)
    return result


def training(
    folder: Path,
    pair: str,
    name: str,
    rows: list[Pair],
    data: controls.Inventories,
) -> None:
    """Issue each association twice and check the discovered source order."""
    source = data.save(folder / pair, name, rows)
    data.swap().save(folder / cohort.reverse(pair), name, controls.exchange(rows))
    if name in CORE:
        original = folder / "aligned" / (name + ".tsv")
        if original.read_bytes() != source.read_bytes():
            raise ValueError("Proposed pair texts do not match indices")


def reference(pair: str) -> dict[Ref, cohort.Pair]:
    """Include both complete readings even for excluded training addresses."""
    a, b = pair.split("-")
    return {r.ref: (r.text[a], r.text[b]) for r in cohort.joined(pair, "train")}


def bind(pair: str) -> None:
    """Restore original keys only after independent discovery in every cell."""
    base = OUT / pair
    size = min(
        len(read_ids(base / c.name, method))
        for c in CASES
        for method in ("first", "second")
    )
    complete = reference(pair)
    attested = set(complete.values())
    results: list[dict[str, int | str]] = []
    for case, left, right in trials(pair):
        folder = base / case.name
        data = controls.Inventories(left.words, right.words)
        if controls.Inventories.open(folder) != data:
            raise ValueError("Changed independent inventory")
        eligible = unique(left), unique(right)
        proposed = {name: read_ids(folder, name) for name in CORE}
        groups = interventions(left, right, proposed, size, complete)
        if tuple(groups) != conditions(case) or not all(groups.values()):
            raise ValueError("Missing condition or no evidence")
        previous: list[Pair] = []
        for name, rows in groups.items():
            if name != "oracle":
                check(rows, *eligible)
            training(folder, pair, name, rows, data)
            prior = previous if name in CORE else proposed["second"]
            counts = audit(left, right, attested, rows, prior)
            results.append({"trial": case.name, "condition": name, **counts})
            if name in CORE:
                previous = rows
    with (base / "recovery.tsv").open("w", encoding="ascii") as file:
        writer = DictWriter(
            file, fieldnames=list(results[0]), delimiter="\t", lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(results)
