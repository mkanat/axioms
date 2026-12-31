"""Draw new writing requests where alternative divisions agree or disagree."""

from __future__ import annotations

import argparse
from collections import defaultdict
from typing import TYPE_CHECKING

from ai.training.corpus.tatoeba import DEST
from ai.training.movement_letters.cuts import Rule, units
from ai.training.movement_letters.motions import HERE, WORK
from ai.training.questions.panel import BATCH, pool, priority, read
from ai.training.questions.panel import HERE as PREVIOUS

if TYPE_CHECKING:
    from ai.training.questions.panel import Item, Words

READERS = WORK / "readers"
EARLIER = ("test", "challenge", "revision", "fresh", "family")
CUTS = ("extend", "close", "across", "nested")
KEY = "separate"
TOTAL = 800


def outside() -> dict[str, Item]:
    """Exclude every previous question panel at connected component level."""
    candidates = {q.uid: q for group in pool("test").values() for q in group}
    previous = set()
    for name in EARLIER:
        with (PREVIOUS / f"{name}.tsv").open(encoding="ascii") as file:
            previous.update(line.partition("\t")[0] for line in file)
    if not previous <= candidates.keys():
        raise ValueError("Earlier question source is outside the component sample")
    # Each component has only one candidate in pool().
    return {uid: item for uid, item in candidates.items() if uid not in previous}


def condition(x: Words, rules: dict[str, Rule]) -> str:
    """Classify a visible opening before choosing the passage or writing answers."""
    direct = rules["extend"].apply(x)
    wider = rules["across"].apply(x)
    if rules["nested"].apply(x) != wider:
        return "nested"
    if wider != direct:
        return "across"
    if direct != rules["close"].apply(x):
        return "role"
    return "shared" if x != direct else "neither"


def draw() -> list[tuple[Item, str]]:
    """Use equal quotas per condition and as balanced directions as possible."""
    candidates = outside()
    rules = {name: Rule.load(name) for name in CUTS}
    groups: dict[tuple[str, str], list[Item]] = defaultdict(list)
    with (DEST / "test.ids").open(encoding="ascii") as ids:
        for line, x in zip(ids, units("test"), strict=True):
            item = candidates.get(line.strip())
            if item:
                label = condition(x, rules)
                groups[(label, item.text[-1])].append(item)
    selected = []
    for (label, mark), rows in sorted(groups.items()):
        count = (138 if mark == "." else 22) if label == "across" else 80
        print(label, mark, len(rows), "available,", count, "selected")
        if len(rows) < count:
            raise ValueError("Insufficient requests")
        rows.sort(key=lambda q: priority(f"rotation/split/{q.uid}"))
        selected.extend((q, label) for q in rows[:count])
    if len(selected) != TOTAL or len({q.group for q, _ in selected}) != TOTAL:
        raise ValueError("Incomplete or repeated sample")
    return sorted(selected, key=lambda p: priority(f"rotation/display/{p[0].uid}"))


def sample() -> dict[str, str]:
    """Read the fixed selection before any writer digests are available."""
    with (READERS / "sample.tsv").open(encoding="ascii") as data:
        groups = dict(map(str.split, data))
    if len(groups) != TOTAL:
        raise ValueError("Incomplete sample")
    return groups


def prepare(*, collect: bool) -> None:
    """Write the sheets or check the original answers against their input order."""
    examples = draw()
    READERS.mkdir(exist_ok=True, parents=True)
    if not collect:
        with (READERS / "sample.tsv").open("w", encoding="ascii") as out:
            for item, label in examples:
                print(item.uid, label, sep="\t", file=out)
    if sample() != {q.uid: label for q, label in examples}:
        raise ValueError("Selection changed")
    receipts: list[str] = []
    for k in range(0, TOTAL, BATCH):
        batch = [q for q, _ in examples[k : k + BATCH]]
        stem = f"{KEY}-{k // BATCH}"
        if not collect:
            with (READERS / f"{stem}.tsv").open("w", encoding="utf-8") as out:
                for q in batch:
                    print(q.uid, " ".join(q.text), sep="\t", file=out)
        else:
            left, right = (read(READERS / f"{stem}-{name}.tsv", batch) for name in "ab")
            receipts.extend(f"{q.uid}\t{left[q.uid]}\t{right[q.uid]}\n" for q in batch)
    if collect:
        (HERE / "writers.tsv").write_text("".join(receipts), encoding="ascii")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collect", action="store_true")
    prepare(collect=parser.parse_args().collect)
