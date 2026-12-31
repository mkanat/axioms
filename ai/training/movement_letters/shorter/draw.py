"""Choose blind writing requests from unused test components by visible openings."""

from __future__ import annotations

import argparse
from collections import defaultdict
from typing import TYPE_CHECKING

from ai.training.corpus.encyclopedia import tokenize
from ai.training.corpus.tatoeba import DEST
from ai.training.movement_letters.cuts import units
from ai.training.movement_letters.panels import Reference, project
from ai.training.movement_letters.sample import outside, sample
from ai.training.movement_letters.shorter.discover import HERE, WORK
from ai.training.movement_letters.shorter.matrix import Matrix
from ai.training.questions.panel import BATCH, priority, read

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.questions.panel import Item, Words

READERS = WORK / "readers"
QUOTAS = {
    "none": 320,
    "near": 160,
    "ordinary": 320,
    "retained": 160,
    "joined": 123,
    "inside": 160,
}
TOTAL = 1600


def label(book: Matrix, row: Words) -> str:
    """Use only the unspaced letters and their inferred divisions."""
    item = book.find(row)
    if not item:
        return "none"
    if not book.candidate(row, item):
        return "near"
    if book.retain(item, "guard"):
        return "retained"
    selected = book.choose(item, "matrix")
    if selected != book.choose(item, "pool"):
        return "alternate-" + selected
    if selected != book.choose(item, "next"):
        return "rivals"
    edge = "joined" if item.end == 2 else "ordinary"
    return "inside" if item.inside else edge


def choose() -> list[tuple[Item, str, int]]:
    """Remove every old component and take all alternate readings and rivals."""
    earlier = sample()
    candidates = outside()
    book = Matrix.load()
    groups: dict[str, list[Item]] = defaultdict(list)
    with (DEST / "test.ids").open(encoding="ascii") as ids:
        for line, row in zip(ids, units("test"), strict=True):
            key = line.strip()
            if (
                key not in earlier
                and key in candidates
                and candidates[key].text[-1] == "."
            ):
                groups[label(book, row)].append(candidates[key])
    selected = []
    for k, rows in sorted(groups.items()):
        size = QUOTAS.get(k, len(rows))
        print(k, len(rows), size)
        rows.sort(key=lambda q: priority("shorter/select/" + q.uid))
        selected.extend((q, k, len(rows)) for q in rows[:size])
    if len(selected) != TOTAL or len({q.group for q, _, _ in selected}) != TOTAL:
        raise ValueError("Incomplete or repeated sample")
    return sorted(
        selected, key=lambda triple: priority("shorter/sheet/" + triple[0].uid)
    )


def replies(path: Path, batch: list[Item]) -> dict[str, tuple[str, Reference]]:
    """Require all original IDs and independent projected answers."""
    original = read(path, batch)
    values = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        uid, body = line.split("\t")
        tokens = tuple(tokenize(body).split())
        val = Reference("-", "-") if body == "-" else Reference.answer(project(tokens))
        values[uid] = (original[uid], val)
    return values


def review(*, collect: bool) -> None:
    """Write mixed sheets, then retain the digests of both separate answers."""
    rows = choose()
    READERS.mkdir(parents=True, exist_ok=True)
    record = "".join(f"{q.uid}\t{k}\t{n}\n" for q, k, n in rows)
    saved = READERS / "selection.tsv"
    if collect:
        if record != saved.read_text(encoding="ascii"):
            raise ValueError("Changed selection")
    else:
        saved.write_text(record, encoding="ascii")
    judgments = []
    for i in range(0, TOTAL, BATCH):
        batch = [r for r, _, _ in rows[i : i + BATCH]]
        stem = f"short-{i // BATCH:02d}"
        if collect:
            a, b = (replies(READERS / f"{stem}-{s}.tsv", batch) for s in "ab")
            for q in batch:
                left, x = a[q.uid]
                right, y = b[q.uid]
                if left == right and x != y:
                    raise ValueError("Mismatched projections")
                answer = x if left == right else Reference("*", "*")
                judgments.append("\t".join((q.uid, left, right, *answer)) + "\n")
        else:
            text = "".join(f"{q.uid}\t{' '.join(q.text)}\n" for q in batch)
            (READERS / f"{stem}.tsv").write_text(text, encoding="utf-8")
    if collect:
        (HERE / "writers.tsv").write_text("".join(judgments), encoding="ascii")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collect", action="store_true")
    review(collect=parser.parse_args().collect)
