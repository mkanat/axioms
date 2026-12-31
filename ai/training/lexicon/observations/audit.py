"""Recount direct lexical witnesses from JSON and independently replay the pass controls."""

from __future__ import annotations

import csv
import json
from collections import Counter
from math import fsum
from typing import TYPE_CHECKING

from ai.training.bridges.frames import OUT as BRIDGES
from ai.training.corpus.entries.index import objects, string
from ai.training.corpus.entries.prepare import DEST, ENGLISH
from ai.training.lexicon.observations.derive import CORPORA, OUT
from ai.training.meaning.run import sentences
from ai.training.reciprocity.align import Matrix, derive, narrow
from ai.training.reciprocity.confirm import Exposure, matched
from ai.training.reciprocity.scale import opportunities

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.corpus.entries.index import Raw
    from ai.training.reciprocity.align import Pair


def table(name: str) -> list[dict[str, str]]:
    """Read a saved table as an observer would."""
    with (OUT / f"{name}.txt").open(encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def raw() -> Iterator[tuple[str, str, str]]:
    """Enumerate every explicitly indicated edge without using the lexical database."""
    with (DEST / ENGLISH).open("rb") as source:
        for line in source:
            record: Raw = json.loads(line)
            if record.get("source"):
                continue
            yield from unmarked(record)


def unmarked(record: Raw) -> Iterator[tuple[str, str, str]]:
    """Retain both sense and entry edges for the primary test."""
    x = string(record, "word")
    for body in (record, *objects(record, "senses")):
        for key in ("synonyms", "antonyms"):
            for d in objects(body, key):
                y = string(d, "word")
                if y and x != y and not d.get("source"):
                    yield key[:-1], x, y


def verify(actual: float, stated: str) -> None:
    """Respect the four decimal places of the saved reports."""
    if abs(actual - float(stated)) > 0.000051:
        raise ValueError((actual, stated))


def check_panel(name: str, labels: dict[str, set[Pair]]) -> None:
    """Reconstruct assignments directly from the paper study's stored group choices."""
    count: Counter[tuple[str, str]] = Counter()
    with (BRIDGES / f"{name}.tsv").open(encoding="utf-8") as f:
        for row in f:
            *words, _, _, raw_index, _ = row.split()
            choice = int(raw_index)
            if choice < 0:
                continue
            # Under each assignment word zero is paired to choice + 1.
            for index, partner in enumerate(words[1:]):
                other = [w for w in words[1:] if w != partner]
                group = "narrow" if index == choice else "crossed"
                for x, y in ((words[0], partner), (other[0], other[1])):
                    count[(group, "count")] += 1
                    for relation, edges in labels.items():
                        count[(group, relation)] += (x, y) in edges or (y, x) in edges
                    count[(group, "mutual")] += (x, y) in labels["synonym"] and (
                        y,
                        x,
                    ) in labels["synonym"]
    selected = [
        r for r in table("fixed") if r["sample"] == name and r["panel"] == "unique"
    ]
    for (key, kind), n in sorted(count.items()):
        (item,) = [r for r in selected if r["rule"] == key]
        verify(n / (2 if key == "crossed" else 1), item[kind])
    print(
        name,
        "chosen",
        count[("narrow", "synonym")],
        "other",
        count[("crossed", "synonym")],
    )


def repeat(name: str, direct: set[Pair]) -> None:
    """Use the original matching code and read no control ledgers."""
    train = Matrix(sentences([name], "train"))
    pool, left, right = narrow(train, guarded=False)
    layers = list(derive(pool, left, right))
    candidates = pool.keys() - layers[0].keys()
    proposals = set(layers[1])
    anchors, _ = opportunities(pool, (left, right), layers[0])
    literal = Counter({p: sum(train.common(*p)) for p in candidates})
    labels = {p for p in candidates if p in direct or p[::-1] in direct}
    actual = {
        r["rule"]: r
        for r in table("passes")
        if r["corpus"] == name
        and r["guard"] == "0"
        and int(r["pass"]) == 2
        and r["mode"] == "all"
    }
    for method, rank in (("draw", None), ("literal", literal), ("anchor", anchors)):
        chosen, weights = matched(
            train, pool, candidates, proposals, Exposure(train.uses, rank=rank)
        )
        verify(len(chosen), actual[method]["count"])
        verify(len(chosen & labels), actual["original"]["synonym"])
        value = fsum(weights.get(p, 0) for p in labels)
        verify(value, actual[method]["synonym"])
        print(name, method, len(chosen), len(chosen & labels), round(value, 4))


def run() -> None:
    """Require agreement on the principal lexical and recursive results."""
    labels: dict[str, set[Pair]] = {"synonym": set(), "antonym": set()}
    for field, x, y in raw():
        labels[field].add((x, y))
    for slide in ("main", "mixed"):
        check_panel(slide, labels)
    for name in CORPORA:
        repeat(name, labels["synonym"])


if __name__ == "__main__":
    run()
