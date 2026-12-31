"""Check changes of length, later revisions and results by contributor."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.rephrase.compose import METHODS
from ai.training.rephrase.exchanges import DATA, OUT, Words
from ai.training.rephrase.score import references, results, rows
from ai.training.rephrase.study import parse

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.rephrase.score import Panels, Row

SINGLE = ("free", "free_count", "free_other", "case_coverage", "optional_global")


def read(panel: str, source: dict[int, Row]) -> Iterator[tuple[Row, dict[str, str]]]:
    """Match source utterances to both tables of edits by original row."""
    with (OUT / f"{panel}.combined").open(encoding="utf-8") as stream:
        names = next(stream).split()
        if tuple(names) != METHODS:
            raise ValueError("Changed rules")
        for (row, fields), line in zip(results(panel, source), stream, strict=True):
            fields.update(zip(names, line.rstrip("\n").split("\t"), strict=True))
            yield row, fields


def decode(row: Row, fields: dict[str, str]) -> dict[str, Words]:
    """Give a second edit the visible text after a first revision."""
    table: dict[str, Words] = {}
    for name in SINGLE + METHODS:
        initial = (
            row.text
            if name in {*SINGLE, "either", "dominant"}
            else table.get("either", ())
        )
        if fields[name] != "-":
            table[name] = parse(initial, fields[name])[0].apply(initial)
        elif name == "repeat" and initial:
            table[name] = initial
    return table


def owners(panel: str, source: dict[int, Row]) -> Panels:
    """Separate direct links by recorded contributor without using them to predict."""
    groups: Panels = {}
    with (DATA / f"{panel}.links").open(encoding="utf-8") as f:
        for line in f:
            i, j, direct, _ = map(int, line.split())
            a, b = source[i], source[j]
            if a.plain == b.plain or not direct:
                continue
            name = "both" if a.owner == b.owner == "CK" else "else"
            labels = [name]
            if a.owner != b.owner:
                labels.append("cross")
            elif a.owner != "CK":
                labels.append("same")
            for label in labels:
                t = groups.setdefault(label, defaultdict[(int, set[Words])](set))
                t[i].add(b.text)
                t[j].add(a.text)
    return groups


def analyze(panel: str) -> None:
    """Include every row with a qualifying link and check position controls."""
    source = {r.uid: r for r in rows(panel)}
    panels = references(panel, source) | owners(panel, source)
    correct: dict[str, dict[str, set[int]]] = {k: defaultdict(set) for k in panels}
    changes: Counter[str] = Counter()
    output = OUT / f"{panel}.twice"
    with output.open("w", encoding="utf-8") as sample:
        for row, fields in read(panel, source):
            alternatives = decode(row, fields)
            changes.update(alternatives.keys())
            if "second" in alternatives:
                changes["unchanged"] += row.text == alternatives["second"]
                changes["different"] += alternatives["second"] != alternatives.get(
                    "fixed"
                )
                changes["active"] += fields["repeat"] != "-"
            for label, target in panels.items():
                if row.uid not in target:
                    continue
                goals = target[row.uid]
                for name, proposal in alternatives.items():
                    if proposal not in goals:
                        continue
                    correct[label][name].add(row.uid)
                    if label.endswith("_all") and name == "second":
                        print(
                            label,
                            row.uid,
                            row.owner,
                            " ".join(row.text),
                            " ".join(alternatives["either"]),
                            " ".join(proposal),
                            int(proposal == alternatives.get("fixed")),
                            int(fields["repeat"] != "-"),
                            sep="\t",
                            file=sample,
                        )
    print(dict(changes))
    print("target", "rows", *SINGLE, *METHODS, sep="\t")
    for label, target in sorted(panels.items()):
        hits = correct[label]
        print(
            label,
            len(target),
            *(len(hits[name]) for name in SINGLE + METHODS),
            sep="\t",
        )
    for label in ("D_all", "I_all", "D_exchange", "D_other", "D_wide", "I_wide"):
        hits = correct[label]
        for method, other in (
            ("second", "fixed"),
            ("repeat", "either"),
            ("free", "case_coverage"),
            ("free", "free_count"),
            ("either", "free"),
        ):
            one, two = hits[method], hits[other]
            print(
                label,
                method,
                other,
                "gain",
                len(one - two),
                "loss",
                len(two - one),
                "both",
                len(one & two),
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panel", choices=["dev", "test"])
    analyze(parser.parse_args().panel)
