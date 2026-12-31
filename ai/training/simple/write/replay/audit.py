"""Check the recorded ballots and count gains and losses on the same openings."""

from __future__ import annotations

import argparse
import csv
import struct
from collections import Counter
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.write.replay.collect import OUT, ROOT, SPLITS

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path
    from typing import BinaryIO

NONE = 2**32 - 1
POSITION = 2**30
REPLIES = (
    "base",
    "vote",
    "concur",
    "concur_literal",
    "concur_donor",
    "concur_one",
    "concur_swap",
    "concur_stay",
    "concur_mode",
    "copy",
    "target",
)
POLICIES = (
    "copy",
    "target",
    "license_near",
    "base",
    "vote",
    "literal",
    "donor",
    "merge",
    "retreat",
    "literal_major",
    "hybrid",
    "hybrid_merge",
    "reverse",
    "concur",
    "paired",
    "concur_literal",
    "concur_donor",
    "concur_one",
    "concur_swap",
    "concur_stay",
)
TESTS = (
    ("vote", "base"),
    ("literal_major", "base"),
    ("merge", "base"),
    ("retreat", "base"),
    ("hybrid", "base"),
    ("hybrid_merge", "base"),
    ("raw_first", "hybrid_merge"),
    ("reverse", "base"),
    ("concur", "base"),
    ("concur", "vote"),
    ("concur", "reverse"),
    ("concur", "concur_literal"),
    ("concur", "concur_donor"),
    ("concur", "concur_mode"),
    ("concur", "concur_stay"),
    ("concur", "concur_one"),
    ("concur", "concur_swap"),
    ("vote", "literal"),
    ("vote", "donor"),
    ("vote", "mode"),
    ("vote", "stay"),
)


def rows(path: Path, width: int) -> Iterator[tuple[int, ...]]:
    """Stream one fixed-width table."""
    record = struct.Struct(f"<{width}I")
    with path.open("rb") as stream:
        while raw := stream.read(record.size):
            yield record.unpack(raw)


def sequence(stream: BinaryIO) -> tuple[int, ...]:
    """Read an article opening from the independent encoding."""
    (length,) = struct.unpack("<I", stream.read(4))
    return struct.unpack(f"<{length}I", stream.read(length * 4))


def answers(path: Path) -> Iterator[tuple[int, int, tuple[int, ...]]]:
    """Reveal each answer only during the comparison."""
    observed = 0
    with path.open("rb") as stream:
        pages, expected = struct.unpack("<2I", stream.read(8))
        for page in range(pages):
            source, target = sequence(stream), sequence(stream)
            if source and target:
                padded = (*target, 0, *([NONE] * 5))
                for cut in range(len(target) + 1):
                    yield page, cut, padded[cut : cut + 6]
                    observed += 1
        if observed != expected or stream.read(1):
            raise ValueError(f"bad row count in {path}")


class Ballot(NamedTuple):
    """Nine fields shared by the two independent counts."""

    columns: int
    mark: int
    votes: int
    total: int
    page: int
    cut: int
    first: int
    raw: int
    raw_votes: int

    @property
    def majority(self) -> bool:
        """Indicate a strict majority of marked votes."""
        return 2 * self.votes > self.total


class Transfer(NamedTuple):
    """Projection and alternative choices in the forward group."""

    projected: int
    mode: int
    merge: int
    retreat: int
    stay: int
    same: int
    state: int
    raw_count: int


class Evidence(NamedTuple):
    """Facts available before the next Simple position is revealed."""

    ballot: Ballot
    transfer: Transfer
    reverse: int
    reverse_count: int
    target: int
    copy: int
    base: int


def evidence(
    row: tuple[int, ...], back: tuple[int, ...], suffix: tuple[int, ...]
) -> Evidence:
    """Decide the unpaired baseline using the suffix and the current alignment."""
    transfer = Transfer(*row[21:])
    width, _, _, _, _, target, seen, copy = suffix
    exact = transfer.state < 2
    fresh = transfer.state == 2 and row[2] > 0
    licensed = fresh and (row[2] + 1 >= width or seen > 0)
    base = copy if exact or licensed or target == NONE else target
    return Evidence(
        Ballot(*row[12:21]),
        transfer,
        back[9] if Ballot(*back[:9]).majority else NONE,
        back[10],
        target,
        copy,
        base,
    )


class Choices(NamedTuple):
    """Results of applying rules to a single three-page ballot."""

    candidates: dict[str, int]
    majority: bool
    positive: bool
    invalid: bool
    agreed: bool
    strata: tuple[bool, ...]


