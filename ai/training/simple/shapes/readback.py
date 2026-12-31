"""Verify packet order and paired judgments, keeping reader disagreement visible."""

from __future__ import annotations

import argparse
import hashlib
from collections import Counter, defaultdict
from itertools import combinations
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.shapes.panel import PACKETS, READERS, Index, PacketRow
from ai.training.simple.shapes.rows import HERE, WORK

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path


class Reading(NamedTuple):
    """One independent reader and the three observations as originally assigned."""

    packet: str
    uid: str
    natural: int
    meaning: int
    assumption: int

    def validate(self) -> None:
        """Reject missing and out-of-scale judgments."""
        if self.packet not in names() or any(x not in {0, 1} for x in self[2:]):
            raise ValueError(f"Invalid rating {self}")

    def both(self) -> bool:
        """Require fluency and preservation on the same reading."""
        return bool(self.natural and self.meaning)

    def strict(self) -> bool:
        """Additionally disallow new assumptions."""
        return self.both() and not self.assumption


def names() -> tuple[str, ...]:
    """List the registered independent packets."""
    return tuple(f"b{i + 1}{j + 1:02}" for i in range(READERS) for j in range(PACKETS))


def verify(folder: Path) -> None:
    """Recheck the original assignment map and exact characters in every packet."""
    manifest = folder / "packets.sha256"
    expected = ["mapping.tsv", *(f"{k}.tsv" for k in names())]
    with manifest.open(encoding="ascii") as f:
        for path, line in zip(expected, f, strict=True):
            code = hashlib.sha256((folder / path).read_bytes()).hexdigest()
            if line.rstrip("\n") != f"{code}  {path}":
                raise ValueError(f"Changed packet {path}")


def mapping(path: Path) -> list[Index]:
    """Read the method assignments without any source text."""
    rows = []
    with path.open(encoding="utf-8") as f:
        if f.readline().split() != list(Index._fields):
            raise ValueError("Unknown assignment format")
        for line in f:
            rows.append(Index(*line.rstrip("\n").split("\t")))
    return rows


def collect_packet(packet: str, folder: Path) -> list[Reading]:
    """Require exactly one assessment for each presented item in its original order."""
    out = []
    with (
        (folder / f"{packet}.tsv").open(encoding="utf-8") as inputs,
        (folder / "answers" / f"{packet}.tsv").open(encoding="utf-8") as replies,
    ):
        if inputs.readline().split() != list(PacketRow._fields):
            raise ValueError("Missing packet header")
        for source, response in zip(inputs, replies, strict=True):
            expected = source.split("\t", 1)[0]
            uid, a, b, c = response.rstrip("\n").split("\t")
            if uid != expected:
                raise ValueError(f"{packet} expected {expected}, got {uid}")
            vote = Reading(packet, uid, int(a), int(b), int(c))
            vote.validate()
            out.append(vote)
    return out


def read(path: Path) -> list[Reading]:
    """Recreate anonymous judgments from the text-free archive."""
    records = []
    with path.open(encoding="utf-8") as f:
        if f.readline().split() != list(Reading._fields):
            raise ValueError("Unrecognized vote table")
        for line in f:
            packet, uid, a, b, c = line.rstrip("\n").split("\t")
            records.append(Reading(packet, uid, int(a), int(b), int(c)))
    return records


class Count(NamedTuple):
    """Count a majority only when readers agree on the whole judgment."""

    n: int
    acted: int
    natural: int
    meaning: int
    assumption: int
    both: int
    strict: int
    unanimous: int
    any_strict: int
    strict1: int
    strict2: int
    strict3: int


def tally(votes: Sequence[Reading]) -> Count:
    """Keep abstentions in every denominator."""
    if not votes:
        return Count(1, *([0] * (len(Count._fields) - 1)))
    first = sorted(votes)
    if [r.packet[1] for r in first] != ["1", "2", "3"]:
        raise ValueError("A reading arm is absent or duplicated")
    strict = [int(v.strict()) for v in first]
    return Count(
        1,
        1,
        int(sum(v.natural for v in first) >= 2),
        int(sum(v.meaning for v in first) >= 2),
        int(sum(v.assumption for v in first) >= 2),
        int(sum(v.both() for v in first) >= 2),
        int(sum(strict) >= 2),
        int(all(strict)),
        int(any(strict)),
        *strict,
    )


def summarize(rows: list[Index], ratings: list[Reading]) -> dict[str, Count]:
    """Require the exact assigned set in all arms and one presentation per question."""
    cases: dict[str, str] = {}
    for row in rows:
        if row.uid != "-" and cases.setdefault(row.uid, row.case) != row.case:
            raise ValueError("Candidate reused in different cases")
    seen = set()
    by_uid: dict[str, list[Reading]] = defaultdict(list)
    for note in ratings:
        note.validate()
        if note.uid not in cases:
            raise ValueError("Unassigned reading")
        assignment = note.packet, cases[note.uid]
        if assignment in seen:
            raise ValueError("One reader saw two outputs for the same source")
        seen.add(assignment)
        by_uid[note.uid].append(note)
    if set(by_uid) != set(cases):
        raise ValueError("Incomplete readings")
    result = {k: tally(v) for k, v in by_uid.items()}
    result["-"] = tally(())
    return result


type Group = tuple[str, str, str]
type Pairs = tuple[str, str]


