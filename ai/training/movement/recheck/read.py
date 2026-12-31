"""Reassign hidden judgments in orders independent of the choice of edits."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from typing import NamedTuple

from ai.training.movement.run import OUT

TEMP = OUT / "recheck"
HERE = Path(__file__).parent
NAMES = ("a", "b")
LIMIT = 35
GRADES = frozenset("rgx?")


class Edit(NamedTuple):
    """Preserve the old key while binding new judgments to both displayed texts."""

    key: str
    before: str
    after: str

    def code(self) -> str:
        """Identify a display by its content, irrespective of packet or key."""
        return sha256(f"{self.before}\t{self.after}".encode()).hexdigest()[:16]

    def order(self, reader: str) -> bytes:
        """Use a separate fixed ordering for each reader, discarding the old key."""
        return sha256(f"review/{reader}/{self.code()}".encode()).digest()


def read(path: Path) -> list[Edit]:
    """Keep source, proposed rewrite and selection identifier separate."""
    items = [
        Edit(*line.split("\t"))
        for line in path.read_text(encoding="utf-8").splitlines()
    ]
    if len({e.key for e in items}) != len(items) or len(
        {e.code() for e in items}
    ) != len(items):
        raise ValueError("Duplicate display or key")
    return items


def chunks(items: list[Edit], label: str) -> dict[str, list[Edit]]:
    """Assign numbers only after shuffling. Show no digests to the reader."""
    if any("@" in item.key for item in items):
        return separate(items, label)
    ranked = sorted(items, key=lambda e: e.order(label))
    return {
        f"{label}{start // LIMIT:02d}": ranked[start : start + LIMIT]
        for start in range(0, len(items), LIMIT)
    }


def separate(items: list[Edit], label: str) -> dict[str, list[Edit]]:
    """Keep all other edits of the same mover out of an agent's reading."""
    comparisons: dict[str, list[Edit]] = defaultdict(list)
    for item in items:
        comparisons[item.key.split("@")[0]].append(item)
    size = max(*map(len, comparisons.values()), (len(items) + LIMIT - 1) // LIMIT)
    packets: dict[str, list[Edit]] = {f"{label}{i:02d}": [] for i in range(size)}
    for key in sorted(
        comparisons, key=lambda k: sha256(f"{label}/{k}".encode()).digest()
    ):
        group = sorted(comparisons[key], key=lambda e: e.order(label + " group"))
        choices = sorted(
            packets,
            key=lambda b: (len(packets[b]), sha256(f"{b}/{key}".encode()).digest()),
        )
        for edit, packet in zip(group, choices, strict=False):
            packets[packet].append(edit)
    for name, group in packets.items():
        group.sort(key=lambda e, n=name: e.order(n + " order"))
    return packets


def ballots(path: Path, n: int) -> list[str]:
    """Require every numbered response once, in order."""
    lines = path.read_text(encoding="utf-8").splitlines()
    if len(lines) != n:
        raise ValueError(f"Expected {n} grades for {path}")
    votes: list[str] = []
    for i, line in enumerate(lines, 1):
        tag, mark = line.split()
        if tag != str(i) or mark not in GRADES:
            raise ValueError(f"Invalid ballot for {path} line {i}")
        votes.append(mark)
    return votes


def prepare(items: list[Edit], work: Path, archive: Path, *, collect: bool) -> None:
    """Write the packets or validate completed readings and preserve the grades."""
    work.mkdir(parents=True, exist_ok=True)
    results = {e.code(): [] for e in items}
    for label in NAMES:
        for code, group in chunks(items, label).items():
            display = "".join(
                f"{i}\t{e.before}\t{e.after}\n" for i, e in enumerate(group, 1)
            )
            path = work / f"{code}.tsv"
            if not collect:
                path.write_text(display, encoding="utf-8")
                print(path, len(group))
                continue
            if path.read_text(encoding="utf-8") != display:
                raise ValueError("Incorrect display or order")
            votes = ballots(work / f"{code}.votes", len(group))
            for e, grade in zip(group, votes, strict=True):
                results[e.code()].append(grade)
    if collect:
        archive.write_text(
            "".join(f"{key}\t{a}\t{b}\n" for key, (a, b) in sorted(results.items())),
            encoding="utf-8",
        )


def ratings(path: Path, codes: set[str]) -> dict[str, str]:
    """Verify the complete display inventory before using any archived grades."""
    grades: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        tag, a, b = line.split()
        if tag in grades or not {a, b} <= GRADES:
            raise ValueError("Invalid judgment")
        grades[tag] = a + b
    if codes != grades.keys():
        raise ValueError("Wrong set of judgments")
    print("Reading agreement", sum(a == b for a, b in grades.values()), len(grades))
    return grades


def summarize(votes: list[str]) -> None:
    """Show consensus, individual acceptances and uncertain cases."""
    print(
        "count",
        len(votes),
        "both",
        votes.count("rr"),
        "individual",
        *(sum(grade[i] == "r" for grade in votes) for i in (0, 1)),
        "grade pairs",
        sorted(Counter(votes).items()),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panel", choices=["repeat", "contrast"])
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--prepare", action="store_true")
    mode.add_argument("--gather", action="store_true")
    args = parser.parse_args()
    data = read(OUT / "test.tsv" if args.panel == "repeat" else TEMP / "contrast.tsv")
    dest = HERE / f"{args.panel}.tsv"
    if args.prepare or args.gather:
        prepare(data, TEMP / args.panel, dest, collect=args.gather)
    if not args.prepare:
        summarize(list(ratings(dest, {e.code() for e in data}).values()))