def choose(data: Evidence) -> Choices:
    """Reconstruct the decisions independently of all recorded answers."""
    ballot, transfer, reverse, other_count, target, copy, base = data
    positive = ballot.majority and ballot.mark > POSITION
    valid = ballot.majority and transfer.projected != NONE
    agreed = valid and transfer.projected == reverse
    raw_majority = 2 * ballot.raw_votes > ballot.total
    literal = ballot.raw if raw_majority else base
    vote = transfer.projected if valid else base
    combined = transfer.merge if transfer.merge != NONE else base
    stay = transfer.stay if positive and valid else vote
    return Choices(
        {
            "copy": copy,
            "target": target,
            "license_near": base,
            "base": base,
            "vote": vote,
            "literal": ballot.raw if ballot.majority else base,
            "donor": ballot.first if ballot.majority else base,
            "mode": transfer.mode if ballot.majority else base,
            "stay": stay,
            "merge": combined,
            "retreat": base if transfer.retreat == NONE else transfer.retreat,
            "literal_major": literal,
            "hybrid": vote if valid else literal,
            "hybrid_merge": combined if transfer.merge != NONE else literal,
            "raw_first": literal if raw_majority else combined,
            "reverse": reverse if reverse != NONE else base,
            "concur": vote if agreed else base,
            "paired": vote if agreed else base,
            "concur_literal": ballot.raw if agreed else base,
            "concur_donor": ballot.first if agreed else base,
            "concur_mode": transfer.mode if agreed else base,
            "concur_stay": stay if agreed else base,
            "concur_one": vote if agreed and ballot.mark < POSITION else base,
            "concur_swap": vote if agreed and ballot.mark >= POSITION else base,
        },
        ballot.majority,
        positive,
        ballot.majority and not valid,
        agreed,
        (
            positive and valid and transfer.same == 0,
            positive and valid and transfer.raw_count == 0,
            positive and agreed and transfer.raw_count == 0 and other_count == 0,
        ),
    )


@dataclass
class Comparison:
    """Paired outcomes with one signed balance per evaluated article."""

    sites: int = 0
    hits: int = 0
    changes: int = 0
    wins: int = 0
    losses: int = 0
    balance: Counter[int] = field(default_factory=Counter)

    def add(
        self,
        page: int,
        actual: int | tuple[int, ...],
        proposed: int | tuple[int, ...],
        rival: int | tuple[int, ...],
    ) -> None:
        """Only differing answers can contribute a win or loss."""
        self.sites += 1
        self.hits += proposed == actual
        if proposed != rival:
            self.changes += 1
            self.wins += proposed == actual
            self.losses += rival == actual
            self.balance[page] += (proposed == actual) - (rival == actual)

    def counts(self) -> tuple[int, ...]:
        """Count articles with changed answers, including a possible net tie."""
        return (
            self.sites,
            self.hits,
            self.changes,
            self.wins,
            self.losses,
            len(self.balance),
            sum(value > 0 for value in self.balance.values()),
            sum(value < 0 for value in self.balance.values()),
        )


type Scores = dict[tuple[str, str, str], tuple[int, ...]]


def read_scores(recorded: Path) -> Scores:
    """Read counts for comparisons made on nonempty prefixes."""
    keys = ("n", "hits", "changes", "gain", "loss", "up", "down")
    with recorded.with_suffix(".effects.tsv").open(
        encoding="utf-8", newline=""
    ) as stream:
        return {
            (row["question"], row["method"], row["comparison"]): tuple(
                int(row[k]) for k in keys
            )
            for row in csv.DictReader(stream, delimiter="\t")
            if row["group"] == "all"
        }


def check_score(scores: Scores, key: tuple[str, str, str], result: Comparison) -> None:
    """Match exact recoveries, losses and their article balances."""
    counts = result.counts()
    values = (*counts[:5], *counts[6:])
    if scores[key] != values:
        raise ValueError(f"{key} recorded {scores[key]} replayed {values}")


def questions(
    local: Path, recorded: Path, width: int
) -> Iterator[tuple[int, int, Evidence, tuple[int, ...]]]:
    """Check the order, origins and ballots before comparing any choices."""
    for (page, cut, truth), row, reverse, suffix, trace, recorded_row in zip(
        answers(local.with_suffix(".ids")),
        rows(local.with_suffix(".ballots"), 29),
        rows(local.with_suffix(".reverse"), 11),
        rows(local.with_suffix(".suffix"), 8),
        rows(recorded.with_suffix(".trace"), 46),
        rows(recorded.with_suffix(".point"), width),
        strict=True,
    ):
        if (
            (page, cut) != recorded_row[:2]
            or row[:21] != (*trace[:3], *trace[10:28])
            or suffix[:5] != trace[3:8]
        ):
            raise ValueError(
                f"{local.name} position or ballot mismatch at {(page, cut)}"
            )
        yield page, truth[0], evidence(row, reverse, suffix), recorded_row


