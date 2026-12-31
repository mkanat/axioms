"""Measure literal evidence for successful transfers and inspect exact controls."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.rephrase.exchanges import END, OUT, START, anchors
from ai.training.rephrase.score import references, results, rows
from ai.training.rephrase.study import parse
from ai.training.rephrase.transfer import RULES

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.rephrase.exchanges import Observation, Words
    from ai.training.rephrase.score import Row


def more(panel: str) -> Iterator[dict[str, str]]:
    """Open the additional proposals and require the full set of controls."""
    with (OUT / f"{panel}.families").open(encoding="utf-8") as stream:
        names = next(stream).split()
        if tuple(names) != RULES:
            raise ValueError("Changed controls")
        for line in stream:
            yield dict(zip(names, line.rstrip("\n").split("\t"), strict=True))


def location(row: Row, field: str) -> Observation:
    """Recover both neighbors around one successful interval exchange."""
    edit = parse(row.text, field)[0]
    left = row.text[edit.at - 1] if edit.at else START
    end = edit.at + len(edit.old)
    right = row.text[end] if end < len(row.text) else END
    return left, edit.old, edit.new, right


def novelty(
    cases: dict[tuple[str, int], Observation], source: dict[int, Row], panel: str
) -> None:
    """Check every new placement independently of the rest of its source row."""
    wanted = {y for _, _, y, _ in cases.values()}
    occupied: dict[Words, set[tuple[str, str]]] = defaultdict(set)
    before: dict[Words, set[str]] = defaultdict(set)
    after: dict[Words, set[str]] = defaultdict(set)
    with (OUT / "recipient.tsv").open(encoding="utf-8") as stream:
        for line in stream:
            name, left, right = line.rstrip("\n").split("\t")
            target = tuple(name.split())
            if target in wanted:
                occupied[target].add((left, right))
                before[target].add(left)
                after[target].add(right)
    joint = {key for key, _ in anchors()}
    count: dict[str, Counter[str]] = defaultdict(Counter)
    with (OUT / f"{panel}.origins").open("w", encoding="utf-8") as log:
        for (tag, uid), (left, x, y, right) in cases.items():
            label = "shared"
            if (left, min(x, y), max(x, y), right) not in joint:
                label = "other_frame"
            if (left, right) not in occupied[y]:
                if label == "shared":
                    raise ValueError("Missing placement")
                missing = (left not in before[y]) + (right not in after[y])
                label = f"fresh_{missing}"
            count[tag][label] += 1
            s = source[uid]
            print(
                tag,
                uid,
                s.owner,
                label,
                " ".join(s.text),
                left,
                " ".join(x),
                " ".join(y),
                right,
                file=log,
                sep="\t",
            )
    for tag, details in count.items():
        print(tag, details.total(), dict(details))


def audit(panel: str) -> None:
    """Count exact matches before making any claims about their source."""
    source = {r.uid: r for r in rows(panel)}
    targets = references(panel, source)
    labels = ("D_exchange", "D_letter", "D_other", "I_exchange", "I_letter", "I_other")
    methods = ("free", "case_coverage", *RULES)
    hits: dict[str, Counter[str]] = defaultdict(Counter)
    answered: Counter[str] = Counter()
    fresh: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    cases: dict[tuple[str, int], Observation] = {}
    for (row, fields), extra in zip(results(panel, source), more(panel), strict=True):
        fields.update(extra)
        answered.update(k for k in methods if fields[k] != "-")
        panels = [key for key in labels if row.uid in targets[key]]
        if not panels:
            continue
        for method in methods:
            value = fields[method]
            if value == "-":
                continue
            edit, used, _ = parse(row.text, value)
            output = edit.apply(row.text)
            for label in panels:
                if output not in targets[label][row.uid]:
                    continue
                hits[method][label] += 1
                if label.endswith("_exchange") and method == "free":
                    cases[(label, row.uid)] = location(row, value)
                if method in {"spelling", "placed", "unseen"} and not used:
                    name = "/".join((" ".join(edit.old), " ".join(edit.new)))
                    fresh[(label, method)][name] += 1
    print("method", "outputs", *labels, sep="\t")
    for method in methods:
        print(
            method,
            answered[method],
            *(hits[method][label] for label in labels),
            sep="\t",
        )
    for (label, method), zero in sorted(fresh.items()):
        if label.endswith("_exchange"):
            print(label, method, "no whole frame", zero.total(), zero.most_common(12))
    novelty(cases, source, panel)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panel", choices=["dev", "test"])
    audit(parser.parse_args().panel)
