"""Open supplied titles after prediction to attribute gains and losses."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.boundaries.run import SOURCE
from ai.training.completion.index import Index
from ai.training.definitions.compare import check, subsets
from ai.training.definitions.evidence import selected
from ai.training.definitions.run import HORIZON, name
from ai.training.inferred.collisions import RUNS, folder_for
from ai.training.inferred.prepare import OUT

if TYPE_CHECKING:
    from pathlib import Path

type Row = dict[str, str]


def read(path: Path) -> list[Row]:
    """Retrieve the records created after freezing all answers."""
    with path.open(encoding="utf-8") as stream:
        return list(csv.DictReader(stream, delimiter="\t", quoting=csv.QUOTE_NONE))


def paired(guess: Row, original: Row) -> Counter[str]:
    """Count changes and distinguish possible answers from successful choices."""
    if any(guess[k] != original[k] for k in ("panel", "i", "prompt", "target", "seen")):
        raise ValueError("Mismatched questions")
    correct = guess["correct"] == "1"
    prior = original["correct"] == "1"
    return Counter(
        {
            "n": 1,
            "same": int(guess["prediction"] == original["prediction"]),
            "both": int(correct and prior),
            "gain": int(correct and not prior),
            "new name": int(correct and original["title"] == "0"),
            "loss": int(prior and not correct),
            "missing name": int(prior and guess["title"] == "0"),
        }
    )


def mentions(lead: str, answer: str) -> bool:
    """Require the complete folded answer within the same 160 positions."""
    text = " ".join(lead.casefold().split()[:HORIZON])
    return f" {answer} " in f" {text} "


def marker(lead: str, heading: str) -> str:
    """Find the Mass after the raw inferred heading, before shortening it."""
    words = lead.split()
    title = heading.split()
    for start in (0, 1):
        end = start + len(title)
        if words[start:end] == title and end < len(words):
            return words[end].casefold()
    return ""


def unfamiliar(rows: list[Row], method: str = "combined") -> Counter[str]:
    """Reuse the Fresh exclusions, dropping a pair if either side overlaps."""
    items = [
        {
            "group": "fresh",
            "prompt": r["prompt"],
            "answer": r["target"],
            "combined": r["prediction"],
            "close": r.get("free", ""),
            "exact": r["seen"],
            "after": r["after1"],
            "after3": r["after3"],
        }
        for r in rows
        if r["panel"] == "fresh"
    ]
    pairs = list(zip(items[::2], items[1::2], strict=True))
    return check(subsets(pairs)["unseen"], method)


def new_answers(audit: list[Row]) -> None:
    """Score the same unfamiliar Fresh pairs with every alternative heading."""
    target = [row for row in audit if row["panel"] == "fresh"]
    for cut in RUNS:
        path = OUT / cut / "dev.tsv"
        if path.exists():
            rows = read(path)[-len(target) :]
            if [r["prompt"] for r in rows] != [r["prompt"] for r in target]:
                raise ValueError("Changed Fresh questions")
            results = [
                {**base, "prediction": row["combined"], "free": row["free"]}
                for base, row in zip(target, rows, strict=True)
            ]
            print(cut, "fresh after exclusions", dict(unfamiliar(results)))
            if cut == "supplied":
                print("free after exclusions", dict(unfamiliar(results, "close")))


def corrections(
    original: list[Row], supplied: list[Row], updates: list[Row], titles: dict[int, str]
) -> None:
    """Show the actual Atlas articles reached before and after changing lookup."""
    initial = [r for r in original if r["panel"] == "atlas"]
    prior = [r for r in supplied if r["panel"] == "atlas"]
    stats: Counter[str] = Counter()
    for a, b, c in zip(initial, prior, updates, strict=True):
        if a["prompt"] != c["prompt"] or a["subject"] != c["subject"]:
            raise ValueError("Changed subject")
        old = titles.get(int(a["focus"]), "")
        new = titles.get(int(c["row"]), "")
        right = c["primary"] == a["target"]
        stats["source matches"] += bool(new) and name(new) == a["subject"]
        stats["correct matches"] += right and name(new) == a["subject"]
        stats["shared"] += right and b["correct"] == "1"
        stats["gain"] += right and b["correct"] == "0"
        stats["loss"] += not right and b["correct"] == "1"
        if right != (a["correct"] == "1"):
            print("changed", a["i"], old, a["prediction"], new, c["primary"], sep="\t")
    print("matched versus supplied", dict(stats))


def compare(cuts: list[str]) -> None:
    """Distinguish a supplied page title from a newly inferred label on that page."""
    records = {cut: read(OUT / cut / "audit.tsv") for cut in (*cuts, "supplied")}
    wanted = {
        int(r[key])
        for rows in records.values()
        for r in rows
        for key in ("origin", "focus")
        if r[key] != "-1"
    }
    updates: list[Row] = []
    if "edge" in cuts and (OUT / "matched.tsv").exists():
        updates = read(OUT / "matched.tsv")
        wanted.update(int(row["row"]) for row in updates if row["row"] != "-1")
    titles = selected(SOURCE / "train.titles", wanted)
    pages = selected(SOURCE / "train.ids", wanted)
    leads = selected(SOURCE / "train.txt", wanted)
    table = Index(SOURCE / "index")
    unseen = {
        r["target"]
        for r in records["supplied"]
        if not table.contains(table.encode(r["target"].split()))
    }
    print("References absent from all training leads", sorted(unseen))
    new_answers(records["supplied"])
    if updates:
        corrections(records["edge"], records["supplied"], updates, titles)
    folders = {folder_for(cut) for cut in cuts}
    raw = {folder: selected(folder / "train.titles", wanted) for folder in folders}
    for cut, rows in records.items():
        summaries: dict[str, Counter[str]] = defaultdict(Counter)
        markers: Counter[str] = Counter()
        with (OUT / cut / "links.tsv").open("w", encoding="utf-8") as output:
            print(
                "panel",
                "i",
                "prompt",
                "target",
                "guess",
                "supplied guess",
                "origin",
                "page",
                "inferred",
                "title",
                "lead",
                sep="\t",
                file=output,
            )
            for row, base in zip(rows, records["supplied"], strict=True):
                stats = summaries[row["panel"]]
                stats.update(paired(row, base))
                focus, origin = int(row["focus"]), int(row["origin"])
                if focus >= 0:
                    stats["focus"] += 1
                    stats["focus matches"] += name(titles[focus]) == row["subject"]
                    stats["focus offers"] += mentions(leads[focus], row["target"])
                if row["correct"] == "1":
                    if origin < 0:
                        raise ValueError("Missing witness")
                    stats["hit"] += 1
                    stats["source matches"] += name(titles[origin]) == row["heading"]
                    stats["full title matches"] += (
                        titles[origin].casefold() == row["heading"]
                    )
                    stats["multi answer"] += len(row["target"].split()) > 1
                    stats["multi source"] += len(row["heading"].split()) > 1
                    if cut != "supplied" and row["panel"] != "dev":
                        label = raw[folder_for(cut)][origin]
                        markers[marker(leads[origin], label)] += 1
                    if row["switch"] == "1" and not mentions(
                        leads[origin], row["target"]
                    ):
                        raise ValueError("Answer absent from subject")
                print(
                    row["panel"],
                    row["i"],
                    row["prompt"],
                    row["target"],
                    row["prediction"],
                    base["prediction"],
                    origin,
                    pages.get(origin, ""),
                    row["heading"],
                    titles.get(origin, ""),
                    " ".join(leads.get(origin, "").split()[:24]),
                    sep="\t",
                    file=output,
                )
        for panel, stats in summaries.items():
            print(cut, panel, dict(stats))
        print(cut, "markers after successful test headings", dict(markers))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cuts", nargs="+", choices=RUNS)
    compare(parser.parse_args().cuts)
