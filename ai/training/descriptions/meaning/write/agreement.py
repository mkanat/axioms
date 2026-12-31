"""Compare the selected X with and without its selected Y on matched articles."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.meaning.lineage.history import read_history
from ai.training.descriptions.meaning.prepare import WORK
from ai.training.descriptions.meaning.write.admit import support
from ai.training.descriptions.meaning.write.effects import Relationship, records
from ai.training.descriptions.meaning.write.input import output, source
from ai.training.descriptions.meaning.write.score import contains, release, text_table

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.descriptions.meaning.lineage.history import Details
    from ai.training.descriptions.meaning.write.effects import Pair, Trace
    from ai.training.descriptions.meaning.write.score import Release, Table, Words


class Result(NamedTuple):
    """Pair one selected response with alternatives anchored on exactly the same X."""

    role: Relationship
    at: int
    author: Words
    replies: dict[str, Words]

    def counts(self) -> Counter[str]:
        """Count success without shifting positions after reading the answer."""
        c: Counter[str] = Counter()
        k = self.at
        y = self.role.y
        c["articles"] += 1
        c["y_at"] += self.author[k : k + len(y)] == y
        c["y_any"] += contains(self.author, y)
        c["x_any"] += contains(self.author, self.role.x)
        for name, answer in self.replies.items():
            c[name] += answer == self.author
            c[name + "_first"] += answer[:1] == self.author[:1]
        unrestricted = self.replies["source"]
        c["source_y_at"] += unrestricted[k : k + len(y)] == y
        c["different"] += unrestricted != self.replies["partner"]
        c["gain"] += (
            self.replies["partner"] == self.author and unrestricted != self.author
        )
        c["loss"] += (
            self.replies["partner"] != self.author and unrestricted == self.author
        )
        return c


def readings(path: Path) -> dict[Pair, list[str]]:
    """Join only already issued reader judgments, by sample and without pooling."""
    answers: dict[Pair, list[str]] = defaultdict(list)
    for row in records(path):
        sample = row["sample"]
        if row["arm"] != "P" or sample not in {"inventory", "rival", "cross"}:
            continue
        key = row["source"], row["target"]
        if sample in answers[key]:
            raise ValueError("Duplicate reader assignment")
        answers[key].append(sample)
        answers[key].append(
            sample + ("_close" if row["close"] == "1" else "_remaining")
        )
        if row["same"] == "1":
            answers[key].append(sample + "_same")
    return answers


def labels(log: Trace, comparison: Result) -> Iterator[str]:
    """Separate visible evidence from two explicitly retrospective diagnoses."""
    for group, yes in support(log, raw=False).items():
        yield group if yes else "no_" + group
    present = contains(comparison.author, comparison.role.y)
    yield "author_includes" if present else "author_omits"


class Analysis(NamedTuple):
    """Use the shared blank references only after the answers are sealed."""

    ref: Release
    inventory: Details
    root: Path

    def evaluate(self, judgments: dict[Pair, list[str]] | None = None) -> None:
        """Keep article and distinct-role counts alongside all exposed outcomes."""
        directory = self.root / "admit"
        responses = {
            p.stem: self.ref.load(p, "blank") for p in sorted(directory.glob("*.tsv"))
        }
        queries = {int(r["page"]): r for r in records(directory / "groups.trace")}
        tally: dict[str, Counter[str]] = defaultdict(Counter)
        seen: dict[str, set[Pair]] = defaultdict(set)
        for r in records(self.root / "answers/main.trace"):
            i = int(r["page"])
            pair = r["x"], r["y"]
            if not self.ref.paired(i):
                continue
            alternatives = {
                name: pages.pop((i, 0)) for name, pages in responses.items()
            }
            item = Result(
                Relationship.from_trace(r), int(r["q"]), self.ref.refs[i], alternatives
            )
            stats = item.counts()
            scopes = (
                judgments.get(pair, [])
                if judgments is not None
                else [*self.inventory[pair].sizes(), *labels(queries[i], item)]
            )
            for tag in scopes:
                tally[tag].update(stats)
                seen[tag].add(pair)
        if any(responses.values()):
            raise ValueError("Unmatched cases")
        rows: Table = [
            {"scope": label, "pairs": len(seen[label]), **dict(c)}
            for label, c in sorted(tally.items())
        ]
        text_table(
            self.root / ("readings.tsv" if judgments is not None else "admission.tsv"),
            rows,
        )


def main() -> None:
    """Run a separate assessment without passing judgments to a writer."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--ratio", type=int, required=True)
    parser.add_argument("--readings", action="store_true")
    args = parser.parse_args()
    if args.readings and args.split != "test":
        raise ValueError("Reader comparisons are reserved for final issued cases")
    work = output(pilot=False) / (args.split + ".blank") / str(args.ratio)
    bank = source(pilot=False)
    audit = Analysis(release(args.split, pilot=False), read_history(bank), work)
    audit.evaluate(readings(WORK / "checks/readers.tsv") if args.readings else None)


if __name__ == "__main__":
    main()
