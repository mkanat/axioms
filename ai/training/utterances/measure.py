"""Check closed and open outcomes against hidden text, including reuse and ties."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import Index, build
from ai.training.corpus.tatoeba import words
from ai.training.utterances.observe import MARKS, workspace
from ai.training.utterances.study import OTHER, RULES, panel

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.utterances.study import Trial

type Row = dict[str, str]


class Attribution(NamedTuple):
    """The source sentence ID, credit and component for post-generation checks."""

    uid: int
    owner: str
    group: int


def sources(data: Path, wanted: set[int]) -> dict[int, Attribution]:
    """Read only attributions for the actual chosen source rows."""
    with (
        (data / "train.ids").open(encoding="utf-8") as ids,
        (data / "train.owners").open(encoding="utf-8") as owners,
        (data / "train.groups").open(encoding="utf-8") as groups,
    ):
        return {
            i: Attribution(int(uid), owner.strip(), int(group))
            for i, (uid, owner, group) in enumerate(
                zip(ids, owners, groups, strict=True)
            )
            if i in wanted
        }


def prepare(data: Path, folder: Path) -> None:
    """Use the same word normalization as the original component split."""
    dest = folder / "normalized"
    dest.mkdir(exist_ok=True)
    text = dest / "train.txt"
    with (
        (data / "train.txt").open(encoding="utf-8") as source,
        text.open("w", encoding="utf-8") as out,
    ):
        for line in source:
            print(words(line), file=out)
    build(text, dest)


def absent(book: Index, phrase: str) -> bool:
    """Require a nonempty normalized interval absent from every training row."""
    ids = book.encode(words(phrase).split())
    return bool(ids) and not book.contains(ids)


def predictions(path: Path) -> Iterator[Row]:
    """Preserve all punctuation, including quotation marks."""
    with path.open(encoding="utf-8") as source:
        yield from csv.DictReader(source, delimiter="\t", quoting=csv.QUOTE_NONE)


def agree(q: Trial, row: Row) -> None:
    """Verify the original evaluation order."""
    if (q.uid, q.prompt) != (int(row["uid"]), row["prompt"]):
        raise ValueError("Mismatched prompt or ID")


def cases(
    folder: Path, items: list[Trial], name: str, *, earlier: bool
) -> Iterator[tuple[Trial, Row]]:
    """Join one output to each question. Keep the fallback as a distinct rule."""
    rows = predictions(folder / f"{name}.tsv")
    if earlier:
        controls = predictions(folder / f"{name}-earlier.tsv")
        for q, row, other in zip(items, rows, controls, strict=True):
            agree(q, row)
            agree(q, other)
            yield q, {**row, **other, "fallback": row["oneway"] or other["nearest"]}
    else:
        for q, row in zip(items, rows, strict=True):
            agree(q, row)
            yield q, row


def score(q: Trial, row: Row, method: str, result: Counter[str]) -> None:
    """Count abstentions separately, retaining them in every applicable total."""
    answer = row[method]
    shown = answer.split()
    expected = q.target.split()
    lexical = shown[:-1] if shown and shown[-1] in MARKS else shown
    exact = answer == q.target
    copied = row["copy"] == q.target
    result["n"] += 1
    result["answered"] += bool(answer)
    result["first"] += shown[:1] == expected[:1]
    result["eligible2"] += len(expected) >= 3
    result["first2"] += len(expected) >= 3 and shown[:2] == expected[:2]
    result["length"] += sum(w[0].isalnum() for w in shown) == len(expected) - 1
    result["mark"] += shown[-1:] == expected[-1:]
    result["lex"] += lexical == expected[:-1]
    result["exact"] += exact
    result["changed"] += answer != row["copy"]
    result["gain"] += exact and not copied
    result["loss"] += copied and not exact


def labels(q: Trial, row: Row, book: Index, earlier: set[str]) -> Iterator[str]:
    """Separate familiar and unfamiliar prompts and combinations after scoring."""
    if q.prompt not in earlier:
        yield "outside dev"
    if absent(book, q.prompt):
        yield "new prefix"
    if absent(book, q.target):
        yield "new reference"
        if len(q.target.split()) >= 4:
            yield "new reference 3+"
    if len(q.target.split()) >= 4:
        yield "3+ words"
    if q.owner == "CK":
        yield "CK test"
    else:
        yield "other test"
    yield from change_labels(q, row, book)


def change_labels(q: Trial, row: Row, book: Index) -> Iterator[str]:
    """Count source choices, multiword changes and exact reuse separately."""
    if not row["copy"]:
        yield "abstained"
        return
    yield "covered"
    if row["support"] == "0":
        yield "zero support"
    if row["ties"] == "1":
        yield "unique source"
    if row["sources"] == "1":
        yield "only source"
    if row["oneway"] != row["copy"]:
        yield "changed"
        if absent(book, row["oneway"]):
            yield "new proposed"
            if len(row["oneway"].split()) >= 4:
                yield "new proposed 3+"
        if absent(book, q.prompt + " " + row["oneway"]):
            yield "new complete"
        if row["oneway"].split()[0] != row["copy"].split()[0]:
            yield "changed first"
        if (
            sum(
                x != y
                for x, y in zip(row["copy"].split(), row["oneway"].split(), strict=True)
            )
            > 1
        ):
            yield "multiple changes"


def summary(totals: dict[str, Counter[str]]) -> None:
    """Display the same columns for every method or group."""
    keys = list(next(iter(totals.values())))
    print("row", *keys, sep="\t")
    for label, c in totals.items():
        print(label, *(c[k] for k in keys), sep="\t")


class OriginLabels:
    """Look up attributions only after the writer has finished."""

    def __init__(self, data: Path, outputs: Path) -> None:
        """Identify the largest training component by row count."""
        self.train = Index(data / "index")
        wanted = {int(r["row"]) for r in predictions(outputs) if r["row"]}
        self.origins = sources(data, wanted)
        with (data / "train.groups").open(encoding="utf-8") as groups:
            largest = Counter(map(int, groups)).most_common(1)[0]
        print("Largest training component", largest)
        self.largest = largest[0]

    def add(self, q: Trial, row: Row, groups_here: list[str]) -> None:
        """Compare source and target owner, name use and proximity."""
        train = self.train
        if row["row"]:
            n = int(row["row"])
            source = self.origins[n]
            old = train.words[train.text[train.starts[n] + int(row["at"])]]
            vocabulary = {
                old,
                *q.prompt.split(),
                *q.target.split(),
                *row["copy"].split(),
                *row["oneway"].split(),
            }
            if not vocabulary.intersection(("tom", "mary")):
                groups_here.append("no Tom/Mary")
            if q.owner != source.owner and r"\N" not in {q.owner, source.owner}:
                groups_here.append("different owners")
                if q.owner != "CK" and source.owner != "CK":
                    groups_here.append("different non-CK")
            if abs(q.uid - source.uid) < 100:
                groups_here.append("nearby ID")
            if source.group == self.largest:
                groups_here.append("largest component")
            if (
                {"different non-CK", "no Tom/Mary", "outside dev", "new prefix"}
                <= set(groups_here)
                and abs(q.uid - source.uid) >= 100
                and source.group != self.largest
            ):
                groups_here.append("combined")


def report(split: str, width: int, *, without_ck: bool, earlier: bool) -> None:
    """Keep all trials and report concentration in several overlapping subsets."""
    data, folder = workspace(without_ck=without_ck)
    name = f"{split}-{width}"
    book = Index(folder / "normalized")
    origins = OriginLabels(data, folder / f"{name}.tsv")
    items = panel(split, width)
    prior = {q.prompt for q in panel("dev", width)} if split != "dev" else set()
    names = [*RULES, *OTHER, "fallback"] if earlier else list(RULES)
    totals: dict[str, Counter[str]] = defaultdict(Counter)
    subsets: dict[str, Counter[str]] = defaultdict(Counter)
    controls: dict[str, Counter[str]] = defaultdict(Counter)
    for q, row in cases(folder, items, name, earlier=earlier):
        for method in names:
            score(q, row, method, totals[method])
        groups_here = list(labels(q, row, book, prior))
        origins.add(q, row, groups_here)
        for group in groups_here:
            score(q, row, "oneway", subsets[group])
        if "changed" in groups_here or "new reference" in groups_here:
            for group in set(groups_here).intersection(
                ("changed", "new reference", "new reference 3+")
            ):
                for rule in (
                    "copy",
                    "oneway",
                    "both",
                    "common",
                    "bridge",
                    "walk",
                    *OTHER,
                ):
                    if rule in row:
                        score(q, row, rule, controls[group + " " + rule])
    summary(totals)
    summary(dict(sorted(subsets.items())))
    summary(dict(sorted(controls.items())))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["build", "dev", "test"])
    parser.add_argument("--width", type=int, default=4)
    parser.add_argument("--without-ck", action="store_true")
    parser.add_argument("--earlier", action="store_true")
    args = parser.parse_args()
    if args.split == "build":
        prepare(*workspace(without_ck=args.without_ck))
    else:
        report(args.split, args.width, without_ck=args.without_ck, earlier=args.earlier)
