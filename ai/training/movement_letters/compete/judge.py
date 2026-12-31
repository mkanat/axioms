"""Select new period-ending requests without reusing the earlier link components."""

from __future__ import annotations

import argparse
from collections import defaultdict
from typing import TYPE_CHECKING

from ai.training.corpus.tatoeba import DEST
from ai.training.movement_letters.compete.reconsider import HERE, PRIMARY, WORK, Context
from ai.training.movement_letters.cuts import units
from ai.training.movement_letters.panels import Reference
from ai.training.movement_letters.sample import outside, sample
from ai.training.movement_letters.shorter.draw import replies
from ai.training.movement_letters.shorter.score import selection
from ai.training.movement_letters.shorter.validate import linked, statements
from ai.training.questions.panel import BATCH, priority

if TYPE_CHECKING:
    from ai.training.questions.panel import Item, Words

READERS = WORK / "readers"
N = {
    "other": 80,
    "same": 80,
    "rejoin": 104,
    "reject_join": 145,
    "ask": 200,
    "short": 191,
    "reject_split": 160,
}


def eligible() -> dict[str, Item]:
    """Exclude every prior writing panel and the linked expansion components."""
    keys = outside()
    old = sample().keys() | selection().keys()
    rows = statements("test")
    partners = linked("test", rows)
    denied = set()
    with (
        (DEST / "test.ids").open(encoding="ascii") as ids,
        (DEST / "test.groups").open(encoding="ascii") as groups,
    ):
        for line, group in zip(ids, groups, strict=True):
            q = rows.get(line.strip())
            if q and "".join(q.row) in partners:
                denied.add(group.strip())
    return {
        uid: q
        for uid, q in keys.items()
        if q.group not in denied and uid not in old and q.text[-1] == "."
    }


def group(context: Context, row: Words) -> str:
    """Give an actual revision priority over a rejected proposal."""
    item = context.origin(row, ".")
    if not item:
        return "other"
    if item.reading and context.join(item.reading, "together"):
        return "rejoin"
    if context.revise(item, PRIMARY):
        return item.kind
    if context.revise(item, "place_only"):
        return "reject_join"
    if context.revise(item, "adjacent"):
        return "reject_split"
    return "same"


def draw() -> list[tuple[Item, str, int]]:
    """Separate competing readings before writing the mixed sheets."""
    keys = eligible()
    context = Context.load()
    bins: dict[str, list[Item]] = defaultdict(list)
    with (DEST / "test.ids").open(encoding="ascii") as ids:
        for line, row in zip(ids, units("test"), strict=True):
            q = keys.get(line.strip())
            if q:
                bins[group(context, row)].append(q)
    selected = []
    for name, rows in sorted(bins.items()):
        rows.sort(key=lambda q: priority("compete/new/" + q.uid))
        print(name, len(rows), N[name])
        selected.extend((q, name, len(rows)) for q in rows[: N[name]])
    if len(selected) != sum(N.values()) or len(
        {q.group for q, _, _ in selected}
    ) != len(selected):
        raise ValueError("Incomplete or overlapping sample")
    return sorted(selected, key=lambda t: priority("compete/display/" + t[0].uid))


def material(*, collect: bool) -> None:
    """Present just English and ID, retaining original and projected digests."""
    READERS.mkdir(parents=True, exist_ok=True)
    data = draw()
    record = "".join(f"{q.uid}\t{g}\t{n}\n" for q, g, n in data)
    path = READERS / "selection.tsv"
    if not collect:
        path.write_text(record, encoding="ascii")
    if path.read_text(encoding="ascii") != record:
        raise ValueError("Selection changed")
    results = []
    for i in range(0, len(data), BATCH):
        prefix = f"pair-{i // BATCH:02d}"
        batch = [q for q, _, _ in data[i : i + BATCH]]
        if collect:
            a, b = (replies(READERS / f"{prefix}-{v}.tsv", batch) for v in "ab")
            for q in batch:
                left, x = a[q.uid]
                right, y = b[q.uid]
                if left == right and x != y:
                    raise ValueError("Different projections")
                chosen = x if left == right else Reference("*", "*")
                results.append("\t".join((q.uid, left, right, *chosen)) + "\n")
        else:
            text = "".join(f"{q.uid}\t{' '.join(q.text)}\n" for q in batch)
            (READERS / f"{prefix}.tsv").write_text(text, encoding="utf-8")
    if collect:
        (HERE / "writers.tsv").write_text("".join(results), encoding="ascii")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collect", action="store_true")
    material(collect=parser.parse_args().collect)
