"""Take the occupants of the most widely observed one- and two-event sentences."""

from __future__ import annotations

from collections import Counter

from ai.training.corpus.articles.lookup import Articles
from ai.training.paragraph_facts.learn import sample
from ai.training.paragraph_facts.transfer.discover import (
    FOLDER,
    Basis,
    occurrences,
    rules,
    skip,
)
from ai.training.paragraph_facts.write import names

LOCAL = FOLDER / "clauses.tsv"


def leaders() -> dict[str, tuple[str, int]]:
    """Use the first frame at each length in descending support order."""
    result: dict[str, tuple[str, int]] = {}
    with (FOLDER / "sentences.tsv").open(encoding="utf-8") as stream:
        for line in stream:
            group, shape, amount = line.rstrip("\n").split("\t")
            result.setdefault(group, (shape, int(amount)))
    if not {"0", "1", "01"} <= result.keys():
        raise ValueError("Missing required combination")
    return result


def harvest() -> None:
    """Retrieve the two role-specific sets without supplying the word city."""
    basis = Basis.inferred(rules())
    frames = leaders()
    count: Counter[str] = Counter()
    occupants: Counter[tuple[str, str]] = Counter()
    for i, rows in enumerate(sample(Articles("train"), skip(), 1), 1):
        seen: set[str] = set()
        held: set[tuple[str, str]] = set()
        for (group, shape), words in occurrences(rows, basis):
            if group not in frames or frames[group][0] != shape:
                continue
            observed = [m.name for m in names(words, 0, 0)]
            held.update(
                (role, name.casefold())
                for role, name in zip(group, observed[1:], strict=True)
            )
            seen.add(group)
            if len(group) > 1:
                print(i, group, observed, flush=True)
        occupants.update(held)
        count.update(seen)
        if not i % 1_000_000:
            print(i, len(occupants), flush=True)
    if count != {key: num for key, (_, num) in frames.items()}:
        raise ValueError("Observed support differs across passes")
    print("Supporting pages", count)
    with LOCAL.open("w", encoding="utf-8") as target:
        for (role, name), num in sorted(occupants.items()):
            print(role, name, num, sep="\t", file=target)


def seeds() -> set[str]:
    """Use both observed roles as sources of a name at this position."""
    with LOCAL.open(encoding="utf-8") as stream:
        return {line.split("\t")[1] for line in stream}


if __name__ == "__main__":
    harvest()
