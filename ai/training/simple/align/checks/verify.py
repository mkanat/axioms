"""Independently verify masked paragraph alignments and the released addresses."""

from __future__ import annotations

import argparse
import hashlib
import struct
from dataclasses import astuple, dataclass, fields
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.simple.align.checks.ground import NAMES, Outcome, QueryRows, replay
from ai.training.simple.align.checks.spelling import (
    SIDES,
    Alphabet,
    Coverage,
    Place,
    Source,
)

if TYPE_CHECKING:
    from collections.abc import Iterable
    from typing import BinaryIO

DATA = Path("tmp/symbols/simple")
MASKS = ("visible", "hidden")
RECORD = struct.Struct("<43I")
type Sample = dict[tuple[str, str, int], Outcome]


def check_seals(folder: Path) -> None:
    """Read every result byte and require the original digest."""
    for mask in MASKS:
        directory = folder / "out"
        items = (directory / f"{mask}.sha256").read_text(encoding="utf-8").splitlines()
        for side, entry in zip(SIDES, items, strict=True):
            path = directory / f"{mask}.{side}"
            digest, name = entry.split("  ", 1)
            with path.open("rb") as stream:
                if (
                    Path(name).name != path.name
                    or hashlib.file_digest(stream, "sha256").hexdigest() != digest
                ):
                    raise ValueError("Unsealed result")


def record(f: BinaryIO, i: int) -> tuple[int, ...]:
    """Retrieve one address record."""
    f.seek(i * RECORD.size)
    return RECORD.unpack(f.read(RECORD.size))


@dataclass(slots=True)
class Summary:
    """Counts of reconstructed comparisons and independent reverse checks."""

    questions: int = 0
    candidates: int = 0
    ballots: int = 0
    ties: int = 0
    abstentions: int = 0
    eligible: int = 0
    training_ceiling: int = 0
    omitted_by_pool: int = 0
    used_origins: int = 0
    training_origins: int = 0
    rows_with_lost_origin: int = 0
    primary_ties: int = 0
    primary_abstentions: int = 0
    both_replayed: int = 0
    reciprocal: int = 0
    strict: int = 0

    def add(self, answer: Outcome) -> None:
        """Include ties and abstentions in the independent totals."""
        self.questions += 1
        self.candidates += answer.candidates
        self.ballots += len(answer.votes)
        self.ties += sum(v.ties > 1 for v in answer.votes)
        self.abstentions += sum(v.ties == 0 for v in answer.votes)
        self.eligible += answer.eligible
        self.training_ceiling += answer.training_only
        if answer.eligible and not answer.training_only:
            raise ValueError("Admission impossible under a smaller reference count")
        self.omitted_by_pool += answer.training_only and not answer.eligible
        if answer.used_origins > answer.training_origins:
            raise ValueError("A smaller pool excluded an eligible origin")
        self.used_origins += answer.used_origins
        self.training_origins += answer.training_origins
        self.rows_with_lost_origin += answer.used_origins < answer.training_origins
        self.primary_ties += answer.votes[0].ties > 1
        self.primary_abstentions += answer.votes[0].ties == 0


def projections(
    folder: Path, sources: dict[str, Source], questions: dict[str, list[int]]
) -> tuple[dict[str, Coverage], dict[str, QueryRows]]:
    """Verify all raw positions and census query origins independently."""
    sampled = [sources[s].question(i) for s in SIDES for i in questions[s]]
    books = {mask: QueryRows(sampled, hidden=mask == "hidden") for mask in MASKS}
    vocabulary = Alphabet(folder)
    coverage = {s: Coverage() for s in SIDES}
    for side, source in sources.items():
        source.verify_keys(folder)
        for i, two in enumerate(vocabulary.compare(folder, source, coverage[side])):
            for projection, row in zip(books.values(), two, strict=True):
                projection.observe(
                    side, i, row, training=source.order[i] < source.train
                )
        print(side, coverage[side], flush=True)
    vocabulary.finish()
    return coverage, books


def compare(
    folder: Path,
    sources: dict[str, Source],
    questions: dict[str, list[int]],
    books: dict[str, QueryRows],
) -> Sample:
    """Compare every field on each selected question, including all alternatives."""
    seen: Sample = {}
    for mask, book in books.items():
        for side, other in (SIDES, SIDES[::-1]):
            source = sources[side]
            path = folder / "out" / f"{mask}.{side}"
            if path.stat().st_size != len(source.lines) * RECORD.size:
                raise ValueError("Result length")
            with path.open("rb") as f:
                for i in questions[side]:
                    answer = replay(i, source, sources[other], book)
                    original = record(f, i)
                    if answer.fields() != original:
                        raise ValueError((side, mask, i, answer.fields(), original))
                    seen[(mask, side, i)] = answer
    return seen


def counts(
    seen: Sample, sources: dict[str, Source]
) -> dict[tuple[str, str, str], Summary]:
    """Label the two cohorts and count unique reciprocal choices."""
    groups: dict[tuple[str, str, str], Summary] = {}
    for (mask, side, q), answer in seen.items():
        key = mask, side, sources[side].place(q).cohort
        group = groups.setdefault(key, Summary())
        group.add(answer)
        vote = answer.votes[0]
        other = "simple" if side == "en" else "en"
        back = seen.get((mask, other, vote.target))
        if back is not None:
            group.both_replayed += 1
            reverse = back.votes[0]
            if vote.ties == reverse.ties == 1 and reverse.target == q:
                group.reciprocal += 1
                group.strict += vote.rank[0] >= 2
    return groups


