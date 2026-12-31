"""Remove three owners from all observations or sample matching rows from everyone."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import Index, build
from ai.training.corpus.prepare import number
from ai.training.rephrase.partition import training
from ai.training.utterances.changes import load, write
from ai.training.utterances.concentration import OWNERS, tally
from ai.training.utterances.cross import Corpus
from ai.training.utterances.measure import absent, cases
from ai.training.utterances.observe import DATA, MARKS, OUT, observe
from ai.training.utterances.omit import original, predict
from ai.training.utterances.run import Openings, spell
from ai.training.utterances.study import panel

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.utterances.measure import Row
    from ai.training.utterances.omit import Decision
    from ai.training.utterances.run import Source
    from ai.training.utterances.study import Trial

WORK = OUT / "owners"
SPLITS = ("excluded", "sample0", "sample1", "sample2")
type Shape = tuple[int, str]


def shape(text: str) -> Shape:
    """Match length exactly, preserving the three eligible punctuation classes."""
    words = text.casefold().split()
    n = len(words)
    if words[-1] in MARKS and all(w[0].isalnum() for w in words[:-1]):
        return n, words[-1]
    return n, ""


def subset(name: str, folder: Path) -> None:
    """Preserve the relative order of the original utterance IDs in every sample."""
    target: Counter[Shape] = Counter()
    pool: dict[Shape, list[str]] = defaultdict(list)
    for text, uid, owner in training():
        kind = shape(text)
        pool[kind].append(uid)
        if owner not in OWNERS:
            target[kind] += 1
    chosen: set[str] = set()
    if name != "excluded":
        for kind, ids in pool.items():
            ids.sort(key=lambda uid: number(f"owners {name} {uid}"))
            chosen.update(ids[: target[kind]])
    check: Counter[Shape] = Counter()
    count = 0
    folder.mkdir(exist_ok=True, parents=True)
    with (folder / "train.txt").open("w", encoding="utf-8") as out:
        for text, uid, owner in training():
            keep = owner not in OWNERS if name == "excluded" else uid in chosen
            if keep:
                out.write(text)
                check[shape(text)] += 1
                count += owner in OWNERS
    if check != target:
        raise ValueError("Unmatched sample")
    print(name, check.total(), "rows including", count, "from three owners", flush=True)


def train(name: str, folder: Path) -> None:
    """Rebuild all alignments and decisions that enter selection or generation."""
    subset(name, folder)
    build(folder / "train.txt", folder / "index")
    index = Index(folder / "index")
    observe(index, folder / "pairs")
    write(index, "after", folder)


def transfer(numbers: list[int], sample: Corpus) -> Decision:
    """Express a reduced table in the original Masses for fixed-source comparisons."""
    return {
        (numbers[x], numbers[y], numbers[u]): numbers[v.word]
        for (x, y, u, _), v in sample.changes.after.items()
    }


def reduced(table: Corpus, source: Source | None) -> Row:
    """Return the ordinary three predictions, including abstentions."""
    if not source:
        return dict.fromkeys(("row", "copy", "oneway", "walk"), "")
    tails = table.changes.continuations(source, 4)
    result = {key: spell(table.book, tails[key]) for key in ("copy", "oneway", "walk")}
    result["row"] = str(source.row)
    return result


class Response(NamedTuple):
    """Exchange response decisions between full and reduced sources."""

    book: Index
    full: Decision
    subset: Decision
    restore_ids: list[int]

    @classmethod
    def read(cls, table: Corpus) -> Response:
        """Use the original vocabulary so that an unmatched word can be copied."""
        book = Index(DATA / "index")
        full: Decision = {
            (x, y, u): v.word for (x, y, u, _), v in load("after").items()
        }
        numbers = [book.ids[w] for w in table.book.words]
        return cls(book, full, transfer(numbers, table), numbers)

    def supply(self, row: Row, source: Source, decisions: Decision) -> Row:
        """Change only the response table once a training source is selected."""
        direct, walk = predict(self.book, source, decisions, {})
        return {"row": row["row"], "copy": row["copy"], "oneway": direct, "walk": walk}

    def retain(self, q: Trial, row: Row) -> Row:
        """Retain the full source and apply the subset's decisions."""
        if not row["row"]:
            return row
        return self.supply(row, original(self.book, q, row), self.subset)

    def restore(self, row: Row, source: Source | None) -> Row:
        """Retain the subset source while restoring the full evidence for changes."""
        if not source:
            return row
        numbers = self.restore_ids
        original_ids = source._replace(
            old=numbers[source.old],
            new=numbers[source.new],
            ending=tuple(numbers[w] for w in source.ending),
        )
        if spell(self.book, original_ids.ending) != row["copy"]:
            raise ValueError("Changed Mass in transfer")
        return self.supply(row, original_ids, self.full)


def evaluate(name: str, folder: Path) -> None:
    """Keep prompts and the original measure of novelty fixed across all tests."""
    normal = Index(OUT / "normalized")
    table = Corpus.read(folder)
    rules = Response.read(table)
    items = panel("test", 4)
    visible = [tuple(table.book.encode(q.prompt.split())) for q in items]
    openings = Openings(table.book, visible, 4)
    totals: dict[str, Counter[str]] = defaultdict(Counter)
    for prefix, (q, row) in zip(
        visible, cases(OUT, items, "test-4", earlier=False), strict=True
    ):
        selected = table.changes.select(openings.rows(prefix))
        selected_source = selected.chosen if selected else None
        complete = reduced(table, selected_source)
        outputs = {
            "rebuild": complete,
            "retain": rules.retain(q, row),
            "restore": rules.restore(complete, selected_source),
        }
        novel = absent(normal, q.target)
        bucket = "three" if q.owner in OWNERS else "others"
        for mode, prediction in outputs.items():
            tally(totals[mode], q, prediction, novel=novel)
            tally(totals[f"{mode} {bucket}"], q, prediction, novel=novel)
            if row["walk"] == q.target != row["oneway"]:
                totals[mode]["retains_gain"] += (
                    prediction["walk"] == q.target != prediction["oneway"]
                )
                totals[mode]["still_exact"] += prediction["walk"] == q.target
    for key, counts in totals.items():
        print(name, key, dict(counts), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=SPLITS, nargs="+")
    parser.add_argument("--reuse", action="store_true")
    args = parser.parse_args()
    for label in args.split:
        if not args.reuse:
            train(label, WORK / label)
        evaluate(label, WORK / label)