def audit_replies(
    local: Path, recorded: Path, names: list[str], scores: Scores
) -> None:
    """Check the full autoregressive replies, including their End and padding."""
    columns = {name: 6 * names.index(name) for name in REPLIES if name != "concur_mode"}
    both = {name: Comparison() for name in REPLIES if name != "concur"}
    real = {name: Comparison() for name in both}
    for (page, cut, truth), local_row, expected in zip(
        answers(local.with_suffix(".ids")),
        rows(local.with_suffix(".replies"), 6 * len(REPLIES)),
        rows(recorded.with_suffix(".six"), 6 * len(names)),
        strict=True,
    ):
        replies = {key: local_row[6 * i : 6 * i + 6] for i, key in enumerate(REPLIES)}
        for name, start in columns.items():
            if replies[name] != expected[start : start + 6]:
                raise ValueError(f"{local.name} six {name} mismatch at {(page, cut)}")
        if cut == 0:
            continue
        for name, pair in both.items():
            pair.add(page, truth, replies["concur"], replies[name])
            if truth[5] != NONE and truth[5] != 0:
                real[name].add(page, truth, replies["concur"], replies[name])
    print(f"{local.name}  six positions matched {' '.join(columns)}")
    print("concur\tright\tsites\thits\tchanged\twon\tlost\tchanged_pages\tup\tdown")
    for kind, comparisons in (("six", real), ("through", both)):
        for name, pair in comparisons.items():
            if name != "concur_mode":
                method = "paired" if name in {"vote", "copy", "target"} else "concur"
                check_score(scores, (kind, method, name), pair)
            print(kind, name, *pair.counts(), sep="\t")


def free_text(ids: tuple[int, ...], lexicon: list[str]) -> tuple[str, str]:
    """Decode one free reply and its stop reason."""
    for i, word in enumerate(ids):
        if word in {0, NONE}:
            stop = "end" if word == 0 else "pass"
            return stop, " ".join(lexicon[j] for j in ids[:i])
    return "limit", " ".join(lexicon[j] for j in ids)


def audit_free(local: Path, recorded: Path) -> None:
    """Check every 36-position reply at Start, four and eight visible words."""
    lexicon = local.with_suffix(".words").read_text(encoding="utf-8").split("\n")
    checked = 0
    with recorded.with_suffix(".free.tsv").open(
        encoding="utf-8", newline="\n"
    ) as stream:
        if stream.readline() != "page\tcut\tmethod\tstop\twords\n":
            raise ValueError("unexpected free-reply table")
        for row in rows(local.with_suffix(".free"), 2 + 4 * 36):
            for i, name in enumerate(("copy", "target", "base", "paired")):
                offset = 2 + 36 * i
                stop, words = free_text(row[offset : offset + 36], lexicon)
                line = f"{row[0]}\t{row[1]}\t{name}\t{stop}\t{words}\n"
                if line != stream.readline():
                    raise ValueError(f"{local.name} free {name} mismatch at {row[:2]}")
                checked += 1
        if stream.read(1):
            raise ValueError("extra free replies")
    print(f"{local.name}  {checked} long replies matched")


def audit(name: str, ledger: Path) -> None:
    """Match both ballots and the named choices on every question."""
    local = OUT / name
    recorded = ledger / name
    if (
        local.with_suffix(".words").read_bytes()
        != recorded.with_suffix(".words").read_bytes()
    ):
        raise ValueError(f"{name} lexicons differ")
    with recorded.with_suffix(".labels").open(encoding="utf-8") as labels:
        columns = {key: i for i, key in enumerate(labels.readline().split(), 2)}
    paired = {test: Comparison() for test in TESTS}
    strata = {key: Comparison() for key in ("absent", "novel", "both_novel")}
    marked = shifted = invalid = agreed = 0
    for page, truth, row, point in questions(local, recorded, len(columns) + 2):
        choices = choose(row)
        for policy in POLICIES:
            if choices.candidates[policy] != point[columns[policy]]:
                raise ValueError(f"{name} {policy} mismatch at {point[:2]}")
        if point[1] == 0:
            continue
        marked += choices.majority
        shifted += choices.positive
        invalid += choices.invalid
        agreed += choices.agreed
        for left, right in TESTS:
            paired[(left, right)].add(
                page, truth, choices.candidates[left], choices.candidates[right]
            )
        for keep, subset in zip(choices.strata, strata.values(), strict=True):
            if keep:
                subset.add(
                    page,
                    truth,
                    choices.candidates["vote"],
                    choices.candidates["literal"],
                )
    print(f"{name}  matched {' '.join(POLICIES)}")
    print(
        f"majorities {marked}, positive offsets {shifted}, invalid offsets {invalid}, agreements {agreed}"
    )
    print("left\tright\tsites\thits\tchanged\twon\tlost\tchanged_pages\tup\tdown")
    scores = read_scores(recorded)
    for (left, right), results in paired.items():
        if ("next", left, right) in scores:
            check_score(scores, ("next", left, right), results)
        print(left, right, *results.counts(), sep="\t")
    for key, subset in strata.items():
        print(key, "literal", *subset.counts(), sep="\t")
    names = (
        recorded.with_suffix(".labels")
        .read_text(encoding="utf-8")
        .splitlines()[1]
        .split()
    )
    audit_replies(local, recorded, names, scores)
    audit_free(local, recorded)


def main() -> None:
    """Audit only the requested cohorts and splits."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "names", nargs="+", choices=(*SPLITS, *(f"different-{s}" for s in SPLITS))
    )
    args = parser.parse_args()
    ledger = ROOT / "write"
    for name in args.names:
        audit(name, ledger)


if __name__ == "__main__":
    main()
