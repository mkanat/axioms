"""Write anonymous questions on matched articles and evaluate the sealed decisions."""

from __future__ import annotations

import argparse
from itertools import islice
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.descriptions.order.audit import Observations, check
from ai.training.descriptions.order.delete.audit import Independent
from ai.training.descriptions.order.delete.pairs import HEADER, Written, rows
from ai.training.descriptions.order.delete.reserve import OUT, SETTINGS
from ai.training.descriptions.order.delete.score import Ordered
from ai.training.descriptions.order.delete.write import (
    compile_proposer,
    complete,
    propose,
    read,
)
from ai.training.descriptions.order.prepare import WORK
from ai.training.descriptions.order.ranking import answer
from ai.training.descriptions.order.write import compile_writer, teaching

if TYPE_CHECKING:
    from ai.training.descriptions.order.delete.write import Proposal


def write(folder: Path = OUT, training: Path = WORK) -> None:
    """Reapply both frozen writers with only the reduced teacher projection."""
    sources = teaching("reserve", training)
    with TemporaryDirectory(dir=folder) as tmp:
        stage = Path(tmp)
        propose("reserve", folder, sources, compile_proposer(stage))
        complete("reserve", folder, sources, compile_writer(stage))


def first(
    item: Proposal, indices: str, choices: Ordered, missing: str, reference: str
) -> bool:
    """Recover a full answer only when the missing Mass itself is correct."""
    correct = False
    trustworthy = None
    for decision, k in zip(
        item.choices.values(), map(int, indices.split()), strict=True
    ):
        word = decision.word
        if not word:
            if k != 0:
                raise ValueError("Unexpected order for an unavailable word")
            continue
        if all(w == word for w in item.known):
            if k != -1 or word == missing:
                raise ValueError("Inconsistent trivial ordering")
            continue
        if not 1 <= k <= len(choices.rows):
            raise ValueError("Order outside the response set")
        choices.used.add(k)
        question, result = choices.rows[k - 1]
        if item.request(word) != question:
            raise ValueError("Inconsistent order input")
        if word == missing:
            if trustworthy is not None and k != trustworthy:
                raise ValueError("More than one reply for the correct word")
            if trustworthy is None:
                row = answer((question, reference, result), restricted=False)
                correct = row.winners["joint"][0] == row.truth
                trustworthy = k
    return correct


def retrieve(folder: Path) -> dict[int, Written]:
    """Join the references to responses after the order stage is complete."""
    result: dict[int, Written] = {}
    ordered = Ordered(folder, "reserve")
    with (
        (folder / "reserve.gold").open(encoding="utf-8") as labels,
        (folder / "reserve.pointers").open(encoding="utf-8") as pointers,
    ):
        for item, label, indices in zip(
            read("reserve", folder), labels, pointers, strict=True
        ):
            raw, missing, target = label.split("\t")
            reference = raw + "\t" + target
            if item.sorted_bag(missing) != " ".join(sorted(target.split())):
                raise ValueError("Different supplied words")
            hit = first(item, indices, ordered, missing, reference)
            if int(raw) in result:
                raise ValueError("Repeated article")
            result[int(raw)] = Written(
                item.known,
                missing,
                bool(item.observations),
                hit,
                {key: x.word for key, x in item.choices.items()},
            )
    if len(ordered.used) != len(ordered.rows):
        raise ValueError("Unreferenced order results")
    return result


def score(folder: Path = OUT) -> None:
    """Count the exact same comparisons as in the ordinary diagnostic."""
    replies = retrieve(folder)
    matches = {name: list[tuple[Written, Written]]() for name in SETTINGS}
    selected: set[int] = set()
    with (folder / "reserve.links").open(encoding="utf-8") as links:
        for line in links:
            name, x, y = line.rstrip("\n").split("\t")
            i, j = int(x), int(y)
            selected.update((i, j))
            matches[name].append((replies[i], replies[j]))
    if selected != set(replies):
        raise ValueError("Unpaired question")
    with (folder / "reserve.pairs.tsv").open("w", encoding="utf-8") as output:
        print("group", "method", "pairs", *HEADER, sep="\t", file=output)
        for name, observations in matches.items():
            for row in rows(name, observations):
                print(*row, sep="\t", file=output)
                if row[0] == name and row[1] in {"generic", "inside"}:
                    print(*row)


def audit(folder: Path = OUT, training: Path = WORK) -> None:
    """Replay the first 50 spelling and the first 50 ordering decisions separately."""
    first_queries = list(islice(read("reserve", folder), 50))
    counter = Independent(first_queries)
    sources = teaching("reserve", training)
    counter.scan(sources)
    for query in first_queries:
        counter.check(query)
    del counter
    # Checking the set of winners needs no true order. Use the sorted input
    # itself as a dummy reference and compare every rank independently.
    results = Ordered(folder, "reserve")
    responses = [
        answer((line, "0\t" + line.split("\t")[0], reply), restricted=False)
        for line, reply in results.rows[:50]
    ]
    observed = Observations(responses)
    observed.read(sources)
    for item in responses:
        check(item, observed)
    print(
        len(first_queries),
        "spelling and",
        len(responses),
        "order replies independently verified",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("write", "score", "audit"))
    mode = parser.parse_args().stage
    if mode == "write":
        write()
    elif mode == "score":
        score()
    else:
        audit()
