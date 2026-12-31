"""Select without consulting the methods. Preserve and validate blind readings."""

from __future__ import annotations

import argparse
import string
from hashlib import sha256
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.initials.realign.paths import WORK, paths
from ai.training.initials.scan import examples

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.initials.realign.predict import Index
    from ai.training.initials.scan import Example

PACKETS = WORK / "packets"
READINGS = Path(__file__).with_name("ratings.tsv")
BATCH = 84
DIGITS = string.digits
FLAGS = {"?", "-"}


class Candidate(NamedTuple):
    """Keep article identifiers and statistics out of the reader's view."""

    e: Example
    key: str

    def display(self) -> str:
        """Use the same position labels regardless of the amount of preceding text."""
        words = self.e.prior[-10:]
        prior = " ".join(f"{i}:{w}" for i, w in enumerate(words, 10 - len(words)))
        return "\t".join(
            (prior, "( " + self.e.answer() + " )", " ".join(self.e.later[2:]))
        )


def choose(split: str) -> list[Candidate]:
    """Sample one ambiguity per spelling by hash, independent of all assignments."""
    items: dict[str, Candidate] = {}
    for e in examples(split):
        w = e.answer()
        if len(paths(e.prior, w)) <= 1:
            continue
        key = sha256(
            f"letter evidence/{split}/{e.row}/{e.column}".encode()
        ).hexdigest()[:16]
        if w not in items or key < items[w].key:
            items[w] = Candidate(e, key)
    if len({c.key for c in items.values()}) != len(items):
        raise ValueError("Key collision")
    return sorted(items.values(), key=lambda c: c.key)


def divide(items: list[Candidate]) -> Iterator[tuple[str, list[Candidate]]]:
    """Give each side fresh packets in an independent fixed order."""
    for side in ("a", "b"):
        order = sorted(
            items, key=lambda c, s=side: sha256((s + c.key).encode()).digest()
        )
        for i in range(0, len(order), BATCH):
            yield f"{side}{i // BATCH:02}", order[i : i + BATCH]


def text(cases: list[Candidate]) -> str:
    """Leave only a sequential index visible in each packet."""
    return "".join(f"{i:02}\t{c.display()}\n" for i, c in enumerate(cases, 1))


def packets(split: str) -> None:
    """Write only the assigned excerpts, with no predictions or metadata."""
    root = PACKETS / split
    root.mkdir(parents=True, exist_ok=True)
    for tag, items in divide(choose(split)):
        print(tag, len(items))
        (root / f"{tag}.in").write_text(text(items), encoding="utf-8")


class Vote(NamedTuple):
    """Keep the proposed expression boundary distinct from its initial letters."""

    start: str
    letters: str


def validate(case: str, line: str, number: int) -> Vote:
    """Check response shape, preserving uncertain and negative judgments."""
    idx, start, letters = line.split()
    case_id, prior, label, _ = case.split("\t")
    if idx != case_id or case_id != f"{number:02}":
        raise ValueError(f"Unexpected row number on line {number}")
    words = {w[0]: w[2:] for w in prior.split()}
    if start not in FLAGS and start not in words:
        raise ValueError(f"Unrecognized start on line {number}")
    if letters not in FLAGS:
        if sorted(set(letters)) != list(letters) or not set(letters) <= words.keys():
            raise ValueError(f"Invalid position format on line {number}")
        short = label.split()[1]
        if len(letters) != len(short):
            raise ValueError(f"Unexpected number of letters on line {number}")
        if "".join(words[n][0].upper() for n in letters) != short:
            raise ValueError(f"Initials do not match on line {number}")
    return Vote(start, letters)


def check(tag: str, split: str = "test") -> list[Vote]:
    """Verify one packet without checking another person or a proposed reading."""
    if len(tag) != 3 or tag[0] not in {"a", "b"} or not tag[1:].isdigit():
        raise ValueError("Expected a single packet identifier")
    streams = [
        (PACKETS / split / f"{tag}.{extension}")
        .read_text(encoding="utf-8")
        .splitlines()
        for extension in ("in", "out")
    ]
    return [
        validate(case, line, i)
        for i, (case, line) in enumerate(zip(*streams, strict=True), 1)
    ]


def gather() -> None:
    """Write the two sets of judgments in a reproducible order, without excerpts."""
    items = choose("test")
    votes: dict[tuple[str, str], Vote] = {}
    for tag, cases in divide(items):
        if (PACKETS / "test" / f"{tag}.in").read_text(encoding="utf-8") != text(cases):
            raise ValueError(f"Packet {tag} changed")
        for c, v in zip(cases, check(tag), strict=True):
            votes[(c.key, tag[0])] = v
    with READINGS.open("w", encoding="utf-8") as out:
        out.write("key\tstart_a\tletters_a\tstart_b\tletters_b\n")
        for c in items:
            out.write(
                "\t".join((c.key, *votes[(c.key, "a")], *votes[(c.key, "b")])) + "\n"
            )


def reviewed() -> dict[Index, tuple[Vote, Vote]]:
    """Rebuild and verify all displays from the saved judgments."""
    values = {}
    with READINGS.open(encoding="utf-8") as f:
        next(f)
        for case, line in zip(choose("test"), f, strict=True):
            key, a, b, c, d = line.split()
            if key != case.key:
                raise ValueError("Unexpected case")
            shown = "01\t" + case.display()
            left = validate(shown, f"01 {a} {b}", 1)
            right = validate(shown, f"01 {c} {d}", 1)
            values[(case.e.row, case.e.column)] = (left, right)
    return values


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("packets", "check", "gather"))
    parser.add_argument("tag", nargs="?", default="")
    parser.add_argument("--split", choices=("dev", "test"), default="test")
    args = parser.parse_args()
    if args.action == "packets":
        packets(args.split)
    elif args.action == "check":
        print(args.tag, len(check(args.tag, args.split)), "valid rows")
    else:
        gather()
        print(len(reviewed()), "valid paired readings")
