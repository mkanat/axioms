"""Read paired book and Tatoeba answers without labels or the hidden context."""

from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.corpus.prepare import number
from ai.training.utterances.matched import WORK
from ai.training.utterances.readings import (
    SIZE,
    Display,
    displays,
    distribute,
    merge,
    prepare,
    report,
)

if TYPE_CHECKING:
    from collections.abc import Iterator

KEY = Path(__file__).with_name("comparison.tsv")
FOLDER = WORK / "review"
SLOTS = 10
RULES = ("tatoeba", "tatoeba-copy", "pg19", "pg19-copy", "reference", "displaced")
GROUPS = {
    "tatoeba": "tatoeba",
    "pg19": "pg19",
    "changed-tatoeba": "tatoeba",
    "changed-pg19": "pg19",
}
type Answers = dict[str, str]


def choices(label: str) -> dict[str, Answers]:
    """Keep the same prompt for the two sources and retain all alternatives."""
    items: dict[str, Answers] = {}
    with (WORK / f"{label}-test.tsv").open(encoding="utf-8") as stream:
        for line in stream:
            _, _, prompt, target, name, _, copy, projected, _ = line.rstrip("\n").split(
                "\t"
            )
            answers = items.setdefault(prompt, {"reference": target})
            if name in answers or answers["reference"] != target:
                raise ValueError("Different panels")
            answers[name] = projected
            answers[name + "-copy"] = copy
    return items


def study() -> Iterator[Display]:
    """Sample the four panels without testing any proposed ending for correctness."""
    blocked = {" ".join(item.text.split()[:4]) for item in displays()}
    rows = {label: choices(label) for label in ("tatoeba", "pg19")}
    for group, primary in GROUPS.items():
        panel = rows["tatoeba" if group == "tatoeba" else "pg19"]
        prompts = sorted(panel, key=lambda t: number("read " + t))
        keep = []
        for prompt in prompts:
            offers = panel[prompt]
            if prompt in blocked or not offers["tatoeba"] or not offers["pg19"]:
                continue
            if (
                group.startswith("changed-")
                and offers[primary] == offers[primary + "-copy"]
            ):
                continue
            keep.append(prompt)
            blocked.add(prompt)
            if len(keep) == SIZE:
                break
        if len(keep) != SIZE:
            raise ValueError("Insufficient candidates")
        for i, prompt in enumerate(keep):
            answers = panel[prompt]
            answers["displaced"] = panel[keep[(i + 1) % SIZE]][primary]
            for method in RULES:
                text = prompt + " " + answers[method]
                code = sha256(text.encode()).hexdigest()[:14]
                yield Display(group, number(prompt), method, code, text)


def checks(rows: list[Display]) -> None:
    """Count exact matches and changes separately from the judgments."""
    offers: dict[tuple[str, int], dict[str, str]] = {}
    for item in rows:
        offers.setdefault((item.group, item.source), {})[item.method] = item.text
    for label in GROUPS:
        stats: Counter[str] = Counter()
        for (group, _), responses in offers.items():
            if group == label:
                for method in RULES[:-2]:
                    stats[method + " exact"] += (
                        responses[method] == responses["reference"]
                    )
                for method in ("tatoeba", "pg19"):
                    stats[method + " changed"] += (
                        responses[method] != responses[method + "-copy"]
                    )
        print(label, dict(stats))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare", "merge", "report"])
    action = parser.parse_args().action
    if action == "prepare":
        prepare(distribute(study(), SLOTS), FOLDER)
    elif action == "merge":
        merge(distribute(study(), SLOTS), FOLDER, KEY)
    else:
        chosen = list(study())
        checks(chosen)
        report(iter(chosen), KEY, GROUPS, RULES)
