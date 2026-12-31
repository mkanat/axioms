"""Show masked single instructions to two separate readers apiece."""

from __future__ import annotations

import argparse
from collections import Counter
from itertools import groupby

from ai.training.editions.write.repeat.roles.pivot.inputs import DATA, HERE, all_blocks
from ai.training.editions.write.repeat.roles.twins.read import Packet, parse, salt

BLIND = DATA / "blind"
SAVED = HERE / "ballots.tsv"


def packets() -> list[Packet]:
    """Keep all six versions of a source separate in both rounds."""
    result = []
    for round_ in ("a", "b"):
        blocks = sorted(all_blocks(), key=lambda x: salt(round_ + x.key))
        for i, b in enumerate(blocks):
            order = sorted(b.prompts(), key=lambda p: salt("mask " + round_ + p.key))
            for j, p in enumerate(order):
                group = f"{round_}{(i + 3 * j) % 18:02}"
                result.append(
                    Packet(
                        group,
                        salt("vote " + round_ + p.key)[:12],
                        p.key,
                        " ".join(p.source),
                    )
                )
    if len(result) != 864 or len({p.token for p in result}) != 864:
        raise ValueError("Incorrect number of packets")
    if set(Counter(p.source for p in result).values()) != {2}:
        raise ValueError("Duplicated statement")
    ordered = sorted(result)
    for _, items in groupby(ordered, lambda p: p.file):
        if len({p.key[:-2] for p in items}) != 24:
            raise ValueError("Repeated source within session")
    return ordered


def prepare() -> None:
    """Only the unique code and modern source go to readers."""
    BLIND.mkdir(parents=True, exist_ok=True)
    for code, items in groupby(packets(), lambda p: p.file):
        with (BLIND / f"{code}.txt").open("w", encoding="utf-8") as f:
            for p in items:
                print(p.token, p.source, sep="\t", file=f)


def gather() -> None:
    """Store all ballots in issued order."""
    votes = {}
    for code, items in groupby(packets(), lambda p: p.file):
        votes.update(parse(BLIND / f"{code}.votes", list(items)))
    with SAVED.open("w", encoding="utf-8") as f:
        for k, v in votes.items():
            print(k, v, sep="\t", file=f)


def labels() -> dict[str, str]:
    """Get expected roles separately from masked judgments."""
    return {p.key: p.label[0].upper() for b in all_blocks() for p in b.prompts()}


def valid() -> set[str]:
    """Require both readers of one modern statement to agree with its author."""
    items = packets()
    votes = parse(SAVED, items)
    roles = labels()
    counts = Counter(p.key for p in items if votes[p.token] == roles[p.key])
    return {k for k in roles if counts[k] == 2}


def summary() -> None:
    """Summarize per-question ballots and per-source unanimity."""
    items = packets()
    votes = parse(SAVED, items)
    roles = labels()
    c = Counter((p.key[-2], roles[p.key], votes[p.token]) for p in items)
    print("size", "intended", "S", "O", "U", sep="\t")
    for size in ("s", "l"):
        for g in ("S", "O"):
            print(size, g, *(c[(size, g, k)] for k in ("S", "O", "U")), sep="\t")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare", "gather", "summary"])
    {"prepare": prepare, "gather": gather, "summary": summary}[
        parser.parse_args().action
    ]()