def destination(
    source: Source, answer: Outcome, reverse: BinaryIO, q: int, k: int
) -> tuple[Place, int, int, int]:
    """Cross-check the reverse decision and abstentions before public export."""
    d = answer.votes[k]
    if not d.ties:
        return Place("-", "-", -1), 0, 0, 0
    other = record(reverse, d.target)
    back = other[3 * k + 1]
    ties = other[3 * k + 2]
    mutual = d.ties == ties == 1 and back == q
    strict = k == 0 and mutual and d.rank[0] >= 2
    return source.place(d.target), d.ties, int(mutual), int(strict)


def check_export(
    folder: Path, sources: dict[str, Source], seen: Sample, mask: str, k: int
) -> int:
    """Check Simple to English projections using the original row order."""
    part = folder.name
    simple = sources["simple"]
    name = mask if k == 0 else "bag"
    start = simple.first[(part, "same")]
    checked = 0
    with (
        (folder.parent / f"{part}.{name}.tsv").open(encoding="utf-8") as lines,
        (folder / "out" / f"{mask}.en").open("rb") as reverse,
    ):
        next(lines)
        for n, line in zip(range(start, len(simple.lines)), lines, strict=True):
            i = simple.index[n]
            place = simple.place(i)
            ref = line.rstrip("\n").split("\t")
            if ref[:2] != [place.cohort, str(place.row)]:
                raise ValueError("Edited source order")
            answer = seen.get((mask, "simple", i))
            if answer is not None:
                target, ties, mutual, strict = destination(
                    sources["en"], answer, reverse, i, k
                )
                if ref[2:] != list(map(str, (*target, ties, mutual, strict))):
                    raise ValueError((name, i, "Unexpected published identification"))
                checked += 1
    return checked


def check_training(
    folder: Path, sources: dict[str, Source], seen: Sample, mask: str
) -> int:
    """Verify the same-title training material released to the exchange experiment."""
    english = sources["en"]
    stem = "train" if mask == "visible" else "train.hidden"
    checked = 0
    with (
        (folder.parent / f"{stem}.pairs.tsv").open(encoding="utf-8") as lines,
        (folder / "out" / f"{mask}.simple").open("rb") as reverse,
    ):
        for n, line in zip(
            range(english.first[("train", "different")]), lines, strict=True
        ):
            i = english.index[n]
            ref = tuple(map(int, line.split("\t")))
            if ref[0] != n:
                raise ValueError("Edited training order")
            answer = seen.get((mask, "en", i))
            if answer is not None:
                target, ties, mutual, strict = destination(
                    sources["simple"], answer, reverse, i, 0
                )
                expected = (
                    (target.row, ties, mutual, strict)
                    if target.cohort == "same"
                    else (-1, 0, 0, 0)
                )
                if ref[1:] != expected:
                    raise ValueError((mask, i, "Edited training pair"))
                checked += 1
    return checked


def save(path: Path, rows: Iterable[tuple[object, ...]]) -> None:
    """Write count tables with explicit denominators."""
    with path.open("w", encoding="utf-8") as stream:
        for r in rows:
            print(*r, sep="\t", file=stream)


def audit(
    part: str, data: Path = DATA, *, sample: int = 96, seed: int = 0
) -> dict[tuple[str, str, str], Summary]:
    """Reconstruct the blind table from the separate raw files."""
    folder = data / "align" / part
    check_seals(folder)
    sources = {s: Source(data, part, s, seed=seed) for s in SIDES}
    questions = {s: list(t.checks(sample)) for s, t in sources.items()}
    coverage, books = projections(folder, sources, questions)
    seen = compare(folder, sources, questions, books)
    groups = counts(seen, sources)
    for key, group in sorted(groups.items()):
        if group.ballots != group.questions * len(NAMES):
            raise ValueError("Missing ranks")
        print(*key, group, flush=True)
    checked = sum(
        check_export(folder, sources, seen, m, k)
        for m, k in (("visible", 0), ("hidden", 0), ("hidden", 1))
    )
    if part == "train":
        checked += sum(check_training(folder, sources, seen, m) for m in MASKS)
    print(f"{checked} sample rows checked through public export")
    out = folder.parent / "checks"
    out.mkdir(exist_ok=True)
    save(
        out / f"{part}.coverage.tsv",
        [
            ("side", *(f.name for f in fields(Coverage))),
            *((s, *astuple(c)) for s, c in coverage.items()),
        ],
    )
    save(
        out / f"{part}.replay.tsv",
        [
            ("mask", "side", "cohort", *(f.name for f in fields(Summary))),
            *((*key, *astuple(g)) for key, g in sorted(groups.items())),
        ],
    )
    return groups


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "part", choices=("train", "calibrate", "dev", "reserve", "test")
    )
    audit(parser.parse_args().part)
