"""Charge abstentions on all agreed writing requests, including unchanged rows."""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict

from ai.training.movement_letters.compete.judge import READERS
from ai.training.movement_letters.compete.reconsider import HERE, WORK
from ai.training.movement_letters.compete.write import NEW, PANELS, inputs
from ai.training.movement_letters.motions import WORK as MAIN
from ai.training.movement_letters.panels import Reference, project
from ai.training.movement_letters.score import Outcome, count
from ai.training.movement_letters.shorter.discover import WORK as PRIOR
from ai.training.movement_letters.shorter.propose import NEW as SHORT
from ai.training.movement_letters.shorter.score import references as earlier

type Group = dict[str, list[Outcome]]
BASE = {"reject_join": "place_only", "reject_split": "adjacent"}


def references(panel: str) -> dict[str, Reference]:
    """Confirm target eligibility using the two pre-projection decisions."""
    if panel != NEW:
        return earlier(panel)
    data = {}
    with (HERE / "writers.tsv").open(encoding="ascii") as rows:
        for uid, a, b, x, y in map(str.split, rows):
            answer = Reference(x, y)
            if (
                uid in data
                or answer.accepted != (a == b and a != "-")
                or answer.rejected != (a == b == "-")
            ):
                raise ValueError("Mismatched decisions")
            data[uid] = answer
    return data


def previous(panel: str) -> dict[str, tuple[str, str]]:
    """Use the saved old proposals only to check the new control outputs."""
    prior = {}
    if panel == NEW:
        return prior
    if panel != SHORT:
        with (MAIN / f"{panel}.tsv").open(encoding="ascii") as old:
            for row in csv.DictReader(old, delimiter="\t"):
                prior[row["uid"]] = row["nested"], row["given"]
    with (PRIOR / f"{panel}.tsv").open(encoding="ascii") as old:
        for row in csv.DictReader(old, delimiter="\t"):
            prior[row["uid"]] = row["guard"], row["given_guard"]
    return prior


def read(panel: str) -> list[Outcome]:
    """Require all IDs, complete projected inputs and unchanged controls."""
    data = inputs(panel)
    targets = references(panel)
    prior = previous(panel)
    if data.keys() != targets.keys():
        raise ValueError("Different prompt and target IDs")
    results = []
    with (WORK / f"{panel}.tsv").open(encoding="ascii") as file:
        predictions = csv.DictReader(file, delimiter="\t")
        for uid, row in zip(data, predictions, strict=True):
            spelling = "".join(project(data[uid].text))
            if row.pop("uid") != uid or row.pop("source").replace(" ", "") != spelling:
                raise ValueError("Changed prompt")
            if prior and prior[uid] != (row["old"], row["given"]):
                raise ValueError("Changed control")
            end = " ?" if spelling[-1] == "." else " ."
            if any(p is None or (p and not p.endswith(end)) for p in row.values()):
                raise ValueError("Incorrect direction")
            results.append(Outcome(data[uid], row, targets[uid]))
    return results


def sections(panel: str, rows: list[Outcome]) -> tuple[Group, dict[str, int]]:
    """Keep the two end marks apart and the new request conditions separate."""
    groups: Group = defaultdict(list)
    available: dict[str, int] = {}
    if panel == NEW:
        with (READERS / "selection.tsv").open(encoding="ascii") as ids:
            for q, line in zip(rows, ids, strict=True):
                uid, k, n = line.split()
                if uid != q.item.uid or available.setdefault(k, int(n)) != int(n):
                    raise ValueError("Selection changed")
                groups[k].append(q)
    else:
        for q in rows:
            direction = "ask" if q.item.text[-1] == "." else "tell"
            key = q.item.owner + "_" + direction if panel == "transfer" else direction
            groups[key].append(q)
    return groups, available


def report(panels: list[str]) -> None:
    """Make paired comparisons and reweight new groups by their actual supply."""
    with (WORK / "scores.tsv").open("w", encoding="ascii") as out:
        head: list[str] = []
        totals: dict[str, defaultdict[str, float]] = defaultdict(
            lambda: defaultdict(float)
        )
        for panel in panels:
            groups, sizes = sections(panel, read(panel))
            for k, batch in sorted(groups.items()):
                base = BASE.get(k, "old")
                for method in batch[0].proposals:
                    stats = count(batch, method, base)
                    if not head:
                        head = list(stats)
                        print(
                            "panel",
                            "group",
                            "method",
                            "base",
                            *head,
                            sep="\t",
                            file=out,
                        )
                    print(panel, k, method, base, *stats.values(), sep="\t", file=out)
                    if panel != NEW:
                        continue
                    for key, value in count(batch, method, "old").items():
                        totals[method][key] += value * sizes[k] / len(batch)
        for method, values in totals.items():
            print(
                NEW,
                "weighted",
                method,
                "old",
                *(f"{values[k]:.2f}" for k in head),
                sep="\t",
                file=out,
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panels", nargs="+", choices=PANELS)
    report(parser.parse_args().panels)
