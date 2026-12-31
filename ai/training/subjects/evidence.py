"""Check whether the introduction that supplied each name supports its use."""

from __future__ import annotations

import argparse
import csv
from collections import Counter
from pathlib import Path

from ai.training.completion.evaluate import key
from ai.training.completion.index import ROOT
from ai.training.definitions.evidence import selected
from ai.training.definitions.run import HORIZON
from ai.training.subjects.report import comparisons
from ai.training.subjects.study import OUT

RATINGS = Path(__file__).with_name("ratings.tsv")


def inventory(source: str) -> list[str]:
    """Use all switches and add the same rows with crossed prompts for each hit."""
    path = OUT / f"{source}-atlas.tsv"
    folder = ROOT / source
    with path.open(encoding="utf-8") as stream:
        trials = list(csv.DictReader(stream, delimiter="\t", quoting=csv.QUOTE_NONE))
    items = comparisons("atlas")
    focus = {int(r["row"]) for r in trials if r["switch"] == "1"}
    titles = selected(folder / "train.titles", focus)
    pages = selected(folder / "train.ids", focus)
    rows = selected(folder / "train.txt", focus)
    records: list[str] = []
    for i, (r, item) in enumerate(zip(trials, items, strict=True)):
        if item.prompt != r["prompt"]:
            raise ValueError("Changed prompt")
        if r["switch"] != "1":
            continue
        row = int(r["row"])
        answer = r["primary"]
        prompts = {"miss": item.prompt}
        if answer == item.expected:
            prompts = {"hit": item.prompt, "swap": items[i ^ 1].prompt}
        for label, prompt in prompts.items():
            lead = " ".join(rows[row].split()[:HORIZON])
            question = "\t".join([prompt, answer, titles[row], lead])
            meta = (source, r["i"], label, r["row"], pages[row])
            records.append("\t".join([key(question), *meta, question]))
    return records


def prepare() -> None:
    """Hash the complete text, keeping only one copy of identical displays."""
    records = inventory("structured") + inventory("encyclopedia")
    contents = {r.split("\t", 6)[-1] for r in records}
    display = {key(d): d for d in contents}
    if len(contents) != len(display):
        raise ValueError("Display collision")
    (OUT / "origins.tsv").write_text("\n".join(records) + "\n", encoding="utf-8")
    (OUT / "read.tsv").write_text(
        "".join(f"{uid}\t{text}\n" for uid, text in sorted(display.items())),
        encoding="utf-8",
    )
    print(len(records), "cases,", len(display), "distinct displays")


def score() -> None:
    """Report agreement and the minimum grade under both readings."""
    ratings = {}
    for line in RATINGS.read_text(encoding="utf-8").splitlines():
        uid, a, b = line.split("\t")
        if uid in ratings or not {a, b} <= {"0", "1", "2"}:
            raise ValueError("Invalid grade or repeated ID")
        ratings[uid] = int(a), int(b)
    seen: set[str] = set()
    counts: Counter[tuple[str, str, int]] = Counter()
    for line in (OUT / "origins.tsv").read_text(encoding="utf-8").splitlines():
        uid, source, _, group, _, _, display = line.split("\t", 6)
        if uid != key(display):
            raise ValueError("Changed display")
        counts[(source, group, min(ratings[uid]))] += 1
        seen.add(uid)
    if ratings.keys() != seen:
        raise ValueError("Incomplete review")
    print("Agreement", sum(a == b for a, b in ratings.values()), "of", len(seen))
    for row, n in sorted(counts.items()):
        print(*row, n)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepare", action="store_true")
    if parser.parse_args().prepare:
        prepare()
    else:
        score()
