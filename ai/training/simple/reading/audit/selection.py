"""Recover eligible articles and visible strings without using the packet builder."""

from __future__ import annotations

from collections import Counter
from typing import TYPE_CHECKING

from ai.training.simple.reading.audit.inputs import (
    TITLES,
    WRITERS,
    Item,
    corpus,
    draw,
    proposals,
)

if TYPE_CHECKING:
    from ai.training.simple.reading.audit.inputs import Choices, Display, Pages, Panels


def descriptions(line: str) -> tuple[str, str] | None:
    """Produce full and masked rows together, rejecting fewer than four survivors."""
    words = line.split(" ")[:96]
    blocked = set(map(str.casefold, words[:4]))
    keep = {
        i: w.casefold()
        for i, w in enumerate(words)
        if w.islower() and w.isalpha() and w.casefold() not in blocked
    }
    if len(keep) < 4:
        return None
    return " ".join(words).casefold(), " ".join(
        keep.get(i, "·") for i in range(len(words))
    )


def resolve(pages: Pages, requested: set[str]) -> dict[str, str]:
    """Keep only requested training introductions in memory."""
    sources = {key: row.source for key, row in pages.items()}
    for title in TITLES:
        for n, text in enumerate(corpus("train", title, "en.txt")):
            key = f"train.{title}.{n}"
            if key in requested:
                sources[key] = text
    if requested - sources.keys():
        raise ValueError("Out-of-range alignment destination")
    return sources


def relations(part: str, pages: Pages) -> Panels:
    """Replay the two distinct misses and enforce article and text disjointness."""
    hidden = proposals(part, pages, "hidden")
    bag = proposals(part, pages, "bag")
    sources = resolve(
        pages, {k for k in (*hidden.values(), *bag.values()) if k is not None}
    )
    used: set[str] = set()
    shown: set[str] = set()
    panels: Panels = {"visible": [], "hidden": []}
    for title, cap in zip(TITLES, (64, 32), strict=True):
        order = sorted(
            (key for key in pages if f".{title}." in key),
            key=lambda key: draw("relation", key),
        )
        eligible = taken = 0
        for key in order:
            h, b = hidden[key], bag[key]
            if not pages[key].clean or h is None or b is None or len({key, h, b}) != 3:
                continue
            rows = (pages[key].simple, sources[h], sources[b], sources[key])
            displays = [v for row in rows if (v := descriptions(row)) is not None]
            if len(displays) != 4 or any(
                len(set(view[1:])) != 3 for view in zip(*displays, strict=True)
            ):
                continue
            eligible += 1
            material = {s for pair in displays for s in pair}
            if taken == cap or {key, h, b} & used or material & shown:
                continue
            used.update((key, h, b))
            shown.update(material)
            for i, panel in enumerate(panels.values()):
                answers: dict[str, Display | None] = {
                    label: (displays[0][i], pair[i])
                    for label, pair in zip(
                        ("hidden", "bag", "pair"), displays[1:], strict=True
                    )
                }
                panel.append(Item(key, title, answers))
            taken += 1
        print(
            "Relation",
            title,
            "queries",
            len(order),
            "eligible",
            eligible,
            "selected",
            taken,
        )
    return panels


def candidates(pages: Pages, results: Choices) -> dict[str, list[tuple[str, int]]]:
    """Check availability separately for random and disagreement samples."""
    pools: dict[str, list[tuple[str, int]]] = {
        "random_8": [],
        "random_0": [],
        "different_8": [],
        "different_0": [],
    }
    for (address, cut), replies in results.items():
        source, simple, clean = pages[address]
        tokens = source.casefold().split(" ")
        if (
            not clean
            or len(tokens) > 192
            or sum(map(str.isalpha, tokens)) < 8
            or len(simple.split(" ")) <= cut
        ):
            continue
        if cut == 8 * (draw("cut", address)[-1] % 2):
            pools[f"random_{cut}"].append((address, cut))
        first, second = replies["paired"], replies["base"]
        if first is not None and second is not None and first != second:
            pools[f"different_{cut}"].append((address, cut))
    return pools


def writing(pages: Pages, results: Choices) -> Panels:
    """Take the independent hash allocation before either disagreement draw."""
    used: set[str] = set()
    panels: Panels = {"flow": [], "grounding": []}
    for group, pool in candidates(pages, results).items():
        remaining = sorted(
            (x for x in pool if x[0] not in used), key=lambda x: draw("write", x[0])
        )
        print(
            "Writing",
            group,
            "eligible",
            len(remaining),
            "selected",
            min(32, len(remaining)),
        )
        for address, cut in remaining[:32]:
            used.add(address)
            source, simple, _ = pages[address]
            words = simple.casefold().split(" ")
            prompt, tail = " ".join(words[:cut]), words[cut:]
            replies = {name: results[(address, cut)][name] for name in WRITERS}
            replies["author"] = (
                " ".join(tail[:36]),
                "end" if len(tail) < 36 else "limit",
            )
            for view, panel in panels.items():
                start = (prompt,) if view == "flow" else (source.casefold(), prompt)
                options: dict[str, Display | None] = {
                    name: None if answer is None else start + answer
                    for name, answer in replies.items()
                }
                panel.append(Item(address, group, options))
    print(
        "Writer abstentions",
        dict(
            Counter(
                name
                for item in panels["flow"]
                for name, opt in item.options.items()
                if opt is None
            )
        ),
    )
    return panels
