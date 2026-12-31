"""Score whole questions and put each blind sample back in proportion."""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict

from ai.training.movement_letters.panels import Reference, load, project
from ai.training.movement_letters.score import Outcome, count
from ai.training.movement_letters.score import read as earlier
from ai.training.movement_letters.shorter.discover import HERE, WORK
from ai.training.movement_letters.shorter.draw import READERS
from ai.training.movement_letters.shorter.propose import NEW, SAMPLES, requests

type Size = dict[str, tuple[str, int]]
BASE = {
    "inside": "edge",
    "joined": "first",
    "near": "raw",
    "retained": "matrix",
    "rivals": "next",
}


def selection() -> Size:
    """Read the fixed condition and supply for each sampled item."""
    with (READERS / "selection.tsv").open(encoding="ascii") as rows:
        return {uid: (label, int(n)) for uid, label, n in map(str.split, rows)}


def references(panel: str) -> dict[str, Reference]:
    """Authenticate agreement against the old and new writer digests."""
    if panel != NEW:
        return load(panel)
    refs = {}
    with (HERE / "writers.tsv").open(encoding="ascii") as rows:
        for uid, left, right, x, y in map(str.split, rows):
            answer = Reference(x, y)
            if (
                uid in refs
                or answer.accepted != (left == right and left != "-")
                or answer.rejected != (left == right == "-")
            ):
                raise ValueError("Unverified reference")
            refs[uid] = answer
    if list(refs) != list(selection()):
        raise ValueError("Missing or reordered references")
    return refs


def read(panel: str) -> list[Outcome]:
    """Require one output field per procedure on every original request."""
    refs = references(panel)
    rows = requests(panel)
    prior = {q.item.uid: q.proposals for q in earlier(panel)} if panel != NEW else {}
    result = []
    with (WORK / f"{panel}.tsv").open(encoding="ascii") as log:
        records = csv.DictReader(log, delimiter="\t")
        keys = records.fieldnames
        if not keys or len(set(keys)) != len(keys):
            raise ValueError("Duplicate fields")
        for uid, proposals in zip(rows, records, strict=True):
            if proposals.pop("uid") != uid or proposals.pop("source").replace(
                " ", ""
            ) != "".join(project(rows[uid].text)[:-1]):
                raise ValueError("Prompt changed")
            if any(
                s is None or (s and not s.endswith(" ?")) for s in proposals.values()
            ):
                raise ValueError("Expected questions")
            if prior and any(
                proposals[k] != prior[uid][k] for k in ("nested", "given")
            ):
                raise ValueError("Earlier comparison changed")
            result.append(Outcome(rows[uid], proposals, refs[uid]))
    return result


def strata(
    panel: str, data: list[Outcome]
) -> tuple[dict[str, list[Outcome]], dict[str, int]]:
    """Keep transfer sources apart and each oversampled condition separate."""
    sizes = {}
    sections: dict[str, list[Outcome]] = defaultdict(list)
    groups = selection() if panel == NEW else {}
    for q in data:
        label = "ask"
        if panel == "transfer":
            label = q.item.owner
        if panel == NEW:
            label, n = groups[q.item.uid]
            if sizes.setdefault(label, n) != n:
                raise ValueError("Different sizes")
        sections[label].append(q)
    return sections, sizes


def report(panels: list[str]) -> None:
    """Re-estimate all changes with one weight for each preselected group."""
    with (WORK / "scores.tsv").open("w", encoding="ascii") as target:
        fields: list[str] = []
        totals: dict[str, defaultdict[str, float]] = defaultdict(
            lambda: defaultdict(float)
        )
        for panel in panels:
            data = read(panel)
            groups, sizes = strata(panel, data)
            for label, batch in sorted(groups.items()):
                base = BASE.get(
                    label, "pool" if label.startswith("alternate-") else "nested"
                )
                for name in data[0].proposals:
                    values = count(batch, name, base)
                    if not fields:
                        fields = list(values)
                        print(
                            "panel",
                            "group",
                            "method",
                            "compared_to",
                            *fields,
                            sep="\t",
                            file=target,
                        )
                    print(
                        panel,
                        label,
                        name,
                        base,
                        *values.values(),
                        sep="\t",
                        file=target,
                    )
                    if panel != NEW:
                        continue
                    for k, n in count(batch, name, "nested").items():
                        totals[name][k] += sizes[label] * n / len(batch)
        for name, scores in totals.items():
            print(
                NEW,
                "weighted",
                name,
                "nested",
                *(f"{scores[k]:.2f}" for k in fields),
                sep="\t",
                file=target,
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panels", nargs="+", choices=SAMPLES)
    report(parser.parse_args().panels)
