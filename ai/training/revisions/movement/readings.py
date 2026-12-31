"""Check response completeness, exact agreement and matched decisions in blinded readings."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from itertools import product, starmap
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.movement.panel import PAIRS, READERS, SINGLES, Key
from ai.training.revisions.movement.run import Experiment

if TYPE_CHECKING:
    from collections.abc import Iterator

VALUES = "YN?"
DIMENSIONS = ("flow", "claim", "joint")
type Scores = tuple[str, str]


class Record(NamedTuple):
    """The two readings of one proposed passage."""

    key: Key
    pair: str
    one: Scores
    two: Scores

    def response(self, column: int) -> Scores:
        """Joint approval requires both readable construction and unchanged assertion."""

        def answer(s: Scores) -> str:
            if column < 2:
                return s[column]
            return "N" if "N" in s else "?" if "?" in s else "Y"

        return answer(self.one), answer(self.two)


def ballots(folder: Path, reader: str) -> dict[Key, Scores]:
    """Require one complete opinion per displayed item. Notes can remain private."""
    keys = list(
        starmap(
            Key, json.loads((folder / f"{reader}.json").read_text(encoding="ascii"))
        )
    )
    output: dict[Key, Scores] = {}
    with (folder / f"{reader}.txt").open(encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            i, flow, claim, *_ = line.split()
            if not 1 <= int(i) <= len(keys):
                raise ValueError("Unknown item number")
            k = keys[int(i) - 1]
            if k in output or flow not in set(VALUES) or claim not in set(VALUES):
                raise ValueError("Repeated or malformed ballot")
            output[k] = (flow, claim)
    if len(output) != len(keys):
        raise ValueError(
            f"{reader} has {len(output)} responses to {len(keys)} passages"
        )
    return output


def records(folder: Path) -> Iterator[Record]:
    """Require independent readers for each of the two opposing packets."""
    answers = {reader: ballots(folder, reader) for reader in READERS}
    checked: dict[Key, str] = {}
    for packet in "pq":
        a, b = answers[packet + "1"], answers[packet + "2"]
        if a.keys() != b.keys():
            raise ValueError("Readers saw different items")
        for key in sorted(a):
            if key in checked:
                raise ValueError("Repeated proposal")
            checked[key] = packet
            yield Record(key, packet, a[key], b[key])
    for k, packet in checked.items():
        if k.group in PAIRS:
            other = k._replace(primary=not k.primary)
            if other not in checked or checked[other] == packet:
                raise ValueError("Paired proposals require different reader packets")
        elif k.group not in SINGLES or not k.primary:
            raise ValueError("Invalid single proposal")


def write(data: list[Record], output: Path) -> None:
    """Disclose the ratings with source coordinates, but no full quoted passages."""
    with output.with_suffix(".readers.tsv").open("w", encoding="ascii") as f:
        print(
            "panel",
            "page",
            "old_row",
            "start",
            "primary",
            "readers",
            "flow1",
            "claim1",
            "flow2",
            "claim2",
            sep="\t",
            file=f,
        )
        for t in sorted(data):
            print(*t.key, t.pair, *t.one, *t.two, sep="\t", file=f)
    cells = ["".join(item) for item in product(VALUES, repeat=2)]
    with output.with_suffix(".agreement.tsv").open("w", encoding="ascii") as f:
        print("panel", "primary", "criterion", "n", "agree", *cells, sep="\t", file=f)
        for group, primary in sorted({(s.key.group, s.key.primary) for s in data}):
            for i, metric in enumerate(DIMENSIONS):
                votes = Counter(
                    "".join(x.response(i))
                    for x in data
                    if x.key.group == group and x.key.primary == primary
                )
                agreement = sum(votes[k + k] for k in VALUES)
                print(
                    group,
                    primary,
                    metric,
                    votes.total(),
                    agreement,
                    *(votes[k] for k in cells),
                    sep="\t",
                    file=f,
                )


def matched(data: list[Record], output: Path) -> None:
    """Require both masked readers to approve a proposed alternative."""
    lookup = {s.key: s for s in data}
    with output.with_suffix(".paired.tsv").open("w", encoding="ascii") as f:
        print(
            "panel",
            "criterion",
            "n",
            "primary",
            "alternate",
            "both",
            "neither",
            sep="\t",
            file=f,
        )
        for group in PAIRS:
            for i, metric in enumerate(DIMENSIONS):
                choices: Counter[tuple[bool, bool]] = Counter()
                for s in data:
                    if s.key.group == group and s.key.primary:
                        other = lookup[s.key._replace(primary=False)]
                        choices[
                            (
                                s.response(i) == ("Y", "Y"),
                                other.response(i) == ("Y", "Y"),
                            )
                        ] += 1
                print(
                    group,
                    metric,
                    choices.total(),
                    choices[(True, False)],
                    choices[(False, True)],
                    choices[(True, True)],
                    choices[(False, False)],
                    sep="\t",
                    file=f,
                )


def saved(path: Path, folder: Path) -> list[Record]:
    """Replay the recorded decisions, verifying the source and treatment assignments."""
    expected = set()
    for reader in READERS:
        key = (folder / f"{reader}.json").read_text(encoding="ascii")
        expected.update((reader[0], Key(*k)) for k in json.loads(key))
    data = []
    with path.open(encoding="ascii") as f:
        next(f)
        for line in f:
            g, page, row, at, flag, pkt, a, b, c, d = line.split()
            k = Key(g, int(page), int(row), int(at), flag == "True")
            expected.remove((pkt, k))
            if flag not in {"True", "False"} or {a, b, c, d} - set(VALUES):
                raise ValueError("Malformed saved record")
            data.append(Record(k, pkt, (a, b), (c, d)))
    if expected:
        raise ValueError("Missing saved ratings")
    return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", choices=("dev", "test"), default="dev")

    parser.add_argument("--saved", type=Path)
    a = parser.parse_args()
    root = Experiment("leads", a.split).directory.parent
    directory = root / f"{a.split}.reading"
    replies = saved(a.saved, directory) if a.saved else list(records(directory))
    write(replies, root / a.split)
    matched(replies, root / a.split)
