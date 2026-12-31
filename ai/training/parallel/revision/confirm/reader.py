"""Read twelve authors and prepare blinded checks of a lexical assignment."""

from __future__ import annotations

import argparse
from collections import Counter
from itertools import batched
from pathlib import Path

from ai.training.parallel.revision.contrast.reading import Item, digest

HERE = Path(__file__).parent
BLIND = Path("tmp/symbols/parallel/revision/confirm/blind")
AUTHORS = [
    "barracks",
    "books",
    "concert",
    "courtesy",
    "debate",
    "farm",
    "forest",
    "hospital",
    "law",
    "manor",
    "merchant",
    "ocean",
]
GRADES = HERE / "grades.tsv"


def items() -> list[Item]:
    """Keep every prompt in file order."""
    results = []
    for name in AUTHORS:
        source = (HERE / (name + ".tsv")).read_text().splitlines()
        if len(source) != 10:
            raise ValueError(name)
        for j, line in enumerate(source, 1):
            a, b, c, d, text = line.split("\t")
            results.append(Item(f"{name}{j:02}", (a, b, c, d), text))
    return results


def prompt(q: Item, new: int) -> str:
    """Use identical report forms, counterbalancing which label appears first."""
    history = [
        f"The tag is Valo. {q.line(0)} The entry reads Mino for Valo.",
        f"The tag is Kera. {q.line(1)} The entry reads Reno for Kera.",
    ]
    if (AUTHORS.index(q.name[:-2]) + int(q.name[-2:])) % 2:
        history.reverse()
    return " ".join([*history, f"The tag is Zoro. {q.line(new)} The entry reads"])


def packetize(*, gather: bool) -> None:
    """Present opposite pairings to two teams of readers and reconcile their codes."""
    BLIND.mkdir(parents=True, exist_ok=True)
    data = items()
    grades = {q.name: "" for q in data}
    for team in ("a", "b"):
        ordered = sorted(data, key=lambda q, k=team: digest(k + q.name))
        for n, group in enumerate(batched(ordered, 24)):
            names = []
            lines = []
            for j, q in enumerate(group, 1):
                left = digest("left" + q.name)[0] < "8"
                right = (digest("right" + q.name)[0] < "8") != (team == "b")
                seq = (int(left), 1 - left, 2 + right, 3 - right)
                names.append((q.name, "L" if left == right else "R"))
                lines.extend((f"Item {j}", *(q.line(i) for i in seq), ""))
            path = BLIND / f"{team}{n}.txt"
            display = "\n".join(lines)
            if not gather:
                path.write_text(display)
                continue
            if path.read_text() != display:
                raise ValueError("Changed display")
            codes = "".join(path.with_suffix(".ratings").read_text().split())
            if set(codes) - set("LRU"):
                raise ValueError(path)
            for code, (name, key) in zip(codes, names, strict=True):
                grades[name] += "U" if code == "U" else "F" if code == key else "R"
    if gather:
        GRADES.write_text(
            "".join(f"{name}\t{value}\n" for name, value in grades.items())
        )
        print(Counter(grades.values()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=("make", "gather"))
    packetize(gather=parser.parse_args().task == "gather")
