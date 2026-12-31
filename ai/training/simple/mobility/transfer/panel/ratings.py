"""Preserve blind votes, tally agreement and compare continuations on identical openings."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from pathlib import Path

from ai.training.simple.mobility.transfer.panel.sample import (
    CONDITIONS,
    PAGES,
    PANEL,
    PEOPLE,
)
from ai.training.simple.mobility.transfer.score import verified

HERE = Path(__file__).parent
NAMES = ("joint", "form", "sense", "information")
ALPHABET = ("PFU", "NABU", "FCU", "SNXIU")
type Key = tuple[int, str]
type Assigned = dict[Key, list[str]]


def collect() -> None:
    """Verify packet identity and enter all individual reader decisions."""
    verified(HERE / "packets.sha256")
    readers: dict[int, list[list[str]]] = defaultdict(list)
    with (PANEL / "key.tsv").open(encoding="utf-8") as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            readers[int(row["reader"])].append(
                [row[f] for f in ("id", "item", "methods")]
            )
    complete: list[str] = []
    for person in range(1, PEOPLE + 1):
        with (PANEL / f"output{person:02}.tsv").open(encoding="utf-8") as stream:
            for (expected, item, methods), line in zip(
                readers[person], stream, strict=True
            ):
                number, form, sense, information = line.rstrip("\n").split("\t")
                if number != expected:
                    raise ValueError("Bad reading order")
                complete.append(
                    "\t".join(
                        (str(person), number, item, methods, form, sense, information)
                    )
                )
    header = "reader\tid\titem\tmethods\tform\tsense\tinformation\n"
    (HERE / "votes.tsv").write_text(
        header + "\n".join(complete) + "\n", encoding="utf-8"
    )


def combined(form: str, sense: str) -> str:
    """Require both properties from the same reader."""
    if form == "N" and sense == "F":
        return "P"
    if form in {"A", "B"} or sense == "C":
        return "F"
    return "U"


def assigned() -> Assigned:
    """Keep identical visible alternatives under the same individual judgments."""
    rows: Assigned = defaultdict(list)
    exposures: set[tuple[int, int]] = set()
    with (HERE / "votes.tsv").open(encoding="utf-8") as source:
        for row in csv.DictReader(source, delimiter="\t"):
            item = int(row["item"])
            reader = int(row["reader"])
            if (reader, item) in exposures:
                raise ValueError("Repeated reader")
            exposures.add((reader, item))
            form, sense = row["form"], row["sense"]
            vote = combined(form, sense) + form + sense + row["information"]
            if any(
                code not in options
                for code, options in zip(vote, ALPHABET, strict=True)
            ):
                raise ValueError("Invalid judgment")
            for name in row["methods"].split(","):
                rows[(item, name)].append(vote)
    if set(rows) != {(i, name) for i in range(PAGES) for name in CONDITIONS} or any(
        len(v) != 3 for v in rows.values()
    ):
        raise ValueError("Unequal coverage across alternatives")
    return rows


def majority(votes: str) -> str:
    """Reserve a question mark for three different labels."""
    label, n = Counter(votes).most_common(1)[0]
    return label if n >= 2 else "?"


def summarize(rows: Assigned) -> dict[Key, str]:
    """Record a separate majority for each question and disagreements as well."""
    result: dict[Key, str] = {}
    with (HERE / "summary.tsv").open("w", encoding="utf-8") as out:
        print(
            "method\taxis\tlabel\tdisplays\tunanimous\tdissent\tindividual_votes",
            file=out,
        )
        for name in CONDITIONS:
            for j, axis in enumerate(NAMES):
                groups = [
                    "".join(v[j] for v in rows[(item, name)]) for item in range(PAGES)
                ]
                decisions = [majority(g) for g in groups]
                if not j:
                    for item, decision in enumerate(decisions):
                        result[(item, name)] = decision
                for label in ALPHABET[j] + "?":
                    n = decisions.count(label)
                    unanimous = groups.count(label * 3)
                    print(
                        name,
                        axis,
                        label,
                        n,
                        unanimous,
                        n - unanimous,
                        sum(g.count(label) for g in groups),
                        sep="\t",
                        file=out,
                    )
    return result


def compare(decisions: dict[Key, str]) -> None:
    """Keep the full paired table, including unresolved comparisons."""
    with (HERE / "paired.tsv").open("w", encoding="utf-8") as out:
        print("first\tsecond\tfirst_status\tsecond_status\tdisplays", file=out)
        for i, first in enumerate(CONDITIONS):
            for second in CONDITIONS[i + 1 :]:
                count = Counter(
                    (decisions[(j, first)], decisions[(j, second)])
                    for j in range(PAGES)
                )
                for (a, b), n in sorted(count.items()):
                    print(first, second, a, b, n, sep="\t", file=out)


def main() -> None:
    """Use saved votes by default, requiring no text files or new judgments."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collect", action="store_true")
    args = parser.parse_args()
    if args.collect:
        collect()
    compare(summarize(assigned()))


if __name__ == "__main__":
    main()
