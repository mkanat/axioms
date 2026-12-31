"""Replay exact matches to blind rewrites, charging all missed opportunities."""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.movement_letters.motions import WORK
from ai.training.movement_letters.panels import PANELS, Reference, items, load, project
from ai.training.movement_letters.sample import KEY, sample

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

    from ai.training.questions.panel import Item


class Outcome(NamedTuple):
    """One request, all proposed changes and an independent target."""

    item: Item
    proposals: dict[str, str]
    target: Reference

    def hit(self, method: str, *, spaces: bool = False) -> bool:
        """Require every letter including End, optionally requiring all cuts."""
        answer = self.proposals[method]
        if not self.target.accepted or not answer:
            return False
        result = Reference.answer(tuple(answer.split()))
        return (
            self.target.word == result.word
            if spaces
            else self.target.string == result.string
        )


def read(panel: str) -> list[Outcome]:
    """Require every ID, unchanged input letters and the correct direction."""
    targets = load(panel)
    requests = items(panel)
    results = []
    with (WORK / f"{panel}.tsv").open(encoding="ascii") as rows:
        records = csv.DictReader(rows, delimiter="\t")
        for uid, row in zip(requests, records, strict=True):
            if row.pop("uid") != uid or not all(
                isinstance(s, str) for s in row.values()
            ):
                raise ValueError("Mismatched input or missing field")
            body = "".join(project(requests[uid].text))
            finish = "?" if body[-1] == "." else "."
            for name, response in row.items():
                if name in {"source", "revised"}:
                    if response.replace(" ", "") != body:
                        raise ValueError("Changed input letters")
                elif response and not response.endswith(finish):
                    raise ValueError("Incorrect final mark")
            results.append(Outcome(requests[uid], row, targets[uid]))
    return results


def hits(rows: Sequence[Outcome], name: str, *, spaces: bool) -> set[str]:
    """Count once per ID, treating abstentions as failures."""
    return {q.item.uid for q in rows if q.hit(name, spaces=spaces)}


def count(rows: Sequence[Outcome], method: str, base: str) -> dict[str, int]:
    """Accumulate conservative exact and error counts and paired gains."""
    accepted = [q for q in rows if q.target.accepted]
    rejected = [q for q in rows if q.target.rejected]
    answer = {
        "all": len(rows),
        "offered": sum(bool(q.proposals[method]) for q in rows),
        "agreed": len(accepted),
        "attempted": sum(bool(q.proposals[method]) for q in accepted),
        "declined": len(rejected),
        "false_offer": sum(bool(q.proposals[method]) for q in rejected),
    }
    for spaces, key in ((False, "letters"), (True, "words")):
        proposed = hits(accepted, method, spaces=spaces)
        reference = hits(accepted, base, spaces=spaces)
        answer[key] = len(proposed)
        answer[key + "_gain"] = len(proposed - reference)
        answer[key + "_loss"] = len(reference - proposed)
    return answer


def strata(panel: str, data: list[Outcome]) -> Iterator[tuple[str, list[Outcome], str]]:
    """Count disjoint directions or the five prespecified conditions."""
    groups: dict[str, list[Outcome]] = defaultdict(list)
    labels = sample() if panel == KEY else {}
    if panel == KEY:
        controls = {
            "nested": "across",
            "across": "extend",
            "role": "close",
            "shared": "inferred",
            "neither": "inferred",
        }
        for q in data:
            label = labels[q.item.uid]
            groups[label].append(q)
        for label, base in controls.items():
            yield label, groups[label], base
    for q in data:
        name = "ask" if q.item.text[-1] == "." else "tell"
        if panel == "transfer":
            name = q.item.owner + "_" + name
        elif panel == KEY:
            name = labels[q.item.uid] + "_" + name
        groups[name].append(q)
    for k, batch in sorted(groups.items()):
        if panel != KEY or "_" in k:
            yield k, batch, "inferred"


def report(panel: str) -> None:
    """List rates per method and a reproducible paired comparison for each cohort."""
    data = read(panel)
    table: list[dict[str, int | str]] = []
    for label, rows, base in strata(panel, data):
        for name in rows[0].proposals:
            if name in {"source", "revised"}:
                continue
            table.append(
                {
                    "cohort": label,
                    "method": name,
                    "compared_to": base,
                    **count(rows, name, base),
                }
            )
    path = WORK / f"{panel}-scores.tsv"
    with path.open("w", encoding="ascii", newline="") as out:
        writer = csv.DictWriter(
            out, list(table[0]), delimiter="\t", lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(table)
    print(path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panels", nargs="+", choices=PANELS)
    for split in parser.parse_args().panels:
        report(split)
