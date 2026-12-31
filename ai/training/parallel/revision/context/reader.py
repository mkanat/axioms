"""Run two independent checks of each proposed pair of readings."""

from __future__ import annotations

import argparse
from collections import Counter
from itertools import batched
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.parallel.revision.context.probe import read
from ai.training.parallel.revision.contrast.reading import digest

if TYPE_CHECKING:
    from ai.training.parallel.revision.context.probe import Case

HERE = Path(__file__).parent
BLIND = Path("tmp/symbols/parallel/revision/context/blind")
AUTHORS = ["a", "b", "c", "def", "ghij", "kl", "mn", "op", "qr", "s", "tuv", "wxyz"]
GRADES = HERE / "grades.tsv"


def panel() -> dict[str, Case]:
    """Retain all 96 cases from the independent panel."""
    result = {}
    for name in AUTHORS:
        body = read(HERE / f"{name}.tsv")
        if len(body) != 8:
            raise ValueError(name)
        for n, item in enumerate(body, 1):
            result[f"{name}{n}"] = item
    return result


def check(*, gather: bool) -> None:
    """Present each item twice, reversing the pairing and independently shuffling."""
    BLIND.mkdir(parents=True, exist_ok=True)
    data = panel()
    grades = dict.fromkeys(data, "")
    for team in ("a", "b"):
        rows = sorted(data, key=lambda t, k=team: digest(k + t))
        for n, group in enumerate(batched(rows, 24)):
            lines = []
            true = []
            for j, k in enumerate(group, 1):
                q = data[k]
                labels = [q.a, q.b]
                sentences = [q.one, q.two]
                reverse = digest("flip" + k)[0] < "8"
                turns = (digest("swap" + k)[0] < "8") != (team == "b")
                if reverse:
                    labels.reverse()
                if turns:
                    sentences.reverse()
                lines.extend((f"{j}. {q.noun}", *labels, *sentences, ""))
                true.append("L" if reverse == turns else "R")
            path = BLIND / f"{team}{n}.txt"
            packet = "\n".join(lines)
            if not gather:
                path.write_text(packet)
                continue
            if path.read_text() != packet:
                raise ValueError("Packet changed")
            marks = "".join(path.with_suffix(".ratings").read_text().split())
            if set(marks) - set("LRU"):
                raise ValueError(path)
            for key, answer, expected in zip(group, marks, true, strict=True):
                grades[key] += (
                    "U" if answer == "U" else "F" if answer == expected else "R"
                )
    if gather:
        GRADES.write_text("".join(f"{k}\t{v}\n" for k, v in grades.items()))
        print(Counter(grades.values()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=("make", "gather"))
    check(gather=parser.parse_args().task == "gather")
