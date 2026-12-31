"""Check every export and independently replay both ends of sampled selections."""

from __future__ import annotations

import argparse
from dataclasses import astuple, dataclass, fields
from typing import TYPE_CHECKING

from ai.training.simple.align.checks.counterpart import EMPTY, REVERSE
from ai.training.simple.align.checks.ground import NAMES, QueryRows
from ai.training.simple.align.checks.spelling import (
    SIDES,
    Place,
    Source,
    strings,
    tokens,
)
from ai.training.simple.align.checks.verify import (
    DATA,
    MASKS,
    RECORD,
    check_seals,
    compare,
    save,
)

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.simple.align.checks.verify import Sample

HEADER = (
    "cohort",
    "row",
    "split_to",
    "cohort_to",
    "row_to",
    "ties",
    "mutual",
    "strict",
)


def sealed(votes: bytes, index: int, method: int) -> tuple[int, int, int]:
    """Read a single top choice from the blinded table."""
    score, target, count = REVERSE.unpack_from(
        votes, RECORD.size * index + REVERSE.size * method
    )
    if bool(score) != bool(count) or (target == EMPTY) == bool(count):
        raise ValueError("Inconsistent vote")
    return score, target, count


@dataclass(slots=True)
class Export:
    """Whole-file counts, separating cross-cohort removal from abstention."""

    rows: int = 0
    abstentions: int = 0
    removed: int = 0
    issued: int = 0
    ties: int = 0
    mutual: int = 0
    strict: int = 0

    def destination(
        self,
        votes: tuple[bytes, bytes],
        other: Source,
        q: int,
        method: int,
        *,
        restricted: bool,
    ) -> tuple[Place, int, int, int]:
        """Restore the selected destination before applying the cohort restriction."""
        score, target, size = sealed(votes[0], q, method)
        missing = (Place("-", "-", -1), 0, 0, 0)
        self.rows += 1
        if not size:
            self.abstentions += 1
            return missing
        address = other.place(target)
        if restricted and address.cohort != "same":
            self.removed += 1
            return missing
        _, back, ties = sealed(votes[1], target, method)
        mutual = int(back == q and size == 1 and ties == 1)
        strict = int(method == 0 and mutual and score >= 2**25)
        self.issued += 1
        self.ties += size > 1
        self.mutual += mutual
        self.strict += strict
        return address, size, mutual, strict


def published(
    path: Path,
    editions: tuple[Source, Source],
    votes: tuple[bytes, bytes],
    method: int,
) -> Export:
    """Verify every field in one export in original unshuffled order."""
    source, other = editions
    restricted = source.side == "en"
    start = source.first[(source.part, "same")]
    stop = source.first[(source.part, "different")] if restricted else len(source.lines)
    out = Export()
    with path.open(encoding="utf-8") as file:
        if not restricted and next(file) != "\t".join(HEADER) + "\n":
            raise ValueError("Edited header")
        for n, row in zip(range(start, stop), file, strict=True):
            q = source.index[n]
            original = source.place(q)
            target, ties, mutual, strict = out.destination(
                votes, other, q, method, restricted=restricted
            )
            ids = (
                (original.row, target.row)
                if restricted
                else (original.cohort, original.row, *target)
            )
            fields_expected = (*ids, ties, mutual, strict)
            if row != "\t".join(map(str, fields_expected)) + "\n":
                raise ValueError(("Edited export", path.name, n))
    return out


def export_checks(
    folder: Path, editions: tuple[Source, Source], mask: str
) -> dict[str, Export]:
    """Include the hidden shared-spelling control and the restricted training files."""
    part = folder.name
    en, simple = editions
    first, second = ((folder / "out" / f"{mask}.{s}").read_bytes() for s in SIDES)
    results = {}
    for k, name in enumerate((mask, "bag") if mask == "hidden" else (mask,)):
        path = folder.parent / f"{part}.{name}.tsv"
        results[path.name] = published(path, (simple, en), (second, first), k)
    if part == "train":
        prefix = "train" if mask == "visible" else "train.hidden"
        path = folder.parent / f"{prefix}.pairs.tsv"
        results[path.name] = published(path, editions, (first, second), 0)
    return results


