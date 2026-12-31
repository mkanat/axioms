"""Keep the compact count tables, input seals and prespecified exact examples."""

from __future__ import annotations

import argparse
import csv
from typing import TYPE_CHECKING

from ai.training.simple.write.calibrate import JOINT, PREVIOUS
from ai.training.simple.write.prepare import GROUPS, SOURCE, SPLITS, WORK
from ai.training.simple.write.run import HERE, digest, label, path

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

type Item = dict[str, str]
ROOT = HERE / "results"


def retain(row: Item) -> bool:
    """Keep all global first and six-position comparisons plus their End controls."""
    group = row["group"]
    metric = row["question"]
    m = row["method"]
    b = row["comparison"]
    if group in {"all", "start"}:
        if m in {"copy", "target", "paired", "base"} and b == "base":
            return True
        return group == "all" and metric in {"next", "six", "through"}
    if group == "dictionary":
        return metric == "next"
    return (
        m == "paired"
        and b == "base"
        and metric in {"next", "six", "through", "letters"}
    )


def direction(row: Item) -> bool:
    """Retain the global effects, signed controls, alternative spellings and digit checks."""
    return row["group"] in {"all", "start"} or (
        row["question"] in {"next", "six"}
        and row["method"] in {"diffuse", "expand", "varied", "earlier"}
    )


def join(
    output: Path, sheets: dict[str, Path], keep: Callable[[Item], bool] | None = None
) -> None:
    """Label independent tables before concatenating, validating the columns."""
    with output.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        header: list[str] = []
        for name, file in sheets.items():
            with file.open(encoding="utf-8") as data:
                reader = csv.DictReader(data, delimiter="\t", quoting=csv.QUOTE_NONE)
                if not reader.fieldnames:
                    raise ValueError("Missing header")
                if not header:
                    header = list(reader.fieldnames)
                    writer.writerow(("cohort", *header))
                if header != reader.fieldnames:
                    raise ValueError("Changed fields")
                for row in reader:
                    if keep is None or keep(row):
                        writer.writerow((name, *(row[k] for k in header)))


def decisions(output: Path) -> None:
    """Save the choice scores and the initial pilot for comparison."""

    def useful(r: Item) -> bool:
        return (
            r["group"] == "all"
            and r["comparison"] == "base"
            and r["question"] in {"next", "six", "through"}
            and r["method"]
            in {
                *PREVIOUS,
                *JOINT,
                "base",
                "copy",
                "target",
                "literal",
                "extended",
                "donor",
            }
        )

    join(
        output / "choice.tsv",
        {name: WORK / name / "calibrate.effects.tsv" for name in ("pilot", "trial")},
        useful,
    )


def controls(split: str, output: Path) -> None:
    """Keep scores relative to the independent evidence within each recovered pairing."""

    def useful(r: Item) -> bool:
        return (
            r["group"] == "all"
            and r["comparison"] == "base"
            and r["question"] in {"next", "six", "through"}
            and r["method"] in {"paired", "base", "copy", "target"}
        )

    join(
        output / "training.tsv",
        {group: path(WORK / label(split, group), "effects.tsv") for group in GROUPS},
        useful,
    )
    for key in ("pairings.tsv", "rivals.tsv"):
        (output / key).write_bytes(path(WORK / split, key).read_bytes())


def examples(part: str) -> list[Item]:
    """Take one exact first-of-kind case from each of the preselected groups."""
    with path(WORK / part, "gains.tsv").open(encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f, delimiter="\t") if r["new"] == "1"]
    first = next(
        (r for r in rows if "L" in r["operations"] and "P" in r["operations"]), None
    )
    page = first["page"] if first else ""
    second = next(
        (
            r
            for r in rows
            if r["page"] != page and r["letters"] == "1" and r["absent_word"] == "1"
        ),
        None,
    )
    return [r for r in (first, second) if r]


def passages(output: Path, cohorts: dict[str, str]) -> None:
    """Show only the last few visible words and the exact six. Preserve attribution."""
    with (output / "examples.tsv").open("w", encoding="utf-8", newline="") as out:
        w = csv.writer(
            out,
            delimiter="\t",
            lineterminator="\n",
            quoting=csv.QUOTE_NONE,
            quotechar=None,
        )
        w.writerow(
            (
                "cohort",
                "page",
                "cut",
                "operations",
                "last_four",
                "exact_six",
                "ordinary_url",
                "simple_url",
            )
        )
        for name, part in cohorts.items():
            folder = SOURCE if name == "same" else SOURCE / "different"
            split = part.removeprefix("different-")
            links = (folder / f"{split}.meta").read_text(encoding="utf-8").split("\n")
            text = (
                (folder / f"{split}.simple.txt").read_text(encoding="utf-8").split("\n")
            )
            for e in examples(part):
                i, cut = int(e["page"]), int(e["cut"])
                words = text[i].casefold().split()
                w.writerow(
                    (
                        name,
                        i,
                        cut,
                        e["operations"],
                        " ".join(words[max(0, cut - 4) : cut]),
                        " ".join(words[cut : cut + 6]),
                        *links[i].split("\t")[-2:],
                    )
                )


def manifests(output: Path, split: str) -> None:
    """Collect existing generation seals without retaining a second copy of the articles."""
    sources = [WORK / label(split, group) for group in GROUPS]
    sources.extend((WORK / f"different-{split}", WORK / f"rival-{split}"))
    for folder in ("direction", "recurrence"):
        sources.extend((WORK / folder / split, WORK / folder / f"different-{split}"))
    hashes: dict[str, str] = {}
    for p in sources:
        for line in path(p, "sha256").read_text(encoding="utf-8").splitlines():
            mark, name = line.split("  ", 1)
            if hashes.setdefault(name, mark) != mark:
                raise ValueError(f"Contradictory generation seals for {name}")
    with (output / "generated.sha256").open("w", encoding="utf-8") as f:
        for name, mark in sorted(hashes.items()):
            print(mark, name, sep="  ", file=f)


def publish(split: str) -> None:
    """Publish one named partition after both title cohorts and all controls are present."""
    output = ROOT / split
    output.mkdir(parents=True, exist_ok=True)
    cohorts = {"same": split, "different": "different-" + split}

    def files(folder: Path, key: str) -> dict[str, Path]:
        return {name: path(folder / part, key) for name, part in cohorts.items()}

    join(output / "effects.tsv", files(WORK, "effects.tsv"), retain)
    join(output / "direction.tsv", files(WORK / "direction", "results.tsv"), direction)
    for k in ("exposure", "free-effects", "turns", "exchange", "local"):
        join(output / f"{k}.tsv", files(WORK, f"{k}.tsv"))
    for k in ("point", "long"):
        join(output / f"recurrence-{k}.tsv", files(WORK / "recurrence", f"{k}.tsv"))
    if split == "calibrate":
        decisions(output)
    controls(split, output)
    passages(output, cohorts)
    manifests(output, split)
    with (output / "results.sha256").open("w", encoding="utf-8") as f:
        for p in sorted(output.iterdir()):
            if p.name != "results.sha256":
                print(digest(p), p.name, sep="  ", file=f)
    print(output)


def main() -> None:
    """Select only explicitly released partitions."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parts", nargs="+", choices=SPLITS)
    for part in parser.parse_args().parts:
        publish(part)


if __name__ == "__main__":
    main()