class Scorecard:
    """Keep per-question contrasts when two methods made the same proposal."""

    def __init__(self, votes: dict[str, Count]) -> None:
        """Initialize one group at a time."""
        self.votes = votes
        self.results: dict[str, Counter[str]] = defaultdict(Counter)
        self.paired: dict[Pairs, Counter[str]] = defaultdict(Counter)

    def score(self, answers: dict[str, str]) -> None:
        """Count equal wordings and disagreements on majority strict acceptance."""
        for role, uid in answers.items():
            self.results[role].update(self.votes[uid]._asdict())
        for a, b in combinations(sorted(answers), 2):
            x, y = self.votes[answers[a]], self.votes[answers[b]]
            self.paired[(a, b)].update(
                n=1,
                both_acted=x.acted * y.acted,
                same=int(answers[a] == answers[b] != "-"),
                won=x.strict * (1 - y.strict),
                lost=y.strict * (1 - x.strict),
                won_given_both=x.strict * (1 - y.strict) * y.acted,
                lost_given_both=y.strict * (1 - x.strict) * x.acted,
            )


def organize(rows: list[Index], votes: dict[str, Count]) -> dict[Group, Scorecard]:
    """Retain the separate populations and aggregate the four authored topics."""
    cases: dict[str, dict[str, str]] = defaultdict(dict)
    names_by_case: dict[str, Group] = {}
    for case, part, group, direction, method, uid in rows:
        fields = part, group, direction
        if names_by_case.setdefault(case, fields) != fields or method in cases[case]:
            raise ValueError("Duplicate role or inconsistent case")
        cases[case][method] = uid
    scores: dict[Group, Scorecard] = {}
    for key, answers in cases.items():
        part, group, direction = names_by_case[key]
        for name in (group, "authored") if part == "prompts" else (group,):
            fields = part, name, direction
            if fields not in scores:
                scores[fields] = Scorecard(votes)
            scores[fields].score(answers)
    return scores


def report(rows: list[Index], ratings: list[Reading], folder: Path) -> None:
    """Write readable paired and unpaired count tables without any passages."""
    folder.mkdir(parents=True, exist_ok=True)
    votes = summarize(rows, ratings)
    score = organize(rows, votes)
    keys = (
        "n",
        "both_acted",
        "same",
        "won",
        "lost",
        "won_given_both",
        "lost_given_both",
    )
    with (
        (folder / "scores.tsv").open("w", encoding="utf-8") as counts,
        (folder / "contrasts.tsv").open("w", encoding="utf-8") as pairs,
    ):
        common = ("part", "group", "direction")
        print(*common, "role", *Count._fields, sep="\t", file=counts)
        print(*common, "one", "two", *keys, sep="\t", file=pairs)
        for group, card in sorted(score.items()):
            for role, c in sorted(card.results.items()):
                print(
                    *group, role, *(c[k] for k in Count._fields), sep="\t", file=counts
                )
            for match, c in sorted(card.paired.items()):
                print(*group, *match, *(c[k] for k in keys), sep="\t", file=pairs)
    unique = [v for uid, v in votes.items() if uid != "-"]
    print(
        len(unique),
        "wordings",
        sum(x.unanimous + 1 - x.any_strict for x in unique),
        "unanimous",
    )


def check_archive(folder: Path, archive: Path) -> None:
    """Confirm the archived votes belong to these exact regenerated presentations."""
    verify(folder)
    for table in ("mapping.tsv", "packets.sha256"):
        if (archive / table).read_bytes() != (folder / table).read_bytes():
            raise ValueError(f"Changed assignment in {table}")
    expected = []
    for name in names():
        with (folder / f"{name}.tsv").open(encoding="utf-8") as f:
            next(f)
            expected.extend((name, line.split("\t", 1)[0]) for line in f)
    votes = read(archive / "votes.tsv")
    if [(x.packet, x.uid) for x in votes] != expected:
        raise ValueError("Votes do not match the original question order")
    summarize(mapping(archive / "mapping.tsv"), votes)
    print(len(votes), "verified presentations")


def collect(folder: Path, archive: Path, *, verify_only: bool) -> None:
    """Verify assignments before copying the anonymous index and original verdicts."""
    verify(folder)
    ballots = [r for k in names() for r in collect_packet(k, folder)]
    rows = mapping(folder / "mapping.tsv")
    summarize(rows, ballots)
    if verify_only:
        if rows != mapping(archive / "mapping.tsv") or ballots != read(
            archive / "votes.tsv"
        ):
            raise ValueError("Archive mismatch")
        return
    archive.mkdir(parents=True, exist_ok=True)
    for table in ("mapping.tsv", "packets.sha256"):
        (archive / table).write_bytes((folder / table).read_bytes())
    with (archive / "votes.tsv").open("w", encoding="utf-8") as out:
        print(*Reading._fields, sep="\t", file=out)
        for r in ballots:
            print(*r, sep="\t", file=out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("archive", "verify", "packets", "score"))
    args = parser.parse_args()
    public = HERE / "readings"
    private = WORK / "reading"
    if args.phase == "score":
        report(mapping(public / "mapping.tsv"), read(public / "votes.tsv"), private)
    elif args.phase == "packets":
        check_archive(private, public)
    else:
        collect(private, public, verify_only=args.phase == "verify")