def union(
    folder: Path, original: dict[str, list[int]], mask: str
) -> dict[str, list[int]]:
    """Select the exact destinations of the original sample for independent replay."""
    items = {side: set(q) for side, q in original.items()}
    for side, other in (SIDES, SIDES[::-1]):
        votes = (folder / "out" / f"{mask}.{side}").read_bytes()
        methods = (0, 1) if (side, mask) == ("simple", "hidden") else (0,)
        for q in original[side]:
            for k in methods:
                _, target, count = sealed(votes, q, k)
                if count:
                    items[other].add(target)
    return {side: sorted(rows) for side, rows in items.items()}


def reconstruct(
    folder: Path,
    sources: dict[str, Source],
    questions: dict[str, list[int]],
    mask: str,
) -> Sample:
    """Reproduce complete candidate proposals and rankings from the original text."""
    hidden = mask == "hidden"
    rows = (sources[s].question(q) for s in SIDES for q in questions[s])
    book = QueryRows(rows, hidden=hidden)
    for s, source in sources.items():
        for n, text in enumerate(source.lines):
            view = strings(tokens(text), hidden=hidden)
            book.observe(s, source.index[n], view, training=n < source.train)
    return compare(folder, sources, questions, {mask: book})


@dataclass(slots=True)
class Returns:
    """Totals for the union and for the original primary and hidden control choices."""

    replayed: int = 0
    comparisons: int = 0
    ballots: int = 0
    primary_questions: int = 0
    primary_choices: int = 0
    mutual: int = 0
    mutual_correct: int = 0
    strict: int = 0
    strict_correct: int = 0
    bag_questions: int = 0
    bag_choices: int = 0
    bag_mutual: int = 0
    bag_mutual_correct: int = 0

    def inspect(
        self,
        sources: dict[str, Source],
        mask: str,
        sample: Sample,
        original: dict[str, list[int]],
    ) -> None:
        """Evaluate the original questions using the independent returns."""
        self.replayed = len(sample)
        self.comparisons = sum(r.candidates for r in sample.values())
        self.ballots = self.replayed * len(NAMES)
        for side, other in (SIDES, SIDES[::-1]):
            methods = (0, 1) if (mask, side) == ("hidden", "simple") else (0,)
            for q in original[side]:
                for k in methods:
                    pick = sample[(mask, side, q)].votes[k]
                    if k == 0:
                        self.primary_questions += 1
                        self.primary_choices += bool(pick.ties)
                    else:
                        self.bag_questions += 1
                        self.bag_choices += bool(pick.ties)
                    if not pick.ties:
                        continue
                    back = sample[(mask, other, pick.target)].votes[k]
                    if pick.ties != 1 or back.ties != 1 or back.target != q:
                        continue
                    correct = (
                        sources[side].order[q] == sources[other].order[pick.target]
                    )
                    if k == 0:
                        self.mutual += 1
                        self.mutual_correct += correct
                        if pick.rank[0] >= 2:
                            self.strict += 1
                            self.strict_correct += correct
                    else:
                        self.bag_mutual += 1
                        self.bag_mutual_correct += correct


def audit_returns(
    part: str, data: Path = DATA, *, sample: int = 96
) -> tuple[dict[str, Returns], dict[str, Export]]:
    """Verify exported tables and independently recheck the selected reverse choices."""
    folder = data / "align" / part
    check_seals(folder)
    sources = {s: Source(data, part, s) for s in SIDES}
    for source in sources.values():
        source.verify_keys(folder)
    original = {s: list(t.checks(sample)) for s, t in sources.items()}
    exports = {}
    returns = {}
    for mask in MASKS:
        exports.update(export_checks(folder, (sources["en"], sources["simple"]), mask))
        questions = union(folder, original, mask)
        answers = reconstruct(folder, sources, questions, mask)
        result = Returns()
        result.inspect(sources, mask, answers, original)
        returns[mask] = result
        print(mask, result, flush=True)
    out = folder.parent / "checks"
    out.mkdir(exist_ok=True)
    save(
        out / f"{part}.reverse.tsv",
        [
            ("mask", *(f.name for f in fields(Returns))),
            *((mask, *astuple(r)) for mask, r in sorted(returns.items())),
        ],
    )
    save(
        out / f"{part}.exports.tsv",
        [
            ("file", *(f.name for f in fields(Export))),
            *((name, *astuple(e)) for name, e in sorted(exports.items())),
        ],
    )
    return returns, exports


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "part", choices=("train", "calibrate", "dev", "reserve", "test")
    )
    audit_returns(parser.parse_args().part)
