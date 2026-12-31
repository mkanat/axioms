"""Obtain a separate reading of the source alone for each assigned role."""

from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256
from itertools import groupby
from typing import TYPE_CHECKING, NamedTuple

from ai.training.editions.write.repeat.roles.twins.run import prompts
from ai.training.editions.write.repeat.roles.twins.verify import DATA, HERE

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

ROOT = DATA / "blind"
VOTES = HERE / "ballots.tsv"


def salt(s: str) -> str:
    """Assign fixed orders without exposing author or role."""
    return sha256(("position|" + s).encode()).hexdigest()


class Packet(NamedTuple):
    """The address, masked identifier and source for one judgment."""

    file: str
    token: str
    key: str
    source: str


def assignments() -> Iterator[Packet]:
    """Separate both members of each contrast across two rounds of six sessions."""
    units = list(prompts("matched"))
    for r in ("a", "b"):
        order = sorted(range(len(units) // 2), key=lambda i: salt(f"{r} {i}"))
        stage = []
        for j, i in enumerate(order):
            swap = int(salt(f"position {r} {i}")[-1], 16) % 2
            for k in range(2):
                p = units[2 * i + k]
                code = salt(r + p.key)[:12]
                group = (j + 3 * (k ^ swap)) % 6
                stage.append(Packet(f"{r}{group}", code, p.key, " ".join(p.source)))
        yield from sorted(stage)


def entries() -> list[Packet]:
    """Check that each code and source belongs to the expected number of packets."""
    a = list(assignments())
    if len(a) != 288 or len({p.token for p in a}) != len(a):
        raise ValueError("Repeated code")
    if set(Counter(p.key for p in a).values()) != {2}:
        raise ValueError("Missing judgment")
    for _, group in groupby(a, lambda p: p.file):
        labels = {p.key[:-1] for p in group}
        if len(labels) != 24:
            raise ValueError("Both members visible together")
    return a


def prepare() -> None:
    """Write just the source instruction and a masked code."""
    ROOT.mkdir(parents=True, exist_ok=True)
    for name, group in groupby(entries(), lambda p: p.file):
        with (ROOT / f"{name}.txt").open("w", encoding="utf-8") as f:
            for p in group:
                print(p.token, p.source, sep="\t", file=f)


def parse(file: Path, group: list[Packet]) -> dict[str, str]:
    """Require exactly one judgment for each instruction in the original order."""
    lines = file.read_text(encoding="utf-8").splitlines()
    values = {}
    for line, p in zip(lines, group, strict=True):
        code, v = line.split("\t")
        if code != p.token or v not in {"S", "O", "U"}:
            raise ValueError(f"Invalid judgment for {p.token}")
        values[p.token] = v
    return values


def gather() -> None:
    """Keep all the masked results with no revision."""
    answers = {}
    for name, group in groupby(entries(), lambda p: p.file):
        answers.update(parse(ROOT / f"{name}.votes", list(group)))
    with VOTES.open("w", encoding="utf-8") as f:
        for code, v in answers.items():
            print(code, v, sep="\t", file=f)


def valid() -> set[str]:
    """Retain only the contrasts where all four judgments match the assigned roles."""
    a = entries()
    answers = parse(VOTES, a)
    counts = Counter(p.key[:-1] for p in a if answers[p.token] == p.key[-1].upper())
    return {k for k, v in counts.items() if v == 4}


def summary() -> None:
    """Summarize the masked judgments by intended role and jointly by contrast."""
    a = entries()
    labels = parse(VOTES, a)
    outcomes = Counter((p.key[-1].upper(), labels[p.token]) for p in a)
    print("intended", "S", "O", "U", sep="\t")
    for role in ("S", "O"):
        print(role, *(outcomes[(role, k)] for k in ("S", "O", "U")), sep="\t")
    print("confirmed", len(valid()), sep="\t")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare", "gather", "summary"])
    actions = {"prepare": prepare, "gather": gather, "summary": summary}
    actions[parser.parse_args().action]()
