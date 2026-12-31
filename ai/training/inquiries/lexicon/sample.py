"""Select complete contrasts by the preassigned seed packets."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING, NamedTuple

from ai.training.inquiries.lexicon.packets import (
    CONTRAST,
    CONTROLS,
    PUBLISHED,
    READING,
    Item,
    answered,
    names,
    ordered,
    prepare,
    priority,
    save,
)
from ai.training.inquiries.lexicon.read import TURNS, table

if TYPE_CHECKING:
    from ai.training.inquiries.lexicon.packets import (
        Pair,
    )

SOURCES = (*TURNS, *CONTRAST)
INITIAL = ("a00", "a01", "a02")


class Draw(NamedTuple):
    """The unselected demonstration, matched spellings and union for reading."""

    seed: set[Pair]
    spellings: set[str]
    pairs: set[Pair]


def draw() -> Draw:
    """Choose by packet membership and spelling alone."""
    groups = names()
    rows = {k: table(k) for k in SOURCES}
    xs = {r.x for r in rows["second"]}
    seed = {
        ordered(item.pair)
        for name in INITIAL
        for item in groups[name]
        if not item.known
    }
    keys = {
        r.x
        for g in rows.values()
        for r in g
        if ordered((r.x, r.y)) in seed and r.x in xs
    }
    more = {ordered((r.x, r.y)) for g in rows.values() for r in g if r.x in keys}
    return Draw(seed, keys, seed | more)


def extras(tag: str, pairs: set[Pair], n: int) -> dict[str, list[Item]]:
    """Spread new pairs across disjoint words within each display packet."""
    groups: dict[str, list[Item]] = {f"{tag}{i:02}": [] for i in range(n)}
    used: dict[str, set[str]] = {key: set() for key in groups}
    for pair in sorted(pairs, key=lambda x: priority(tag, x)):
        eligible = [k for k in groups if used[k].isdisjoint(pair)]
        name = min(eligible, key=lambda k: (len(groups[k]), priority(k, pair)))
        groups[name].append(Item(pair))
        used[name].update(pair)
    for name, group in groups.items():
        for known, choices in CONTROLS.items():
            pool = [
                ordered(q)
                for q in choices
                if ordered(q) not in pairs and not used[name].intersection(q)
            ]
            p = min(pool, key=lambda p: priority(name, p))
            used[name].update(p)
            group.append(Item(p, known))
        group.sort(key=lambda item: priority("order" + name, item.pair))
        for j, item in enumerate(group):
            if priority("display" + name, item.pair)[0] % 2:
                x, y = item.pair
                group[j] = Item((y, x), item.known)
    return groups


def panels() -> dict[str, list[Item]]:
    """Reconstruct unmodified original packets and check both assignments."""
    a = draw()
    original = names()
    first = {k: original[k] for k in INITIAL}
    first.update(extras("c", a.pairs - a.seed, 4))
    second = extras("d", a.pairs, 7)
    for packets in (first, second):
        observed = []
        for group in packets.values():
            if len({w for item in group for w in item.pair}) != len(group) * 2:
                raise ValueError("Repeated spelling")
            if any(ordered(item.pair) in a.pairs for item in group if item.known):
                raise ValueError("Control also a question")
            observed.extend(ordered(item.pair) for item in group if not item.known)
        if set(observed) != a.pairs or len(observed) != len(a.pairs):
            raise ValueError("Coverage")
    return first | second


def main() -> None:
    """Prepare, check or archive the smaller reading."""
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=("prepare", "check", "save"))
    args = p.parse_args()
    groups = panels()
    if args.action == "prepare":
        prepare(groups)
        with (READING / "seed.tsv").open("w", encoding="utf-8") as f:
            for x, y in sorted(draw().seed):
                print(x, y, sep="\t", file=f)
        print({k: len(v) for k, v in groups.items()})
        return
    for k, v in groups.items():
        try:
            answered(k, v)
        except (FileNotFoundError, ValueError):
            print("Pending", k)
    if args.action == "save":
        save(groups, PUBLISHED)


if __name__ == "__main__":
    main()
