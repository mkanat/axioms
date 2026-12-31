"""Prepare independent reading packets and reconcile randomized directions."""

from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256
from itertools import batched
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).parent
BLIND = Path("tmp/symbols/parallel/revision/contrast/blind")
GRADES = HERE / "grades.tsv"
SOURCES = [
    "artists",
    "families",
    "meals",
    "public",
    "school",
    "trades",
    "travel",
    "weather",
]


def digest(text: str) -> str:
    """Fix a shuffle without revealing outcomes or ordering by vocabulary."""
    return sha256(text.encode()).hexdigest()


class Item(NamedTuple):
    """Four alternative Masses and the single surrounding observation."""

    name: str
    words: tuple[str, str, str, str]
    sentence: str

    def line(self, i: int) -> str:
        """Display one complete observation."""
        return self.sentence.replace("~", self.words[i])


def items() -> list[Item]:
    """Load all eight authors, regardless of reader judgments."""
    rows = []
    for name in SOURCES:
        lines = (HERE / (name + ".tsv")).read_text().splitlines()
        if len(lines) != 12:
            raise ValueError(name)
        for n, line in enumerate(lines, 1):
            a, b, c, d, text = line.split("\t")
            rows.append(Item(f"{name}{n:02}", (a, b, c, d), text))
    return rows


def packets() -> dict[str, list[tuple[Item, bool, bool]]]:
    """Shuffle separately into two teams and invert assignment for the second."""
    result = {}
    for team in ("a", "b"):
        ordered = sorted(items(), key=lambda t, k=team: digest(k + t.name))
        for n, block in enumerate(batched(ordered, 24)):
            packet = []
            for t in block:
                first = digest("first" + t.name)[0] < "8"
                second = digest("second" + t.name)[0] < "8"
                packet.append((t, first != (team == "b"), second))
            result[f"{team}{n}"] = packet
    return result


def make() -> None:
    """Export anonymous lines, with one grading packet per reader."""
    BLIND.mkdir(parents=True, exist_ok=True)
    for key, batch in packets().items():
        lines = []
        for n, (item, first, second) in enumerate(batch, 1):
            order = [int(first), int(not first), 2 + second, 3 - second]
            lines.extend([f"Item {n}", *(item.line(i) for i in order), ""])
        (BLIND / (key + ".txt")).write_text("\n".join(lines))


def gather() -> None:
    """Read independent labels and undo both permutations."""
    results = {t.name: "" for t in items()}
    for key, batch in packets().items():
        path = BLIND / (key + ".ratings")
        codes = "".join(path.read_text().split())
        if set(codes) - set("LRU"):
            raise ValueError(path)
        for (item, first, second), code in zip(batch, codes, strict=True):
            expected = "L" if first == second else "R"
            letter = "U" if code == "U" else "F" if code == expected else "R"
            results[item.name] += letter
    data = "".join(f"{name}\t{value}\n" for name, value in results.items())
    GRADES.write_text(data)
    print(Counter(results.values()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=("make", "gather"))
    if parser.parse_args().task == "make":
        make()
    else:
        gather()
