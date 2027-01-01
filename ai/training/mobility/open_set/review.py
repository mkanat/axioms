"""Keep both independent ballots and reconcile split decisions."""

from __future__ import annotations

import csv

from .generate import HERE, WORK, digest


def ballots(name: str, n: int) -> str:
    """Validate block numbers and ballot lengths."""
    labels = ""
    for j, s in enumerate((WORK / name).read_text().splitlines()):
        num, *chunks = s.split()
        block = "".join(chunks)
        if (
            int(num) != j
            or len(block) != min(10, n - 10 * j)
            or set(block) - set("PFU")
        ):
            raise ValueError((name, j, s))
        labels += block
    if len(labels) != n:
        raise ValueError(name)
    return labels


def collect(prefix: str = "") -> None:
    """Join decisions by packet line ID. Never inspect the producing method."""
    votes = []
    packet = prefix or "p"
    for i in range(3 if prefix else 6):
        lines = (WORK / f"{packet}{i}.blind").read_text().splitlines()
        a, b = (ballots(prefix + x + str(i), len(lines)) for x in "ab")
        for j, (s, x, y) in enumerate(zip(lines, a, b, strict=True)):
            label, text = s.split(" ", 1)
            if label != f"{j // 10:03}.{j % 10}":
                raise ValueError(label)
            votes.append((digest(text)[:16], f"{i}{j:03}", x, y))
    lead = {s[:4]: s[4:] for s in (WORK / (prefix + "lead")).read_text().split()}
    with (HERE / (prefix + "votes.tsv")).open("w", encoding="utf-8") as f:
        print("id", "item", "a", "b", "final", sep="\t", file=f)
        for k, item, x, y in votes:
            grade = x if x == y else lead[item]
            if grade not in {"P", "F", "U"}:
                raise ValueError(item)
            print(k, item, x, y, grade, sep="\t", file=f)


def table(name: str) -> list[dict[str, str]]:
    """Load checked-in records."""
    with (HERE / name).open(encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


if __name__ == "__main__":
    collect()
